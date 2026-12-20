"""Maps and example-lot figures for a Comparison."""
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from shapely import affinity

from .areas import as_point
from .screening import CHANGE_KEYS

DEFAULT_COLORS = {'both': '#1b7837', 'gained': '#a6dba0', 'lost': '#762a83', 'neither': '#d6604d'}


def plot_comparison(comp, context=(), area=None, points=(), title=None, colors=None, figsize=(16, 14), show=True):
    """Map of the candidate parcels coloured by outcome.

    context  [(GeoDataFrame, plot kwargs), ...] drawn underneath, e.g. other parcels. Include `label` in the kwargs
             to add a legend entry. Layers are plotted in the order given.
    area     study-area polygon: drawn as a dashed outline and used to set the map extent
    points   points to mark (e.g. a station); each is a Point, (x, y) or one-row GeoDataFrame
    colors   override DEFAULT_COLORS, keyed by 'both', 'gained', 'lost', 'neither'
    """
    colors = {**DEFAULT_COLORS, **(colors or {})}
    fig, ax = plt.subplots(figsize=figsize)
    handles = []
    for layer, kwargs in context:
        kwargs = dict(kwargs)
        label = kwargs.pop('label', None)
        layer.plot(ax=ax, **kwargs)
        if label:
            handles.append(Patch(facecolor=kwargs.get('facecolor', kwargs.get('color', 'white')),
                                 edgecolor=kwargs.get('edgecolor', 'grey'), label=label))

    counts = comp.df['change'].value_counts()
    cat_handles = []
    for key in CHANGE_KEYS:
        label = comp.labels[key]
        comp.df[comp.df['change'] == label].plot(ax=ax, color=colors[key], edgecolor='black', linewidth=0.3)
        if counts.get(label, 0) or key != 'lost':
            cat_handles.append(Patch(facecolor=colors[key], edgecolor='black', label=f'{label} ({counts.get(label, 0)})'))

    for p in points:
        gpd.GeoSeries([as_point(p)], crs=comp.df.crs).plot(ax=ax, color='green', edgecolor='black', linewidth=2.5,
                                                            markersize=200, zorder=5)
    bounds = comp.df.total_bounds
    if area is not None:
        gpd.GeoSeries([area.boundary], crs=comp.df.crs).plot(ax=ax, color='black', linestyle='--', linewidth=2.5)
        bounds = area.bounds
    pad = 0.03 * max(bounds[2] - bounds[0], bounds[3] - bounds[1])
    ax.set_xlim(bounds[0] - pad, bounds[2] + pad)
    ax.set_ylim(bounds[1] - pad, bounds[3] + pad)
    ax.set_axis_off()
    ax.legend(handles=cat_handles + handles, loc='upper left', fontsize=12)
    if title:
        ax.set_title(title, fontsize=16)
    if show:
        plt.show()
    else:
        return fig, ax


def plot_examples(comp, n=4, seed=3, categories=('gained', 'neither'), title=None, show=True):
    """Random sample of parcels from each category, with their buildable envelopes before and after.

    Parcels without street frontage are skipped, since they have no envelope.
    """
    df = comp.df[comp.df['front_edges'] > 0]
    scale = comp.after.scale
    unit = comp.after.requirements.unit
    fig, axes = plt.subplots(len(categories), n, figsize=(4 * n, 4 * len(categories)), squeeze=False)
    for row_axes, key in zip(axes, categories):
        pool = df[df['change'] == comp.labels[key]]
        for ax, (idx, row) in zip(row_axes, pool.sample(min(n, len(pool)), random_state=seed).iterrows()):
            lot = affinity.scale(row['geometry'], scale, scale, origin=(0, 0))
            gpd.GeoSeries([lot]).plot(ax=ax, color='#eeeeee', edgecolor='black', linewidth=1.5)
            gpd.GeoSeries([comp.after.envelopes[idx]]).plot(ax=ax, color='#1b7837', alpha=0.6)
            if idx in comp.before.envelopes:
                gpd.GeoSeries([comp.before.envelopes[idx]]).plot(ax=ax, facecolor='none', edgecolor='#d94801',
                                                                  linewidth=2, linestyle='--')
            ax.set_title(f'{row["lot_area"]:,.0f} sq {unit}, {row["lot_width"]:.0f} x {row["lot_depth"]:.0f} {unit}\n{row["change"]}',
                         fontsize=9)
            ax.set_aspect('equal')
        for ax in row_axes:
            ax.set_axis_off()
    fig.legend(handles=[Patch(facecolor='#eeeeee', edgecolor='black', label='Lot'),
                        Patch(facecolor='none', edgecolor='#d94801', linestyle='--', linewidth=2,
                              label=f'Buildable envelope, {comp.before.requirements.name}'),
                        Patch(facecolor='#1b7837', alpha=0.6, label=f'Buildable envelope, {comp.after.requirements.name}')],
               loc='lower center', ncol=3, fontsize=11)
    if title:
        fig.suptitle(title, fontsize=14)
    if show:
        plt.show()
    else:
        return fig, axes
