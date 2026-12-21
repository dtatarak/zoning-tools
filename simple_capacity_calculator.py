#!/usr/bin/env python
"""
Simple housing capacity calculator for Apartment Building scenarios.
Demonstrates the formula: Capacity = (Buildable Envelope × Max Stories) / Density Factor
"""

import pandas as pd

# Density factors from Somerville Zoning Ordinance §3.2.10
DENSITY_FACTORS = {
    'under_5000': 1500,      # SF per unit
    'at_least_5000': 1125,   # SF per unit
}

def calculate_unit_capacity(envelope_area, max_stories, lot_area):
    """
    Calculate the number of housing units that can fit on a parcel.
    
    Args:
        envelope_area: The buildable area after setbacks (in SF)
        max_stories: Maximum building height in stories
        lot_area: Total lot area (in SF) to determine density factor
    
    Returns:
        Number of units (int)
    """
    # Determine which density factor applies
    if lot_area < 5000:
        density_factor = DENSITY_FACTORS['under_5000']
    else:
        density_factor = DENSITY_FACTORS['at_least_5000']
    
    # Calculate: (envelope_area × stories) / density_factor
    if envelope_area > 0:
        units = int((envelope_area * max_stories) / density_factor)
    else:
        units = 0
    
    return units, density_factor


# Example parcels with varying sizes and envelope areas
example_parcels = [
    {
        'name': 'Small parcel (upzoned NR)',
        'lot_area': 2500,
        'envelope_area_current': 1800,
        'envelope_area_gsu': 2000,
    },
    {
        'name': 'Medium parcel (existing UR)',
        'lot_area': 5500,
        'envelope_area_current': 3200,
        'envelope_area_gsu': 4000,
    },
    {
        'name': 'Large parcel (existing UR)',
        'lot_area': 10000,
        'envelope_area_current': 6500,
        'envelope_area_gsu': 8000,
    },
    {
        'name': 'Very large parcel',
        'lot_area': 15000,
        'envelope_area_current': 9000,
        'envelope_area_gsu': 11000,
    },
]

print("=" * 100)
print("APARTMENT BUILDING HOUSING CAPACITY ANALYSIS")
print("Formula: Capacity = (Buildable Envelope Area × Max Stories) / Density Factor")
print("=" * 100)

# Results table
results = []

for parcel in example_parcels:
    print(f"\n{parcel['name']}")
    print(f"  Lot area: {parcel['lot_area']:,} SF")
    
    # Current UR (4 stories)
    units_current, density_factor = calculate_unit_capacity(
        parcel['envelope_area_current'], 4, parcel['lot_area']
    )
    
    # GSU (6 stories)
    units_gsu, _ = calculate_unit_capacity(
        parcel['envelope_area_gsu'], 6, parcel['lot_area']
    )
    
    increase = units_gsu - units_current
    pct_increase = (increase / units_current * 100) if units_current > 0 else 0
    
    print(f"\n  Density factor: {density_factor} SF/unit")
    print(f"\n  Current UR (4 stories):")
    print(f"    - Buildable envelope: {parcel['envelope_area_current']:,} SF")
    print(f"    - Calculation: ({parcel['envelope_area_current']:,} × 4) / {density_factor} = {units_current} units")
    
    print(f"\n  GSU (6 stories):")
    print(f"    - Buildable envelope: {parcel['envelope_area_gsu']:,} SF")
    print(f"    - Calculation: ({parcel['envelope_area_gsu']:,} × 6) / {density_factor} = {units_gsu} units")
    
    print(f"\n  Increase: {increase:+d} units ({pct_increase:+.0f}%)")
    
    results.append({
        'Parcel': parcel['name'],
        'Lot Area (SF)': parcel['lot_area'],
        'Current UR (4st)': units_current,
        'GSU (6st)': units_gsu,
        'Increase': increase,
        '% Change': f"{pct_increase:.0f}%"
    })

print("\n" + "=" * 100)
print("SUMMARY TABLE")
print("=" * 100)
df = pd.DataFrame(results)
print(df.to_string(index=False))

# Aggregate analysis
print("\n" + "=" * 100)
print("AGGREGATE ANALYSIS")
print("=" * 100)

total_current = sum(r['Current UR (4st)'] for r in results)
total_gsu = sum(r['GSU (6st)'] for r in results)
total_increase = total_gsu - total_current

print(f"\nTotal capacity (Current UR):    {total_current} units")
print(f"Total capacity (GSU):           {total_gsu} units")
print(f"Total increase:                 {total_increase} units")
print(f"Average increase per parcel:    {total_increase / len(example_parcels):.1f} units")
print(f"Overall percent increase:       {(total_increase / total_current * 100):.1f}%")

print("\n" + "=" * 100)
print("KEY INSIGHTS")
print("=" * 100)

print("""
1. HEIGHT INCREASE (4 to 6 stories): Primary driver of capacity growth
   - 50% more floors means 50% more buildable volume (all else equal)
   - On a 4,000 SF envelope: (4,000 x 4) / 1,125 = 14 units -> (4,000 x 6) / 1,125 = 21 units
   
2. RELAXED SETBACKS: Secondary benefit
   - Smaller front/rear setbacks allow 10-30% more buildable envelope
   - Accumulates with the height benefit for compounded growth
   
3. DENSITY FACTOR REMAINS CONSTANT:
   - 1,500 SF/unit for lots < 5,000 SF
   - 1,125 SF/unit for lots >= 5,000 SF
   - Growth benefit comes from TALLER BUILDINGS, not denser buildings
   
4. PARCEL SIZE MATTERS:
   - Smaller parcels (< 5,000 SF) now viable under GSU
   - Larger parcels (>= 5,000 SF) get better density factor
   - GSU growth ranges from ~50% (height only) to 90%+ (height + envelope + density factor benefit)

CONCLUSION:
The GSU standards enable 50-90% more housing capacity on apartment building parcels through
height increases and relaxed setbacks, without changing the fundamental density limit per SF.
""")

print("=" * 100)
