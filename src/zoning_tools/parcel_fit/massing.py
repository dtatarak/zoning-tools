"""Box-shaped building masses for the parcels that pass a screen, and a 3D map of them."""
import math

import geopandas as gpd
import pandas as pd
from matplotlib import colormaps
from matplotlib.colors import Normalize, to_rgba
from shapely import affinity
from shapely.geometry import MultiPolygon, Polygon

from .._scale import limit
from .units import crs_units_per, meters_per


def _polygons(geom):
    """The polygonal parts of a geometry as one geometry, or None if there are none."""
    parts = [g for g in getattr(geom, 'geoms', [geom]) if isinstance(g, Polygon) and not g.is_empty]
    return None if not parts else parts[0] if len(parts) == 1 else MultiPolygon(parts)


def building_massing(result, floors, story_height=10, max_footprint=None, keep=()):
    """A box-shaped building on each parcel of a ScreenResult that passes the screen.

    footprint     the buildable envelope. If the requirements have a `max_coverage` and the envelope covers more of the
                  lot than that, it is shrunk towards its centre until it covers exactly that: the same footprint area
                  that `housing_capacity` uses. `max_footprint` (an area in the requirements' unit squared, such as a
                  maximum floor plate) caps it the same way.
    height        `floors` x `story_height` (in the requirements' unit, feet by default)
    keep          columns of the site's candidate parcels to carry along, such as a parcel ID

    Returns a GeoDataFrame in the CRS of the site, with a row per parcel that passes (the index of `result.df`), the
    footprint as its geometry, and the columns lot_area, footprint_area, floors, height (all in the requirements' unit,
    areas squared), height_m, and the `keep` columns.
    """
    df, req = result.df, result.requirements
    back = 1 / result.scale                         # the stored envelopes are in the requirements' unit; undo that
    footprints, rows = [], []
    for idx in df.index[df['ok']]:
        shape = affinity.scale(result.envelopes[idx], back, back, origin=(0, 0))
        caps = [] if req.max_coverage is None else [req.max_coverage * df.at[idx, 'lot_area']]
        caps += [] if max_footprint is None else [max_footprint]
        if caps and min(caps) < df.at[idx, 'envelope_area']:
            k = (min(caps) / df.at[idx, 'envelope_area']) ** 0.5
            shape = _polygons(affinity.scale(shape, k, k, origin='centroid').intersection(shape))
        if shape is None:
            continue
        footprints.append(shape)
        rows.append({'index': idx, 'lot_area': df.at[idx, 'lot_area'], 'footprint_area': shape.area * result.scale ** 2})
    table = pd.DataFrame(rows, columns=['index', 'lot_area', 'footprint_area']).set_index('index')
    table.index.name = df.index.name
    table['floors'] = floors
    table['height'] = floors * story_height
    table['height_m'] = table['height'] * meters_per(req.unit)
    for column in keep:
        table[column] = result.site.candidates.loc[table.index, column].to_numpy()
    return gpd.GeoDataFrame(table, geometry=footprints, crs=result.site.crs)


def _parcel_of(footprints, parcels, parcel_id):
    """The ID of the parcel each footprint stands on: the parcel that contains a point inside the footprint."""
    if parcels.crs != footprints.crs:
        parcels = parcels.to_crs(footprints.crs)
    points = gpd.GeoDataFrame(geometry=footprints.geometry.representative_point(), crs=footprints.crs)
    joined = gpd.sjoin(left_df=points, right_df=parcels[[parcel_id, 'geometry']], how='left', predicate='within')
    return joined[~joined.index.duplicated()][parcel_id]            # a point on a shared edge can match two parcels


