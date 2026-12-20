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

## Example: Gilman Square upzoning

[examples/gilman_square.ipynb](examples/gilman_square.ipynb) maps Somerville's zoning and tests whether a multiplex,
apartment house or apartment building fits on each Urban Residential lot within a quarter mile of the Gilman Square
Green Line station, under the current standards and under a proposed upzoning overlay. Its data is in
[data/](data/README.md). The notebook is saved without outputs; run it to see the tables and maps.

## Setup

The environment is managed with [pixi](https://pixi.sh). The notebook needs the `examples` environment:

```
pixi run -e examples lab
```

Use `pixi install` instead for just the library. `zoning_tools` is installed in editable mode, so changes under
`src/` take effect without reinstalling.
