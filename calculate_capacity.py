#!/usr/bin/env python
"""Calculate housing capacity for apartment building analysis."""

import sys
sys.path.insert(0, 'src')

import zoning_tools.parcel_fit as pf
import geopandas as gpd
import pandas as pd
import numpy as np
from pathlib import Path

print("=" * 80)
print("GILMAN SQUARE APARTMENT BUILDING CAPACITY ANALYSIS")
print("=" * 80)

# Load the data as done in the notebook
DATA = Path('data/somerville')
print(f"\nLoading data from {DATA}...")

try:
    zoning = gpd.read_file(DATA / "zoning/Zoning.shp").to_crs("EPSG:26986")
    tax_parcels = gpd.read_file(DATA / "M274_parcels_CY25_FY25_sde.gdb", layer="M274TaxPar").to_crs("EPSG:26986")
    neighborhoods = gpd.read_file(DATA / "neighborhoods/Neighborhoods.shp").to_crs("EPSG:26986")
    mbta_nodes = gpd.read_file(DATA / "mbta_rapid_transit/MBTA_NODE.shp").to_crs("EPSG:26986")
except Exception as e:
    print(f"Error loading data files: {e}")
    print("Please ensure the data files exist in the data/somerville directory")
    sys.exit(1)

# Join parcels with zoning
tax_parcels_reset = tax_parcels.reset_index(drop=True)
zoning_reset = zoning.reset_index(drop=True)
parcels_zoned = gpd.sjoin(
    tax_parcels_reset, 
    zoning_reset[['ZONECODE', 'ZONEDESC', 'geometry']], 
    how='left', 
    predicate='intersects'
)

# Get Gilman Square station and quarter-mile radius
mbta_filtered = gpd.sjoin(mbta_nodes, neighborhoods, how='inner', predicate='intersects')
gilman_square_loc = mbta_filtered[mbta_filtered['STATION'] == 'Gilman Square']
station = gilman_square_loc.geometry.iloc[0]
area = pf.circle(station, 0.25, 'mile', crs=parcels_zoned.crs)

# Mark origin (UR before upzoning vs NR to be upzoned)
def classify_zoning(zcode):
    if pd.isna(zcode):
        return 'Unknown'
    if zcode == 'UR':
        return 'Urban Residential'
    elif zcode == 'NR':
        return 'Neighborhood Residential'
    else:
        return 'Other'

parcels_zoned['zoning_group'] = parcels_zoned['ZONECODE'].apply(classify_zoning)

# Prepare candidates
parcels = parcels_zoned[parcels_zoned['POLY_TYPE'] != 'ROW']
streets = parcels_zoned[parcels_zoned['POLY_TYPE'] == 'ROW']
in_area = pf.select_parcels(parcels, area, how='within')

# Get candidates
was_nr = in_area['zoning_group'] == 'Neighborhood Residential'
candidates = in_area[was_nr | (in_area['zoning_group'] == 'Urban Residential')].copy()
candidates['origin'] = candidates['zoning_group'].apply(lambda x: 'Upzoned NR' if x == 'Neighborhood Residential' else 'Existing UR')

# NR parcels outside the area stay NR
still_nr = parcels[(parcels['zoning_group'] == 'Neighborhood Residential') & ~parcels.index.isin(in_area.index)]

print(f"Found {len(candidates)} candidate parcels in the quarter-mile radius")

# Define requirements - same as in the notebook
COVERAGE = 0.65
REQUIREMENTS = {
    'Apartment building': (
        pf.Requirements('current UR', setbacks={'front': 10, 'side': 5, 'rear': 10, 'side_nr': 20, 'rear_nr': 20},
                        building=(28, 44), min_lot_width=55, min_lot_depth=90, max_coverage=COVERAGE),
        pf.Requirements('GSU', setbacks={'front': 5, 'side': 5, 'rear': 5, 'side_nr': 20, 'rear_nr': 10},
                        building=(28, 44), max_coverage=COVERAGE),
    ),
}

# Build the site for screening
print("Building site and screening parcels...")
built_site = pf.build_site(candidates, streets=streets, neighbors={'nr': still_nr})

# Screen for current UR and GSU requirements
before, after = REQUIREMENTS['Apartment building']
before_result = pf.screen(built_site, before)
after_result = pf.screen(built_site, after)

# Create comparison
comparison = pf.compare(before_result, after_result, keep=['origin'])

# Display results
print("\n1. FEASIBILITY COMPARISON")
print("-" * 80)
summary = pf.summary_table(comparison, by='origin')
print(summary)

# Density factors (units per sf of lot area)
DENSITY_FACTORS = {
    'under_5000': 1500,      # 1 unit per 1,500 sf
    'at_least_5000': 1125,   # 1 unit per 1,125 sf
    'net_zero': 875          # 1 unit per 875 sf (Net Zero Ready + LEED Platinum)
}