def building_boxes(footprints, floors=None, height=None, story_height=10, unit='ft', parcels=None, parcel_id=None,
                   default=None, accessory_floors=1):
    """Box-shaped buildings from footprint polygons: existing buildings read from a file, or shapes you define.

    Give the height as `floors` (stories) or `height` (in `unit`), either as
      - a column of `footprints`, such as 'STORIES'
      - a number, for every building
      - a {parcel ID: value} dict or Series, such as the assessor's stories keyed by parcel. This needs `parcels` (a
        GeoDataFrame) and `parcel_id` (its ID column), to find the parcel each building stands on. Then only the main
        buildings on a parcel (those with a footprint at least half the size of the largest) get the parcel's value;
        the others, mostly garages and sheds, get `accessory_floors` stories.
    `story_height` converts between stories and height, in `unit`. A building with no value (missing, or 0) gets
    `default`, which is the median of the buildings that have one unless you give a number.

    footprints  GeoDataFrame of polygons in a projected CRS (reproject a layer with `.to_crs(...)` first)
    parcels, parcel_id  also add the parcel's ID (`parcel_id`) and its area (`lot_area`) to each building, if given

    Returns a GeoDataFrame in the CRS of `footprints` with the columns footprint_area, floors, height (areas and heights
    in `unit`), height_m, the parcel ID and lot_area if `parcels` was given, and the geometry. It can go straight into
    `plot_massing`, and can be combined with the output of `building_massing`.
    """
    if (floors is None) == (height is None):
        raise ValueError('give either floors or height')
    source = floors if floors is not None else height
    to_unit = 1 / crs_units_per(unit=unit, crs=footprints.crs)               # CRS units to `unit`
    out = footprints[['geometry']].reset_index(drop=True)
    out['footprint_area'] = out.geometry.area * to_unit ** 2

    if parcels is not None:
        if parcel_id is None:
            raise ValueError('give parcel_id, the ID column of parcels')
        out[parcel_id] = _parcel_of(out, parcels, parcel_id)
        parcel_area = parcels.to_crs(out.crs).drop_duplicates(parcel_id).set_index(parcel_id).geometry.area * to_unit ** 2
        out['lot_area'] = out[parcel_id].map(parcel_area)

    by_parcel = isinstance(source, (pd.Series, dict))
    if by_parcel:
        if parcels is None:
            raise ValueError('a value for each parcel needs parcels and parcel_id, to find the parcel of each building')
        main = out['footprint_area'] >= 0.5 * out.groupby(parcel_id)['footprint_area'].transform('max')
        value = out[parcel_id].map(source).where(main, accessory_floors if floors is not None else accessory_floors * story_height)
    elif isinstance(source, str):
        main = pd.Series(True, index=out.index)
        value = pd.to_numeric(footprints[source].reset_index(drop=True), errors='coerce')
    else:
        main = pd.Series(True, index=out.index)
        value = pd.Series(float(source), index=out.index)
    value = pd.to_numeric(value, errors='coerce').where(lambda v: v > 0)           # 0 means no data
    if default is None:
        default = value[main].median()
        if pd.isna(default):
            raise ValueError('no building has a value, so there is no typical one: give default=')
    value = value.fillna(default)

    out['floors'] = value if floors is not None else value / story_height
    out['height'] = value * story_height if floors is not None else value
    out['height_m'] = out['height'] * meters_per(unit)
    columns = [c for c in (parcel_id, 'lot_area', 'footprint_area', 'floors', 'height', 'height_m', 'geometry') if c in out]
    return out[columns]


