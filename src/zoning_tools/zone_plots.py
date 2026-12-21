"""Map zoning, or any column of parcel data, over a whole city or just the area around a point.

    from zoning_tools import zone_plots as zp

    groups = (('Residential', ('NR', 'UR')), ('Commercial', ('CB', 'CC3')))
    colors = (('Residential', '#e8c55c'), ('Commercial', '#8f1508'), ('Other', '#cccccc'))

    zp.plot_zoning(zones=parcels, groups=groups, colors=colors)                                  # everything
    zp.plot_zoning(zones=parcels, groups=groups, colors=colors, center=(x, y), radius=0.25, unit='mile')   # a circle
    zp.plot_zoning(zones=parcels, groups=groups, colors=colors, center=(x, y), side=1000, unit='m')        # a square

    zp.parcel_feature_plot(parcels=parcels, color='assessed_value', center=(x, y), radius=0.25, unit='mile')
    zp.parcel_feature_plot(parcels=parcels, color=['lot_area', 'use'])                           # one map per column
"""
import re

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch
from pyproj import CRS

from .parcel_fit import circle, select_parcels, square


def group_zones(zones, groups, zone_column='ZONECODE', other='Other'):
    """The zoning group of each row of `zones`, looked up from its zone code.

    groups  {group: zone codes}, or a tuple of (group, zone codes) pairs. A zone code in no group is put in `other`.
    """
    code_to_group = {code: group for group, codes in dict(groups).items()
                     for code in ((codes,) if isinstance(codes, str) else codes)}
    return zones[zone_column].map(code_to_group).fillna(other)


def _region(center, radius, side, unit, crs):
    """The circle (`radius`) or square (`side`) around `center`: one of the two is needed."""
    if center is None:
        if radius is not None or side is not None:
            raise ValueError('radius and side need a center')
        return None
    if (radius is None) == (side is None):
        raise ValueError('give either radius (a circle) or side (a square)')
    return circle(center, radius, unit, crs) if side is None else square(center, side, unit, crs)


def _prepare(parcels, center, radius, side, unit, crs, how, restrict):
    """Put `parcels` in the map's CRS and, if there is an area, keep the parcels in it.

    Returns the parcels, the area (or None), the CRS, and a function that reprojects other layers to the CRS.
    """
    crs = parcels.crs if crs is None else CRS.from_user_input(crs)
    region = _region(center, radius, side, unit, crs)

    def in_crs(layer):
        return layer if layer.crs == crs else layer.to_crs(crs)

    parcels = in_crs(parcels)
    if region is not None and restrict:
        parcels = gpd.clip(parcels, region) if how == 'clip' else select_parcels(parcels, region, how)
    return parcels, region, crs, in_crs


def _draw_context(ax, context, in_crs):
    for layer, kwargs in context:
        in_crs(layer).plot(ax=ax, **kwargs)


def _draw_outline(ax, region, crs):
    gpd.GeoSeries([region.boundary], crs=crs).plot(ax=ax, color='black', linewidth=3, linestyle='--')


