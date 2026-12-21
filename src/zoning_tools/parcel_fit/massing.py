"""Box-shaped building masses for the parcels that pass a screen, and a 3D map of them."""
import math

import geopandas as gpd
import pandas as pd
from matplotlib.colors import to_rgba
from shapely import affinity
from shapely.geometry import MultiPolygon, Polygon

from .units import meters_per


def _polygons(geom):
    """The polygonal parts of a geometry as one geometry, or None if there are none."""
    parts = [g for g in getattr(geom, 'geoms', [geom]) if isinstance(g, Polygon) and not g.is_empty]
    return None if not parts else parts[0] if len(parts) == 1 else MultiPolygon(parts)


def building_massing(result, floors, story_height=10, max_footprint=None):
    """A box-shaped building on each parcel of a ScreenResult that passes the screen.

    footprint     the buildable envelope. If the requirements have a `max_coverage` and the envelope covers more of the
                  lot than that, it is shrunk towards its centre until it covers exactly that: the same footprint area
                  that `housing_capacity` uses. `max_footprint` (an area in the requirements' unit squared, such as a
                  maximum floor plate) caps it the same way.
    height        `floors` x `story_height` (in the requirements' unit, feet by default)

    Returns a GeoDataFrame in the CRS of the site, with a row per parcel that passes (the index of `result.df`), the
    footprint as its geometry, and the columns lot_area, footprint_area, floors, height (all in the requirements' unit,
    areas squared) and height_m.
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
    return gpd.GeoDataFrame(table, geometry=footprints, crs=result.site.crs)


def plot_massing(masses, color_by=None, palette=None, color='#1b7837', context=None, pitch=55, bearing=0, zoom=None,
                 basemap=True, height=600):
    """An interactive 3D map (a pydeck Deck) of the buildings from `building_massing`.

    Drag to pan, right-drag or ctrl-drag to rotate and tilt, scroll to zoom; hover over a building for its numbers.
    Needs pydeck. Show it in a notebook with `display(deck.to_html(notebook_display=True, iframe_height=620))`, which
    stays in a saved or exported notebook, or save a web page with `deck.to_html('file.html')`.

    masses     GeoDataFrame from building_massing, with any columns added to it
    color_by   column of `masses` whose value sets each building's color, using `palette`
    palette    {value: color} for `color_by`; a value not in it gets `color`
    color      color of every building, or of those with no color in `palette`
    context    GeoDataFrame drawn flat underneath, such as the parcel outlines around the buildings
    pitch, bearing  camera tilt (0 is straight down) and rotation, in degrees
    zoom       web map zoom level. By default the buildings and the context fill the view.
    basemap    draw street map tiles underneath (needs an internet connection to view)
    height     height of the map in pixels
    """
    try:
        import pydeck as pdk
    except ImportError:
        raise ImportError('plot_massing needs pydeck: install it with `pip install pydeck`') from None

    def rgba(c):
        return [round(v * 255) for v in to_rgba(c)]

    def rings(poly):                    # coordinates to 6 decimals (about 0.1 m), which keeps the page small
        return [[[round(x, 6), round(y, 6)] for x, y in ring.coords] for ring in [poly.exterior, *poly.interiors]]

    parts = masses.to_crs('EPSG:4326').explode(index_parts=False)
    values = [None] * len(parts) if color_by is None else list(parts[color_by])
    fills = [rgba((palette or {}).get(v, color)) for v in values]
    info = [('' if v is None else f'<b>{v}</b><br>') + f'{r.lot_area:,.0f} sq ft lot, {r.footprint_area:,.0f} sq ft '
            f'building<br>{r.floors:g} floors, {r.height:g} ft' for v, r in zip(values, parts.itertuples())]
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
    return pdk.Deck(layers=layers, initial_view_state=view, height=height,
                    map_provider='carto' if basemap else None, map_style='light' if basemap else None,
                    tooltip={'html': '{info}', 'style': {'fontSize': '13px'}})