def plot_massing(masses, color_by=None, palette=None, color='#1b7837', cmap='viridis', vmin=None, vmax=None,
                 context=None, pitch=55, bearing=0, zoom=None, unit='ft', basemap=True, height=600):
    """An interactive 3D map (a pydeck Deck) of buildings from `building_massing` or `building_boxes`.

    Drag to pan, right-drag or ctrl-drag to rotate and tilt, scroll to zoom; hover over a building for its numbers.
    Needs pydeck. Show it in a notebook with `display(deck.to_html(notebook_display=True, iframe_height=620))`, which
    stays in a saved or exported notebook, or save a web page with `deck.to_html('file.html')`.

    masses     GeoDataFrame of polygons in a projected CRS with a `height_m` column (the height in meters). The
               columns lot_area, footprint_area, floors and height, if there, go in the hover text.
    color_by   column of `masses` whose value sets each building's color. A numeric column, such as the year built, is
               drawn on a colormap, with a color bar in the corner. Any other column, or any column if you give a
               `palette`, gets a color for each value.
    palette    {value: color} for `color_by`; a value not in it gets `color`
    color      color of every building, or of those with no value to color by
    cmap, vmin, vmax
               for a numeric `color_by`: the colormap, and the ends of its scale. `vmin` and `vmax` are a number, or a
               percentile such as 'p98' to keep outliers from washing out the rest. By default the data's own range.
    context    GeoDataFrame drawn flat underneath, such as the parcel outlines around the buildings
    pitch, bearing  camera tilt (0 is straight down) and rotation, in degrees
    zoom       web map zoom level. By default the buildings and the context fill the view.
    unit       the unit of the areas and heights in `masses`, for the hover text
    basemap    draw street map tiles underneath (needs an internet connection to view)
    height     height of the map in pixels
    """
    try:
        import pydeck as pdk
    except ImportError:
        raise ImportError('plot_massing needs pydeck: install it with `pip install pydeck`') from None
    if 'height_m' not in masses:
        raise KeyError("masses needs a 'height_m' column: make it with building_boxes or building_massing")

    def rgba(c):
        return [round(v * 255) for v in to_rgba(c)]

    def rings(poly):                    # coordinates to 6 decimals (about 0.1 m), which keeps the page small
        return [[[round(x, 6), round(y, 6)] for x, y in ring.coords] for ring in [poly.exterior, *poly.interiors]]

    def describe(row):
        sizes = [text.format(row[column]) for column, text in (('lot_area', f'{{:,.0f}} sq {unit} lot'),
                                                              ('footprint_area', f'{{:,.0f}} sq {unit} building'))
                 if column in row and pd.notna(row[column])]
        tall = f"{row['floors']:g} floors, {row['height']:g} {unit}" if {'floors', 'height'} <= set(row.index) \
            else f"{row['height_m']:.0f} m tall"
        return '<br>'.join([', '.join(sizes)] * bool(sizes) + [tall])

    parts = masses.to_crs('EPSG:4326').explode(index_parts=False)
    values = [None] * len(parts) if color_by is None else list(parts[color_by])
    description = None
    if color_by is not None and palette is None and pd.api.types.is_numeric_dtype(parts[color_by]) \
            and not pd.api.types.is_bool_dtype(parts[color_by]):
        # a number: color it on the colormap between the limits, and say what the colors mean in a corner of the map
        finite = parts[color_by].dropna()
        lo, hi = limit(vmin, finite), limit(vmax, finite)
        lo, hi = finite.min() if lo is None else lo, finite.max() if hi is None else hi
        colormap = cmap if callable(cmap) else colormaps[cmap]
        norm = Normalize(lo, hi)
        fills = [rgba(colormap(norm(v))) if pd.notna(v) else rgba(color) for v in values]
        labels = [f'<b>{color_by}: {v:g}</b><br>' if pd.notna(v) else f'<b>{color_by}: no value</b><br>' for v in values]
        stops = ', '.join('rgb({},{},{}) {:.0%}'.format(*rgba(colormap(i / 8))[:3], i / 8) for i in range(9))
        def fmt(x):                     # 1836.84 -> 1837, 0.2345 -> 0.234
            return f'{x:.0f}' if abs(x) >= 100 else f'{x:.3g}'

        ends = (f'{"&le;" if lo > finite.min() else ""}{fmt(lo)}', f'{"&ge;" if hi < finite.max() else ""}{fmt(hi)}')
        missing = f'<div style="margin-top:4px"><span style="color:{color}">&#9632;</span> no value</div>' if len(finite) < len(parts) else ''
        # pydeck draws its description box at the same level as the map, so the map covers it: raise the box
        description = (f'<style>.deck-json-description-box {{ z-index: 100 !important; }}</style>'
                       f'<div style="width:190px; font:12px sans-serif"><b>{color_by}</b>'
                       f'<div style="height:10px; margin:4px 0; background:linear-gradient(to right, {stops})"></div>'
                       f'<div style="display:flex; justify-content:space-between"><span>{ends[0]}</span>'
                       f'<span>{ends[1]}</span></div>{missing}</div>')
    else:
        fills = [rgba((palette or {}).get(v, color)) for v in values]
        labels = ['' if v is None else f'<b>{v}</b><br>' for v in values]
    info = [label + describe(row) for label, (_, row) in zip(labels, parts.iterrows())]
    data = pd.DataFrame({'polygon': [rings(g) for g in parts.geometry], 'height_m': parts['height_m'].to_numpy(),
                         'fill': fills, 'info': info})

    layers, bounds = [], [parts.total_bounds]
    if context is not None:
        flat = context.to_crs('EPSG:4326').explode(index_parts=False)
        bounds.append(flat.total_bounds)
        layers.append(pdk.Layer('PolygonLayer', pd.DataFrame({'polygon': [rings(g) for g in flat.geometry]}),
                                get_polygon='polygon', extruded=False, stroked=True, filled=True,
                                get_fill_color=[255, 255, 255, 30], get_line_color=[120, 120, 120],
                                line_width_min_pixels=1))
    layers.append(pdk.Layer('PolygonLayer', data, get_polygon='polygon', extruded=True, get_elevation='height_m',
                            get_fill_color='fill', get_line_color=[40, 40, 40], line_width_min_pixels=1, pickable=True,
                            auto_highlight=True, highlight_color=[255, 255, 255, 90]))

    # centre the view on the buildings and the context, and fit them to about 500 pixels, which leaves room for the
    # tilt: one pixel of a web map tile at zoom z is 156543 m / 2^z wide at the equator
    minx, miny = min(b[0] for b in bounds), min(b[1] for b in bounds)
    maxx, maxy = max(b[2] for b in bounds), max(b[3] for b in bounds)
    lat, lon = (miny + maxy) / 2, (minx + maxx) / 2
    if zoom is None:
        span = max((maxx - minx) * 111320 * math.cos(math.radians(lat)), (maxy - miny) * 110540, 1)
        zoom = min(math.log2(156543 * math.cos(math.radians(lat)) * 500 / span), 20)
    view = pdk.ViewState(latitude=lat, longitude=lon, zoom=zoom, pitch=pitch, bearing=bearing)
    return pdk.Deck(layers=layers, initial_view_state=view, height=height, description=description,
                    map_provider='carto' if basemap else None, map_style='light' if basemap else None,
                    tooltip={'html': '{info}', 'style': {'fontSize': '13px'}})