def legend_outside(ax, handles=None, **kwargs):
    """(Re)build the legend of `ax` beside the map, never over it.

    With no `handles` it lists every labeled layer on `ax`, so call it again after adding layers (a station, a
    walkshed) to include them. A long legend is split into columns of at most 20. `kwargs` go to `ax.legend`.
    """
    if handles is None:
        options = dict(zip(('handles', 'labels'), ax.get_legend_handles_labels()))
    else:
        options = dict(handles=handles)
    columns = max(1, -(-len(options['handles']) // 20))
    return ax.legend(**{'loc': 'upper left', 'bbox_to_anchor': (1.01, 1), 'borderaxespad': 0, 'ncols': columns,
                        **options, **kwargs})


def plot_zoning(zones, groups, colors, zone_column='ZONECODE', center=None, radius=None, side=None, unit=None,
                crs=None, how='within', restrict=True, outline=True, context=(), alpha=0.9, legend=True,
                title=None, ax=None, figsize=(18, 16), show=True):
    """Map of parcels (or any polygons) coloured by zoning group.

    zones        GeoDataFrame with a zone code column
    groups       {group: zone codes}, or a tuple of (group, zone codes) pairs. Codes in no group go in 'Other'.
    colors       {group: colour}, or a tuple of (group, colour) pairs. Every group that is drawn needs one.
    zone_column  column of `zones` holding the zone code

    To map just the area around a point, give `center` and one of `radius` (a circle) or `side` (a square), which
    are passed to parcel_fit.circle / parcel_fit.square:
    center       (x, y) in the CRS
    radius, side distance, in `unit` ('m', 'km', 'ft', 'mile'), or in CRS units if unit is None
    crs          CRS of `center` and of the map; `zones` is reprojected to it. Defaults to the CRS of `zones`.
    how          which parcels count as inside the area: 'within' (entirely), 'intersects', 'centroid', or 'clip'
                 to cut them at its edge
    restrict     False draws every parcel and only marks the area
    outline      draw the edge of the area as a dashed line

    context      [(GeoDataFrame, plot kwargs), ...] drawn underneath, in the CRS of the map
    alpha        opacity of the zoning colours
    legend       add a legend of the groups drawn, beside the map rather than over it. Call `legend_outside(ax)` again
                 after adding layers to include them.
    ax           draw on this axes instead of a new figure. The legend is outside the axes, so give the figure a
                 constrained layout (`plt.subplots(layout='constrained')`) to make room for it.
    show         show the figure; if False, return (fig, ax) so more can be added
    """
    zones, region, crs, in_crs = _prepare(zones, center, radius, side, unit, crs, how, restrict)
    groups, colors = dict(groups), dict(colors)
    grouped = group_zones(zones, groups, zone_column)
    missing = set(grouped) - set(colors)
    if missing:
        raise ValueError(f'no colour for {sorted(missing)}; add them to `colors`')

    if ax is None:
        fig, ax = plt.subplots(figsize=figsize, layout='constrained')
    else:
        fig = ax.figure
    _draw_context(ax, context, in_crs)
    for group in dict.fromkeys([*groups, *grouped.unique()]):
        subset = zones[(grouped == group).to_numpy()]
        if len(subset):
            subset.plot(ax=ax, alpha=alpha, color=colors[group], edgecolor='black', linewidth=0.2, label=group)
    if region is not None and outline:
        _draw_outline(ax, region, crs)
    if legend and ax.get_legend_handles_labels()[1]:
        legend_outside(ax)
    if title:
        ax.set_title(title, fontsize=16)
    if show:
        plt.show()
    else:
        return fig, ax


def _is_categorical(values):
    if pd.api.types.is_bool_dtype(values) or isinstance(values.dtype, pd.CategoricalDtype) \
            or pd.api.types.is_object_dtype(values) or pd.api.types.is_string_dtype(values):
        return True
    if pd.api.types.is_numeric_dtype(values):
        return False
    raise TypeError(f'{values.name!r} has dtype {values.dtype}; convert it to numbers or categories to plot it')


def _limit(value, finite):
    """A color-scale limit: a number, a percentile as a string like 'p99', or None for the data's own limit."""
    if isinstance(value, str):
        if not re.fullmatch(r'p\d+(\.\d+)?', value):
            raise ValueError(f"limit {value!r} should be a number or a percentile such as 'p99'")
        return float(np.percentile(finite, float(value[1:]))) if len(finite) else None
    return value


def _category_colors(categories, palette):
    """{category: color}, from a dict, a list of colors (cycled), a colormap name, or the default palette."""
    n = len(categories)
    if isinstance(palette, dict):
        absent = [c for c in categories if c not in palette]
        if absent:
            raise KeyError(f'palette has no color for {absent}')
        return {c: palette[c] for c in categories}
    if isinstance(palette, (list, tuple)):
        return {c: palette[i % len(palette)] for i, c in enumerate(categories)}
    cmap = plt.get_cmap('tab10' if n <= 10 else 'tab20' if n <= 20 else 'turbo') if palette is None else plt.get_cmap(palette)
    picks = [cmap(i) for i in range(n)] if cmap.N <= 20 and n <= cmap.N else list(cmap(np.linspace(0, 1, n)))
    return dict(zip(categories, picks))


def parcel_feature_plot(parcels, color, center=None, radius=None, side=None, unit=None, crs=None, how='within',
                        restrict=True, outline=True, context=(), cmap='viridis', vmin=None, vmax=None, palette=None,
                        na_color='lightgrey', edgecolor='black', linewidth=0.2, title=None, legend=True,
                        ncols=2, figsize=None, ax=None, show=True):
    """Map parcels (or any polygons) coloured by a column: a category, or a number such as a value or an area.

    Like scanpy's `sc.pl.umap(color=...)` or Seurat's `FeaturePlot`, give one column, or a list of columns for a grid
    of maps, one per column. A column of text, categories or booleans is drawn with a color for each value and a
    legend of them; a numeric column is drawn on a color scale with a colorbar. To treat numbers as categories (a
    year, a code), convert the column first with `.astype('category')`. Parcels with no value are drawn in `na_color`.

    parcels      GeoDataFrame
    color        column name, or list of column names
    center, radius, side, unit, crs, how, restrict, outline, context
                 map just the area around a point, and draw layers underneath, as in `plot_zoning`

    Numeric columns:
    cmap         colormap
    vmin, vmax   ends of the color scale: a number, or a percentile such as 'p99' (to keep outliers from washing out
                 the rest); a list gives one per column. By default the data's own range.
    Category columns:
    palette      {category: color}, a list of colors, or a colormap name. By default 'tab10', 'tab20' or 'turbo',
                 depending on how many categories there are.

    na_color     color of parcels with no value
    edgecolor, linewidth
                 parcel borders
    title        title of each map, or a list of them. By default the column name.
    legend       colorbar or category legend, always drawn beside the map rather than over it
    ncols        maps per row, when there are several columns
    figsize      (width, height) of the figure. By default about 7 x 6.5 inches per map.
    ax           draw on this axes instead of a new figure (one column only). The legend is outside the axes, so give
                 the figure a constrained layout (`plt.subplots(layout='constrained')`) to make room for it.
    show         show the figure; if False, return (fig, ax), or (fig, [ax, ...]) for several columns
    """
    colors = [color] if isinstance(color, str) else list(color)
    absent = [c for c in colors if c not in parcels.columns]
    if absent:
        raise KeyError(f'not columns of parcels: {absent}')
    n = len(colors)
    if ax is not None and n > 1:
        raise ValueError('ax= takes a single column')

    def per_map(value, name):
        if isinstance(value, (list, tuple)):
            if len(value) != n:
                raise ValueError(f'{name} has {len(value)} values for {n} columns')
            return list(value)
        return [value] * n

    titles, vmins, vmaxs = per_map(colors if title is None else title, 'title'), per_map(vmin, 'vmin'), per_map(vmax, 'vmax')
    parcels, region, crs, in_crs = _prepare(parcels, center, radius, side, unit, crs, how, restrict)

    if ax is None:
        across = min(n, ncols)
        down = -(-n // across)
        fig, axes = plt.subplots(down, across, figsize=figsize or (7 * across, 6.5 * down), squeeze=False,
                                 layout='constrained')
        axes = list(axes.ravel())
    else:
        fig, axes = ax.figure, [ax]
    for unused in axes[n:]:
        unused.set_axis_off()
    axes = axes[:n]

    border = dict(edgecolor=edgecolor, linewidth=linewidth)
    for a, col, name, lo, hi in zip(axes, colors, titles, vmins, vmaxs):
        values = parcels[col]
        _draw_context(a, context, in_crs)
        if _is_categorical(values):
            present = values.dropna().unique()
            categories = list(values.cat.categories) if isinstance(values.dtype, pd.CategoricalDtype) \
                else sorted(present, key=str)
            lookup = _category_colors(categories, palette)
            parcels.plot(ax=a, color=[lookup.get(v, na_color) if pd.notna(v) else na_color for v in values], **border)
            if legend:
                handles = [Patch(facecolor=lookup[c], label=str(c), **border) for c in categories]
                if values.isna().any():
                    handles.append(Patch(facecolor=na_color, label='no value', **border))
                legend_outside(a, handles=handles)
        else:
            finite = values.dropna()
            if finite.empty:
                parcels.plot(ax=a, color=na_color, **border)
            else:
                parcels.plot(ax=a, column=col, cmap=cmap, vmin=_limit(lo, finite), vmax=_limit(hi, finite),
                             legend=legend, legend_kwds=dict(shrink=0.7), missing_kwds=dict(color=na_color, **border),
                             **border)
        if region is not None and outline:
            _draw_outline(a, region, crs)
        a.set_axis_off()
        a.set_title(name, fontsize=14)
    if show:
        plt.show()
    else:
        return fig, (axes[0] if n == 1 else axes)