def calculate_capacity(df, screen_result, scenario_name, max_stories):
    """Calculate housing capacity for a scenario."""
    capacity_data = []
    
    for idx, row in df.iterrows():
        lot_area = row['lot_area']
        
        if pd.isna(lot_area) or lot_area == 0:
            continue
        
        # Determine which density factor applies (assuming standard, no Net Zero)
        if lot_area < 5000:
            density_factor = DENSITY_FACTORS['under_5000']
        else:
            density_factor = DENSITY_FACTORS['at_least_5000']
        
        # Get buildable envelope area
        envelope_area = screen_result.df.loc[idx, 'envelope_area']
        if pd.isna(envelope_area):
            envelope_area = 0
        
        # Calculate capacity: (envelope_area × max_stories) / density_factor
        # Note: density_factor is SF per unit, so we divide
        if envelope_area > 0:
            capacity = int((envelope_area * max_stories) / density_factor)
        else:
            capacity = 0
        
        capacity_data.append({
            'parcel_index': idx,
            'lot_area': lot_area,
            'density_factor': density_factor,
            'envelope_area': envelope_area,
            'max_stories': max_stories,
            'housing_capacity': capacity,
            'scenario': scenario_name,
            'origin': row.get('origin', 'Unknown'),
            'feasible': screen_result.df.loc[idx, 'ok']
        })
    
    return pd.DataFrame(capacity_data)

# Calculate for current UR (max 4 stories)
print("\nCalculating capacities...")
current_capacity = calculate_capacity(comparison.df, before_result, 'Current UR', 4)

# Calculate for GSU (max 6 stories)
gsu_capacity = calculate_capacity(comparison.df, after_result, 'GSU (Proposed)', 6)

print("\n2. CURRENT UR CAPACITY (Max 4 stories)")
print("-" * 80)
feasible_count_cur = len(current_capacity[current_capacity['feasible']])
total_units_cur = current_capacity[current_capacity['feasible']]['housing_capacity'].sum()
print(f"Total feasible parcels: {feasible_count_cur}")
print(f"Total housing units possible: {total_units_cur:,}")
print("\nBy origin:")
for origin in sorted(current_capacity['origin'].unique()):
    subset = current_capacity[current_capacity['origin'] == origin]
    print(f"  {origin}:")
    print(f"    - Feasible parcels: {len(subset[subset['feasible']])}")
    print(f"    - Total units: {subset[subset['feasible']]['housing_capacity'].sum():,}")

print("\n3. GSU (PROPOSED) CAPACITY (Max 6 stories)")
print("-" * 80)
feasible_count_gsu = len(gsu_capacity[gsu_capacity['feasible']])
total_units_gsu = gsu_capacity[gsu_capacity['feasible']]['housing_capacity'].sum()
print(f"Total feasible parcels: {feasible_count_gsu}")
print(f"Total housing units possible: {total_units_gsu:,}")
print("\nBy origin:")
for origin in sorted(gsu_capacity['origin'].unique()):
    subset = gsu_capacity[gsu_capacity['origin'] == origin]
    print(f"  {origin}:")
    print(f"    - Feasible parcels: {len(subset[subset['feasible']])}")
    print(f"    - Total units: {subset[subset['feasible']]['housing_capacity'].sum():,}")

print("\n4. CAPACITY COMPARISON & ANALYSIS")
print("-" * 80)

# Merge capacity data for comparison
merged = pd.merge(
    current_capacity[['parcel_index', 'housing_capacity', 'origin']],
    gsu_capacity[['parcel_index', 'housing_capacity']],
    on='parcel_index',
    suffixes=('_current', '_gsu')
)

merged['capacity_increase'] = merged['housing_capacity_gsu'] - merged['housing_capacity_current']

# Summary statistics
total_current = merged['housing_capacity_current'].sum()
total_gsu = merged['housing_capacity_gsu'].sum()
total_increase = merged['capacity_increase'].sum()

print(f"Total capacity (Current UR):  {total_current:,} units")
print(f"Total capacity (GSU):         {total_gsu:,} units")
print(f"Net increase:                 {total_increase:,} units")
if total_current > 0:
    print(f"Percent increase:             {(total_increase / total_current * 100):.1f}%")

print("\n" + "=" * 80)
print("SUMMARY TABLE: Feasible Parcels & Capacity by Origin")
print("=" * 80)

summary_by_origin = []
for origin in sorted(['Existing UR', 'Upzoned NR']):
    current_subset = current_capacity[(current_capacity['origin'] == origin) & (current_capacity['feasible'])]
    gsu_subset = gsu_capacity[(gsu_capacity['origin'] == origin) & (gsu_capacity['feasible'])]
    
    summary_by_origin.append({
        'Origin': origin,
        'Feasible (Current UR)': len(current_subset),
        'Capacity (Current UR)': current_subset['housing_capacity'].sum(),
        'Feasible (GSU)': len(gsu_subset),
        'Capacity (GSU)': gsu_subset['housing_capacity'].sum(),
        'Feasible Increase': len(gsu_subset) - len(current_subset),
        'Capacity Increase': gsu_subset['housing_capacity'].sum() - current_subset['housing_capacity'].sum()
    })

summary_df = pd.DataFrame(summary_by_origin)
print(summary_df.to_string(index=False))

# Save detailed results
merged.to_csv('apartment_building_capacity.csv', index=False)
print(f"\nDetailed parcel-level results saved to: apartment_building_capacity.csv")

print("=" * 80)
