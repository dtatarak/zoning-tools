# zoning-tools

Tools for analysing the effect of zoning rules on parcels.

## `zoning_tools.parcel_fit`

Find the parcels in a study area that can fit a building type, and compare two sets of requirements (for example
current zoning against a proposed upzoning). It works on lot geometry only: street frontage, setbacks, minimum lot
dimensions, minimum building footprint and lot coverage.

### Tutorial: compare two sets of requirements

The steps are: choose the parcels, describe the site, write the two sets of requirements, screen the parcels against
each, compare the two screens, then plot and tabulate the comparison. Every call below uses keyword arguments.

```python
from zoning_tools import parcel_fit as pf

# 1. the parcels to test: a study area, and the parcels inside it
area = pf.circle(center=station, radius=0.25, unit='mile', crs=parcels.crs)   # or pf.square(...), or any polygon
candidates = pf.select_parcels(parcels=parcels, area=area, how='within')

# 2. the site: the candidates plus the context that tells which lot edges are streets or abut neighbors
site = pf.build_site(candidates=candidates, streets=right_of_way, neighbors={'nr': protected_parcels})

# 3. the two sets of requirements (lengths in feet by default)
current = pf.Requirements(name='current', setbacks={'front': 10, 'side': 5, 'rear': 20}, building=(36, 44),
                          min_lot_width=46, min_lot_depth=85, max_coverage=0.65)
proposed = pf.Requirements(name='proposed', setbacks={'front': 5, 'side': 5, 'rear': 10}, building=(26, 40),
                           max_coverage=0.65)

# 4. screen every candidate against each, then 5. compare the two screens
before = pf.screen(site=site, req=current)
after = pf.screen(site=site, req=proposed)
comparison = pf.compare(before=before, after=after, keep=['origin'])      # keep: candidate columns to carry along

# 6. tables and plots
pf.summary_table(comp=comparison, by='origin')
pf.plot_comparison(comp=comparison, area=area, title='Feasibility under the proposed standards')
pf.plot_examples(comp=comparison)
```

#### What goes in

| Step | Input | Notes |
|:---|:---|:---|
| `select_parcels` | `parcels`: GeoDataFrame of polygons in a **projected** CRS (not degrees) | `how=` is `'within'` (entirely inside the area), `'intersects'` or `'centroid'` |
| `build_site` | `candidates`: the parcels to test | `streets=` is a right-of-way polygon layer, or centrelines with `street_width=`; a lot edge along it is a front edge. Without `streets`, give `parcels=` (every parcel in the area): an edge shared with no other parcel is a front edge. `neighbors={'nr': gdf}` marks edges that abut those parcels, which use the larger setbacks keyed `'side_nr'` and `'rear_nr'` |
| `Requirements` | `name`, `setbacks` (`front`, `side` and `rear` are required), `building` (minimum footprint, width × depth) | optional `min_lot_width`, `min_lot_depth`, `min_lot_area`, `max_coverage` (a fraction of the lot), `unit` (default `'ft'`). Give `building` an assumed footprint if the rules set no minimum, so there is something to fit |
| `screen` | `site`, `req` | `footprints=[(w, d), ...]` also tests other minimum footprints, to see how much the assumption matters |
| `compare` | `before`, `after`: two `screen` results **from the same site** | `keep=` carries candidate columns (such as an `origin` column) into the comparison; `labels=` renames the four outcomes |

A parcel passes a screen if it meets the minimum lot width, depth and area, and a rectangle the size of the minimum
building (in any orientation) fits inside the lot after setbacks while staying within the coverage limit.

#### What comes out

- **`screen` returns a `ScreenResult`.** `.df` has one row per candidate with `lot_area`, `lot_width`, `lot_depth`,
  `front_edges` (the number of street edges), `envelope_area` (the buildable area after setbacks), `ok` (does the
  minimum building fit), and an `ok_<w>x<d>` column for each extra footprint. `.envelopes` maps each candidate's index
  to its buildable envelope polygon, in the requirements' unit.
