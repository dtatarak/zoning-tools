"""Screen parcels for whether a building type fits under a set of requirements, and compare two sets of requirements."""
from dataclasses import dataclass, replace

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from shapely import affinity
from shapely.geometry import box

from .geometry import (buildable_envelope, candidate_angles, classify_edges, fitting_sizes, lot_dimensions)
from .units import crs_units_per, meters_per

CHANGE_KEYS = ('both', 'gained', 'lost', 'neither')
DEFAULT_LABELS = {'both': 'Feasible before and after', 'gained': 'Newly feasible', 'lost': 'No longer feasible',
                  'neither': 'Not feasible'}


def ok_column(size):
    """Name of the screen column that says whether a minimum building of this (width, depth) fits."""
    return f'ok_{size[0]:g}x{size[1]:g}'


@dataclass(frozen=True)
class Requirements:
    """One set of requirements for one building type. All lengths are in `unit`, areas in `unit` squared.

    setbacks       {'front': ..., 'side': ..., 'rear': ...}. Add '<kind>_<name>' keys (e.g. 'side_nr') for edges that
                   abut a neighbour layer called <name> (see build_site); the larger setback applies.
    building       minimum building footprint (width, depth) that has to fit. Give an assumed footprint if the rules
                   set no minimum, since a lot with no minimum building could "fit" anything.
    min_lot_width  minimum lot width, measured along the street frontage (None: no minimum)
    min_lot_depth  minimum lot depth, measured perpendicular to the frontage (None: no minimum)
    min_lot_area   minimum lot area (None: no minimum)
    max_coverage   maximum building footprint as a fraction of the lot (None: no limit)
    """
    name: str
    setbacks: dict
    building: tuple
    min_lot_width: float = None
    min_lot_depth: float = None
    min_lot_area: float = None
    max_coverage: float = None
    unit: str = 'ft'

    def __post_init__(self):
        missing = {'front', 'side', 'rear'} - set(self.setbacks)
        if missing:
            raise ValueError(f'setbacks need front, side and rear; missing {sorted(missing)}')
        meters_per(self.unit)

    def with_building(self, building):
        """Copy with a different minimum footprint."""
        return replace(self, building=tuple(building))


@dataclass
class Site:
    """Candidate parcels plus the context needed to tell which of their edges are streets or abut neighbours."""
    candidates: gpd.GeoDataFrame
    is_front: object                    # f(parcel index, segment) -> bool
    abutting: dict                      # {name: f(parcel index, segment) -> bool}
    simplify: float                     # CRS units
    min_edge: float                     # CRS units

    @property
    def crs(self):
        return self.candidates.crs


def _distance(value, crs):
    """A distance given as a number (CRS units) or a (value, unit) tuple, in CRS units."""
    return value[0] * crs_units_per(value[1], crs) if isinstance(value, tuple) else value


def _clipped_union(layer, window):
    """Union of the part of `layer` (GeoDataFrame, GeoSeries or geometry) that falls inside `window`."""
    if isinstance(layer, (gpd.GeoDataFrame, gpd.GeoSeries)):
        layer = layer[layer.intersects(window)].union_all()
    return layer.intersection(window)


def build_site(candidates, streets=None, neighbors=None, parcels=None, street_width=None,
               tolerance=(1, 'm'), margin=(200, 'ft'), simplify=(0.1, 'm'), min_edge=(0.3, 'm')):
    """Prepare candidate parcels for screening.

    candidates    GeoDataFrame of the parcels to test, in a projected CRS
    streets       street area as polygons (a right-of-way layer) or as centrelines (then give `street_width`).
                  A lot edge along the street is a front edge. If None, an edge is a front edge when it is not shared
                  with another parcel in `parcels`; this works without a street layer but also treats edges along
                  water or open land as fronts.
    neighbors     {name: GeoDataFrame of parcels}. A side or rear edge shared with one of them uses the setbacks keyed
                  '<kind>_<name>' (e.g. {'nr': parcels that stay in a low-density district}).
    parcels       every parcel in the area, excluding street polygons; only needed when `streets` is None
    street_width  full street width in CRS units or (value, unit), for centreline layers
    tolerance     how close an edge must be to a street or neighbour to count as along it
    margin        context further than this from the candidates is ignored, which keeps big layers fast
    simplify, min_edge  geometry noise tolerances
    Distances can be a number (CRS units) or (value, unit).
    """
    crs = candidates.crs
    tol, margin, simplify, min_edge = (_distance(v, crs) for v in (tolerance, margin, simplify, min_edge))
    window = box(*candidates.total_bounds).buffer(margin)       # a simple shape keeps clipping big layers fast

    if streets is not None:
        geom = _clipped_union(streets, window)
        if geom.geom_type in ('LineString', 'MultiLineString'):
            if street_width is None:
                raise ValueError('streets given as lines need street_width')
            zone = geom.buffer(_distance(street_width, crs) / 2 + tol)
        else:
            zone = geom.boundary.buffer(tol)
        is_front = lambda idx, seg: seg.intersection(zone).length / seg.length >= 0.5
    elif parcels is not None:
        local = parcels[parcels.intersects(window)]
        sindex = local.sindex

        def is_front(idx, seg):
            hits = [local.geometry.iloc[i] for i in sindex.query(seg.buffer(tol)) if local.index[i] != idx]
            shared = seg.intersection(shapely.union_all(hits).buffer(tol)).length if hits else 0.0
            return shared / seg.length < 0.5
    else:
        raise ValueError('give either `streets` or `parcels` so street frontage can be found')

    def zone_test(zone):
        return lambda idx, seg: seg.intersection(zone).length / seg.length >= 0.5

    abutting = {name: zone_test(_clipped_union(layer, window).boundary.buffer(tol))
                for name, layer in (neighbors or {}).items()}
    return Site(candidates, is_front, abutting, simplify, min_edge)


