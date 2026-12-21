# zoning-tools

Tools for analysing the effect of zoning rules on parcels.

## `zoning_tools.parcel_fit`

Find the parcels in a study area that can fit a building type, and compare two sets of requirements (for example
current zoning against a proposed upzoning). It works on lot geometry only: street frontage, setbacks, minimum lot
dimensions, minimum building footprint and lot coverage.

```python
from zoning_tools import parcel_fit as pf

area = pf.circle(station, 0.25, 'mile', crs=parcels.crs)             # or pf.square(...), or any polygon
in_area = pf.select_parcels(parcels, area, how='within')
site = pf.build_site(in_area, streets=right_of_way, neighbors={'nr': protected_parcels})

current = pf.Requirements('current', setbacks={'front': 10, 'side': 5, 'rear': 20}, building=(36, 44),
                          min_lot_width=46, min_lot_depth=85, max_coverage=0.65)
proposed = pf.Requirements('proposed', setbacks={'front': 5, 'side': 5, 'rear': 10}, building=(26, 40),
                           max_coverage=0.65)
comparison = pf.compare(pf.screen(site, current), pf.screen(site, proposed))
pf.summary_table(comparison)
pf.plot_comparison(comparison, area=area)
```

## `zoning_tools.zone_plots`

Map zoning by group, over a whole city or just the area around a point. Zone codes are organized into groups, each group
gets a colour, and parcels are drawn in their group's colour. `groups` and `colors` can be dicts or tuples of pairs.

```python
from zoning_tools import zone_plots as zp

groups = {'Residential': ['NR', 'UR'], 'Commercial': ['CB', 'CC3'], 'Other': ['HR']}
colors = {'Residential': '#e8c55c', 'Commercial': '#8f1508', 'Other': '#cccccc'}

zp.plot_zoning(zones=parcels, groups=groups, colors=colors, zone_column='ZONECODE')   # the whole map
zp.plot_zoning(zones=parcels, groups=groups, colors=colors, center=(x, y), radius=0.25, unit='mile')   # a circle
zp.plot_zoning(zones=parcels, groups=groups, colors=colors, center=(x, y), side=1000, unit='m')        # a square
```

`center` is an `(x, y)` pair in the CRS of the data (pass `crs=` to name it; the data is reprojected to it). `radius` and
`side` go to `parcel_fit.circle` and `parcel_fit.square`: the area is outlined and only the parcels inside it are drawn
(`how=` says what counts as inside; `restrict=False` draws everything and only marks the area). Zone codes in no group
are put in `'Other'`, so give it a colour. `group_zones(parcels, groups)` returns the group of each parcel for analysis.
With `show=False` the function returns `(fig, ax)` to add more layers, and `ax=` draws on an existing axes. The legend is
drawn beside the map, never over it; after adding layers (a station, say), `zp.legend_outside(ax=ax)` rebuilds it to
include them.

### Plot any column of parcel data

`parcel_feature_plot` maps a column of the GeoDataFrame, in the spirit of scanpy's `sc.pl.umap(color=...)` or Seurat's
`FeaturePlot`: a property value, a lot area, a land use, a flag you computed. It takes the same area arguments
(`center`, `radius` or `side`, `unit`, `crs`, `how`, `restrict`, `outline`, `context`) as `plot_zoning`.

```python
zp.parcel_feature_plot(parcels=parcels, color='assessed_value', center=(x, y), radius=0.25, unit='mile', vmax='p95')
zp.parcel_feature_plot(parcels=parcels, color=['lot_area', 'land_use', 'vacant'], ncols=3)      # one map per column
```

- A numeric column is drawn on a color scale (`cmap=`) with a colorbar. `vmin=` and `vmax=` take a number or a
  percentile such as `'p95'`, so a few extreme values do not wash out the rest.
- A column of text, categories or booleans gets a color per value (`palette=`: a dict, a list of colors or a colormap
  name) and a legend beside the map, never over it. To treat numbers as categories, such as a year or a code, convert them with `.astype('category')`.
- Parcels with no value are drawn in `na_color`.
- With a list of columns the maps are in a grid, `ncols=` wide, each with its own scale and title (`title=`).
  `show=False` returns `(fig, ax)`, or `(fig, [ax, ...])` for a list.

## Housing capacity

`screen` only tests whether a building fits. For a building type whose unit count is set by a density factor, `capacity_table` estimates how many homes the parcels could hold under two sets of requirements:

```python
def density_factor(lot_area):                  # sf of lot per dwelling unit
    return 1500 if lot_area < 5000 else 1125

pf.capacity_table(comp=comparison, floors=(4, 6), density_factor=density_factor, by='origin')
```

For each parcel that passes the screen, the capacity is

```
capacity = buildable envelope × floors ÷ density factor      (rounded down to whole units)
```

- **Buildable envelope**: the lot minus the setbacks, the same area `screen` fits the minimum building into (`envelope_area`).
- **Floors**: the maximum number of stories, given as (before, after).
- **Density factor**: lot area per dwelling unit, as a number or a function of the lot area. It is the same under both sets of requirements.
- A parcel that fails the screen holds no units. The totals are sums over parcels, for each set of requirements, and the table shows the units added and the % change. `housing_capacity` gives the per-parcel numbers.
- The formula applies no other cap: the maximum floor plate and the lot coverage limit do not reduce the envelope, so the result is the capacity the formula gives, not a forecast of what would be built.

## Example: Gilman Square upzoning

[examples/gilman_square.ipynb](examples/gilman_square.ipynb) maps Somerville's zoning and tests whether a multiplex,
apartment house or apartment building fits on each Urban Residential lot within a quarter mile of the Gilman Square
Green Line station, under the current standards and under a proposed upzoning overlay. For the apartment building, the
only type with a density factor, it also compares the housing capacity under the two sets of standards. The zoning maps
use `zone_plots`. Its data is in
[data/](data/README.md). The notebook is saved with its outputs, so the tables and maps can be read without running it.

## Setup

The environment is managed with [pixi](https://pixi.sh). The notebook needs the `examples` environment:

```
pixi run -e examples lab
```

Use `pixi install` instead for just the library. `zoning_tools` is installed in editable mode, so changes under
`src/` take effect without reinstalling.