- **`compare` returns a `Comparison`.** `.df` has the candidates' geometry, the `keep` columns, `lot_area`,
  `lot_width`, `lot_depth`, `front_edges`, `before_ok`, `after_ok`, `before_envelope_area`, `after_envelope_area`, and
  `change`, which puts each parcel in one of four outcomes (the default labels are in quotes):

  | `change` | Meaning |
  |:---|:---|
  | `'Feasible before and after'` | fits under both sets of requirements |
  | `'Newly feasible'` | fits only under `after` |
  | `'No longer feasible'` | fits only under `before` |
  | `'Not feasible'` | fits under neither |

  `.before` and `.after` are the two `ScreenResult`s, `.labels` the outcome labels, and `.order` the labels in the order
  above.

#### Tables

| Function | Takes | Returns |
|:---|:---|:---|
| `summary_table(comp=, by=None)` | a `Comparison`; `by=` is a column of it, such as `'origin'` | a DataFrame with a row per value of `by` and one for all parcels: parcels per outcome, `Total`, and `% feasible` under each set of requirements |
| `footprint_sensitivity(comp=, vary_before=False)` | a `Comparison` whose `after` screen was run with `footprints=` | a DataFrame of how many parcels fit under each set of requirements at each minimum footprint (the sizes of `comp.after.footprints`, which include its own minimum building). `before` keeps its own minimum building; `vary_before=True` varies it too, for a footprint assumed by both sets, which needs the `before` screen run with `footprints=` covering all those sizes |
| `profile_table(comp=, columns=...)` | a `Comparison`; `columns=` defaults to the lot area, width, depth and `after_envelope_area` | the median of each column and the number of parcels, for each outcome |

#### `plot_comparison`: a map of the outcomes

```python
fig, ax = pf.plot_comparison(
    comp=comparison,
    context=[(other_parcels, dict(facecolor='white', edgecolor='grey', linewidth=0.3, label='Not UR'))],
    area=area,
    points=[station],
    title='Feasibility under the proposed standards',
    colors={'gained': '#a6dba0'},
    show=False,
)
```

| Argument | |
|:---|:---|
| `comp` | the `Comparison` to map |
| `context` | `[(GeoDataFrame, plot kwargs), ...]` drawn underneath, in the order given. Put `label` in the kwargs to add a legend entry |
| `area` | the study-area polygon: drawn as a dashed outline and used to set the map extent (without it, the extent fits the candidates) |
| `points` | points to mark, such as a station: each a shapely Point, an `(x, y)` pair or a one-row GeoDataFrame |
| `colors` | overrides for the outcome colors, keyed `'both'`, `'gained'`, `'lost'`, `'neither'` |
| `title`, `figsize` | the title, and the figure size (default `(16, 14)`) |
| `show` | `True` (the default) shows the figure and returns nothing; `False` returns `(fig, ax)` so more can be added |

It draws the candidate parcels colored by outcome, with the number of parcels in each outcome in the legend, which
also lists the `context` layers that have a `label`. The "No longer feasible" entry is left out when there are none.

#### `plot_examples`: what the setbacks do to individual lots

```python
fig, axes = pf.plot_examples(comp=comparison, n=4, seed=3, categories=('gained', 'neither'), title='Example lots')
```

| Argument | |
|:---|:---|
| `comp` | the `Comparison` to sample from |
| `n` | lots to draw per outcome (default 4) |
| `seed` | seed of the random sample, so the same lots are drawn each time (default 3) |
| `categories` | outcomes to sample, from `'both'`, `'gained'`, `'lost'`, `'neither'` (default `('gained', 'neither')`) |
| `title`, `show` | as above. With `show=False` it returns `(fig, axes)`, where `axes` is a 2-D array with a row per outcome |

It draws a small panel for each sampled lot, a row per outcome. Each panel shows the lot (grey), the buildable
envelope under the `after` requirements (green) and under the `before` requirements (dashed orange), with the lot's area,
width × depth and outcome in its title, in the requirements' unit. Lots with no street frontage are skipped, since they
have no envelope.

