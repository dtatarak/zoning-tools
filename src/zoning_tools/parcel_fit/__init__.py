"""Find the parcels in a study area that can fit a building type, and compare two sets of requirements.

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
"""
from .areas import as_point, circle, select_parcels, square
from .massing import building_boxes, building_massing, plot_massing
from .plots import plot_comparison, plot_examples
from .report import capacity_table, footprint_sensitivity, housing_capacity, profile_table, summary_table
from .screening import (CHANGE_KEYS, Comparison, Requirements, ScreenResult, Site, build_site, compare, screen)
from .units import crs_units_per, meters_per

__all__ = ['CHANGE_KEYS', 'Comparison', 'Requirements', 'ScreenResult', 'Site', 'as_point', 'build_site',
           'building_boxes', 'building_massing', 'capacity_table', 'circle', 'compare', 'crs_units_per',
           'footprint_sensitivity', 'housing_capacity', 'meters_per', 'plot_comparison', 'plot_examples',
           'plot_massing', 'profile_table', 'screen', 'select_parcels', 'square', 'summary_table']