@dataclass
class ScreenResult:
    requirements: Requirements
    site: Site
    df: gpd.GeoDataFrame            # one row per candidate: lot_area, lot_width, lot_depth, front_edges, ok, ...
    envelopes: dict                 # parcel index -> buildable envelope in `requirements.unit`
    footprints: list                # footprints tested; each has an `ok_<w>x<h>` column in df
    scale: float                    # requirements units per CRS unit


def screen(site, req, footprints=()):
    """Test every candidate parcel against `req`.

    A parcel is `ok` if it meets the minimum lot width, depth and area, and a rectangle the size of the minimum
    building (in any orientation) fits inside the lot after setbacks while staying within the coverage limit.
    `footprints` adds an `ok_<w>x<h>` column for each other minimum building size, to see how much the footprint
    assumption matters; none of the lot requirements change.
    """
    crs = site.crs
    f = crs_units_per(req.unit, crs)                    # CRS units per requirement unit
    setbacks = {k: v * f for k, v in req.setbacks.items()}
    res = 0.5 * 0.3048 / meters_per(req.unit)           # raster cell for the fit test: half a foot
    sizes = sorted({tuple(req.building), *map(tuple, footprints)})
    area_f = 1 / f ** 2

    records, envelopes = [], {}
    for idx, geom in site.candidates.geometry.items():
        lot, rows, angle = classify_edges(
            geom, lambda seg, i=idx: site.is_front(i, seg),
            {n: (lambda seg, i=idx, t=t: t(i, seg)) for n, t in site.abutting.items()},
            site.simplify, site.min_edge)
        lot_area = lot.area * area_f
        rec = {'lot_area': lot_area, 'front_edges': sum(r['front'] for r in rows), 'lot_width': np.nan,
               'lot_depth': np.nan, 'envelope_area': np.nan, **{ok_column(s): False for s in sizes}}
        if angle is not None:
            width, depth = lot_dimensions(lot, rows, angle)
            rec['lot_width'], rec['lot_depth'] = width / f, depth / f
            env = buildable_envelope(lot, rows, setbacks)
            env_units = affinity.scale(env, 1 / f, 1 / f, origin=(0, 0))
            envelopes[idx] = env_units
            rec['envelope_area'] = env.area * area_f
            lot_ok = ((req.min_lot_width is None or rec['lot_width'] >= req.min_lot_width)
                      and (req.min_lot_depth is None or rec['lot_depth'] >= req.min_lot_depth)
                      and (req.min_lot_area is None or lot_area >= req.min_lot_area))
            if lot_ok:
                within_coverage = [s for s in sizes if req.max_coverage is None or s[0] * s[1] <= req.max_coverage * lot_area]
                fitted = fitting_sizes(env_units, within_coverage, candidate_angles(rows, env_units), res)
                rec.update({ok_column(s): s in fitted for s in sizes})
        records.append(rec)

    df = site.candidates[['geometry']].join(pd.DataFrame(records, index=site.candidates.index))
    df['ok'] = df[ok_column(req.building)]
    return ScreenResult(req, site, df, envelopes, sizes, 1 / f)


@dataclass
class Comparison:
    """Two screens of the same candidates: `before` and `after`."""
    df: gpd.GeoDataFrame                # candidate columns + before_ok, after_ok and `change` (one of `labels`)
    before: ScreenResult
    after: ScreenResult
    labels: dict                        # CHANGE_KEYS -> display label

    @property
    def order(self):
        return [self.labels[k] for k in CHANGE_KEYS]


def compare(before, after, keep=(), labels=None):
    """Compare two screens of the same site.

    keep    candidate columns to carry along (for grouping, e.g. 'origin')
    labels  override the display labels for 'both', 'gained', 'lost' and 'neither'
    """
    if before.site is not after.site:
        raise ValueError('both screens must come from the same site')
    labels = {**DEFAULT_LABELS, **(labels or {})}
    df = before.site.candidates[['geometry', *keep]].copy()
    for col in ('lot_area', 'lot_width', 'lot_depth', 'front_edges'):
        df[col] = after.df[col]
    df['before_ok'], df['after_ok'] = before.df['ok'], after.df['ok']
    df['before_envelope_area'], df['after_envelope_area'] = before.df['envelope_area'], after.df['envelope_area']
    df['change'] = np.select(
        [df['before_ok'] & df['after_ok'], ~df['before_ok'] & df['after_ok'], df['before_ok'] & ~df['after_ok']],
        [labels['both'], labels['gained'], labels['lost']], default=labels['neither'])
    return Comparison(df, before, after, labels)