The Gilman Square example below runs all of this on real parcels.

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
footprint = min(buildable envelope, max coverage × lot area)
capacity  = footprint × floors ÷ density factor                (rounded down to whole units)
```

- **Buildable envelope**: the lot minus the setbacks, the same area `screen` fits the minimum building into (`envelope_area`).
- **Max coverage**: the `max_coverage` of each set of `Requirements` (for example 0.65). The building cannot cover more than that fraction of the lot, so on a lot where the setbacks leave more room than that, the footprint is capped at the coverage limit. With no `max_coverage` the footprint is the whole envelope.
- **Floors**: the maximum number of stories, given as (before, after).
- **Density factor**: lot area per dwelling unit, as a number or a function of the lot area. It is the same under both sets of requirements.
- A parcel that fails the screen holds no units. The totals are sums over parcels, for each set of requirements, and the table shows the units added and the % change. `housing_capacity` gives the per-parcel numbers.
- The formula applies no other cap: the maximum floor plate does not reduce the footprint, so the result is the capacity the formula gives, not a forecast of what would be built.

## 3D building massing

`building_massing` puts a box on every parcel that passes a screen, and `plot_massing` draws the boxes as an interactive 3D
map, so two sets of requirements can be compared as buildings rather than as numbers. It needs
[pydeck](https://deckgl.readthedocs.io/): `pip install pydeck` or `pip install "zoning-tools[3d]"`.

```python
masses = pf.building_massing(result=comparison.after, floors=6, story_height=10)
masses['change'] = comparison.df.loc[masses.index, 'change']            # any column added to masses can set the color

deck = pf.plot_massing(masses=masses, color_by='change', palette={'Newly feasible': '#a6dba0'}, context=parcels)
display(deck.to_html(notebook_display=True, iframe_height=620))          # inline in a notebook, kept when it is saved
deck.to_html('massing.html')                                              # or a web page of its own
```

- **`building_massing(result, floors, story_height=10, max_footprint=None)`** takes a `ScreenResult` (`comparison.before` or
  `.after`), the number of floors and the height of a floor in the requirements' unit. It returns a GeoDataFrame in the CRS
  of the site with a row for each parcel that passes, indexed like `result.df`. The geometry is the building's footprint: the
  buildable envelope, capped at the requirements' `max_coverage` of the lot (shrunk towards its centre until it covers
  exactly that), which is the same footprint area `housing_capacity` uses. `max_footprint=` caps the footprint area further,
  for a maximum floor plate or building size. The columns are `lot_area`, `footprint_area`, `floors`,
  `height` (in the requirements' unit) and `height_m`.
- **`plot_massing(masses, ...)`** returns a pydeck `Deck`. `color_by=` names a column of `masses` and `palette=` maps its
  values to colors (otherwise every building is `color=`). `context=` draws a GeoDataFrame, such as the parcel outlines,
  flat underneath, and the view is fitted to the buildings and the context together, so two maps made with the same
  context open on the same view. `pitch=`, `bearing=` and `zoom=` set the camera, `basemap=False` leaves out the street
  map, and `height=` is the height in pixels. Drag to pan, scroll to zoom, right-drag to rotate and tilt, and hover over a
  building for its lot, footprint and height.
- These are the largest boxes the rules allow on each lot, not designs: the floor plate, facade build-out, roof forms
  and existing buildings are ignored, and the story height is an assumption.
- The street map tiles load from the internet when the map is viewed. The deck.gl scripts do too, so an exported page
  needs a connection to display.

## Example: Gilman Square upzoning

[examples/gilman_square.ipynb](examples/gilman_square.ipynb) maps Somerville's zoning and tests whether a multiplex,
apartment house or apartment building fits on each Urban Residential lot within a quarter mile of the Gilman Square
Green Line station, under the current standards and under a proposed upzoning overlay. For the apartment building, the
only type with a density factor, it also compares the housing capacity under the two sets of standards, and draws the
buildings those numbers imply in 3D. It ends with a 2040 scenario: today's buildings (from the city's footprints, with
their heights from the assessor's records) next to the same neighborhood after 200 randomly chosen parcels that are NR
today, and can fit a multiplex, apartment house or apartment building, are redeveloped under the proposed standards. The
zoning maps
use `zone_plots`. Its data is in
[data/](data/README.md). The notebook is saved with its outputs, so the tables and maps can be read without running it.

## Setup

The environment is managed with [pixi](https://pixi.sh). The notebook needs the `examples` environment:

```
pixi run -e examples lab
```

Use `pixi install` instead for just the library. `zoning_tools` is installed in editable mode, so changes under
`src/` take effect without reinstalling.
