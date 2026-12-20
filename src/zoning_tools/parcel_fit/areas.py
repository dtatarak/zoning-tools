"""Define a study area around a point (or any shape) and select the parcels inside it."""
import geopandas as gpd
from shapely.geometry import Point, box

from .units import crs_units_per


def as_point(point):
    """A shapely Point from a Point, an (x, y) tuple in the CRS, or a one-row GeoDataFrame/GeoSeries."""
    if isinstance(point, tuple):
        return Point(point)
    if isinstance(point, (gpd.GeoDataFrame, gpd.GeoSeries)):
        if len(point) != 1:
            raise ValueError(f'expected a single point, got {len(point)} rows; select one first')
        return point.geometry.iloc[0]
    return point


def circle(center, radius, unit=None, crs=None, resolution=64):
    """Circle of `radius` (in `unit`, or CRS units if unit is None) around `center`.

    Pass `crs` (e.g. parcels.crs) whenever `unit` is given so the distance can be converted.
    """
    return as_point(center).buffer(radius * crs_units_per(unit, crs), resolution)


def square(center, side, unit=None, crs=None):
    """Axis-aligned square with sides of length `side` centred on `center`."""
    c = as_point(center)
    half = side * crs_units_per(unit, crs) / 2
    return box(c.x - half, c.y - half, c.x + half, c.y + half)


def _as_geometry(area):
    return area.union_all() if isinstance(area, (gpd.GeoDataFrame, gpd.GeoSeries)) else area


def select_parcels(parcels, area, how='within'):
    """Parcels in `area`, which can be a circle, a square or any polygon/GeoDataFrame (a walkshed, a district, ...).

    how = 'within'     the whole parcel is inside the area
          'intersects' the parcel touches the area
          'centroid'   the parcel's centroid is inside the area
    """
    geom = _as_geometry(area)
    tests = {'within': lambda g: g.within(geom), 'intersects': lambda g: g.intersects(geom),
             'centroid': lambda g: g.centroid.within(geom)}
    if how not in tests:
        raise ValueError(f'how must be one of {sorted(tests)}')
    return parcels[tests[how](parcels.geometry)]
