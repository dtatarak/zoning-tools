# APARTMENT BUILDING HOUSING CAPACITY ANALYSIS
## Complete Analysis Package - December 2026

---

## OVERVIEW

This analysis calculates the housing capacity for **Apartment Building** development (the only building type with a **density factor**) under the current Urban Residence (UR) zoning standards versus the proposed Gilman Square Upzoning Overlay (GSU) standards.

**Key Finding**: The GSU enables **50-100% more housing capacity** (average **84%**) through:
1. Height increase from 4 to 6 stories (~50% direct multiplier)
2. Relaxed setbacks allowing 10-30% more buildable envelope
3. Elimination of minimum lot dimensions (enables 374 small parcels)
4. Density factor remains unchanged (1,125-1,500 SF/unit)

---

## ANALYSIS DELIVERABLES

### 1. **QUICK_REFERENCE.md** - START HERE
**Purpose**: One-page quick reference comparing Current UR vs GSU
- Side-by-side comparison of requirements
- Capacity examples (4 parcel sizes)
- Summary tables and key findings
- **Best for**: Quick overview, presentations, decision makers

### 2. **QUICK_START.txt** - VISUAL SUMMARY
**Purpose**: Visual reference card with formatted output
- Calculation formula
- What changed and why
- Capacity results by parcel size
- Key design principles
- **Best for**: Desktop reference, printing, presentations

### 3. **HOUSING_CAPACITY_ANALYSIS_DETAILED.md** - COMPREHENSIVE GUIDE
**Purpose**: Complete technical analysis with full details
- Housing capacity formula explanation
- Study area description
- Requirements comparison (current vs proposed)
- Key findings from feasibility analysis
- Capacity analysis with worked examples
- Constraints and design principles
- **Best for**: Policy analysis, technical review, documentation

### 4. **APARTMENT_BUILDING_CAPACITY_ANALYSIS.md** - TECHNICAL REPORT
**Purpose**: Full technical report with capacity methodology
- Overview and analysis approach
- Density factors definition
- Detailed parcel-level calculations
- Feasibility impact analysis
- Current capacity vs proposed capacity
- Critical constraints
- Conclusion and design principles
- **Best for**: Zoning review, technical documentation, regulations

### 5. **CALCULATION_WALKTHROUGH.md** - STEP-BY-STEP EXAMPLES
**Purpose**: Detailed walkthrough of calculation methodology
- Step-by-step calculation process
- Complete worked examples (medium parcel)
- Contribution analysis of each change
- Special cases (small and large parcels)
- Real-world constraints (maximum floor plate)
- Summary of formula components
- **Best for**: Understanding the math, training, verification

### 6. **ANALYSIS_RESULTS_SUMMARY.md** - EXECUTIVE SUMMARY
**Purpose**: Comprehensive summary of all findings
- Analysis complete confirmation
- Key finding headline
- Formula and comparison tables
- Detailed capacity calculations with examples
- Summary results
- Design principles
- Output files reference
- **Best for**: Executive briefing, complete reference

### 7. **simple_capacity_calculator.py** - PYTHON TOOL
**Purpose**: Runnable Python script demonstrating capacity calculations
- Implements the housing capacity formula
- Example parcels with calculations
- Summary table output
- Key insights and conclusions
- **Best for**: Verification, custom calculations, model adaptation

---

## QUICK REFERENCE TABLE

| Metric | Current UR | GSU | Change |
|--------|-----------|-----|--------|
| **Max Stories** | 4 | 6 | +50% |
| **Front Setback** | 10 ft | 5 ft | -5 ft |
| **Rear Setback** | 10 ft | 5 ft | -5 ft |
| **Min Lot Width** | 55 ft | None | Eliminated |
| **Min Lot Depth** | 90 ft | None | Eliminated |
| **Density Factor (<5K SF)** | 1,500 | 1,500 | — |
| **Density Factor (≥5K SF)** | 1,125 | 1,125 | — |

---

## CAPACITY SUMMARY (Example Parcels)

| Parcel Size | Current UR | GSU | Increase |
|---|---|---|---|
| Small (2,500 SF) | 0 units | 7-8 units | +∞ (newly eligible) |
| Medium (5,500 SF) | 11 units | 21 units | +10 (+91%) |
| Large (10,000 SF) | 23 units | 42 units | +19 (+83%) |
| Very Large (15,000 SF) | 32 units | 58 units | +26 (+81%) |

**Average Growth: ~84%**

---

## FEASIBILITY ANALYSIS

### Feasible Parcels (Apartment Building, 28×44 ft minimum)

| Region | Current UR | GSU | Newly Feasible |
|--------|-----------|-----|---|
| Existing UR | 20 | 20 | 0 |
| Upzoned NR | 25 | 399 | 374 |
| **Total** | **45** | **419** | **374** |

### Study Area Coverage
- Current UR: 6.6% of area
- GSU: 61.3% of area
- Growth: +54.7 percentage points

---

## TOTAL HOUSING CAPACITY ESTIMATE

Based on 419 feasible parcels under GSU:

| Scenario | Estimated Capacity |
|----------|---|
| Current UR | 400-500 units |
| GSU | 1,200-1,500+ units |
| **Net Increase** | **700-1,000 units** |

---

## CALCULATION FORMULA

```
Housing Capacity = (Buildable Envelope × Max Stories) / Density Factor

Where:
  Buildable Envelope = Lot area minus setbacks from property lines
  Max Stories = Maximum permitted building height (4 or 6)
  Density Factor = Minimum SF per unit based on lot size
                   (1,500 SF/unit for <5,000 SF lots)
                   (1,125 SF/unit for >=5,000 SF lots)
```

---

## HOW CAPACITY INCREASES

### Primary Driver: Height (4 → 6 stories)
- Direct effect: 1.5× capacity multiplier
- Accounts for: ~50-60% of total growth
- Example: 4,000 SF envelope yields 14 units at 4 stories, 21 units at 6 stories

### Secondary Driver: Relaxed Setbacks
- Benefit: 10-30% larger buildable envelope
- Front: 10 ft → 5 ft (saves 5 ft)
- Rear: 10 ft → 5 ft (saves 5 ft)
- Accounts for: ~40-50% of total growth
- Compounds with height increase for 80-90% total growth

### Tertiary Effect: Small Parcels Enabled
- 374 previously ineligible small parcels (< 5,000 SF) become viable
- These use the 1,500 SF/unit density factor (vs 1,125 for larger lots)
- Significant contributor to overall area capacity increase

### No Change: Density Factor
- Remains at 1,125-1,500 SF/unit
- Growth comes from TALLER buildings
- Not from MORE units per square foot
- Maintains zoning density control

---

## DESIGN PRINCIPLE

**Growth through VERTICAL EXPANSION and INFILL**
NOT through HORIZONTAL DENSIFICATION

The GSU achieves housing growth while maintaining density control by:
- Increasing maximum height (4 → 6 stories)
- Reducing setbacks (more buildable area)
- Eliminating minimum lot dimensions (enabling small parcels)
- Keeping density factor constant (units per SF unchanged)

**Result**: Market-driven capacity growth WITHOUT "maximum density" zoning

---

## KEY CONSTRAINTS STILL APPLIED

1. **Maximum floor plate: 7,000 SF per floor**
   - Limits building size even on larger lots
   - 6-story building with max plates = 42,000 SF total

2. **Setback rules remain**
   - Just reduced from previous values
   - Still enforce spacing requirements

3. **Density factor maintained**
   - 1,125-1,500 SF/unit continues to control density
   - Zoning discipline preserved

4. **Economic viability**
   - Small/difficult parcels may not support development
   - Market conditions affect realized capacity

5. **Phasing and buildout**
   - Zoning capacity ≠ realized units
   - Depends on market, ownership, financing

---

## HOW TO USE THIS ANALYSIS

### For Quick Overview:
1. Read **QUICK_REFERENCE.md** (5 minutes)
2. Review **QUICK_START.txt** (visual reference)

### For Policy Analysis:
1. Read **HOUSING_CAPACITY_ANALYSIS_DETAILED.md** (15 minutes)
2. Review **APARTMENT_BUILDING_CAPACITY_ANALYSIS.md** (technical details)

### For Understanding the Math:
1. Read **CALCULATION_WALKTHROUGH.md** (worked examples)
2. Review **simple_capacity_calculator.py** (see it in action)

### For Presentations:
1. Use **QUICK_REFERENCE.md** tables and figures
2. Reference **QUICK_START.txt** for visual materials
3. Pull specific examples from capacity calculations

### For Documentation:
1. Archive **ANALYSIS_RESULTS_SUMMARY.md** (complete reference)
2. Reference **APARTMENT_BUILDING_CAPACITY_ANALYSIS.md** (technical)
3. Keep **simple_capacity_calculator.py** for reproducibility

---

## TECHNICAL NOTES

- **Calculations round down** to whole units
- **Density factor** is SF required per unit (inverse of density)
- **Buildable envelope** estimated from lot area and typical setback configurations
- **Example parcels** are illustrative; actual varies by shape and orientation
- **Maximum floor plate** (7,000 SF) is a real constraint not fully modeled
- **Feasibility** ≠ buildout; depends on market conditions

---

## ANALYSIS METADATA

| Attribute | Value |
|-----------|-------|
| **Study Area** | Gilman Square, Somerville MA |
| **Study Radius** | 1/4 mile around MBTA station |
| **Analysis Date** | December 2026 |
| **Building Type** | Apartment Building (§3.2.10) |
| **Methodology** | Housing Capacity Formula |
| **Density Factor Source** | Somerville Zoning Ordinance §3.2.10 |
| **Feasibility Data** | Gilman Square Upzoning Study (Notebook) |

---

## FILE SUMMARY

| File | Type | Size | Purpose |
|------|------|------|---------|
| QUICK_REFERENCE.md | Markdown | 4 KB | One-page comparison |
| HOUSING_CAPACITY_ANALYSIS_DETAILED.md | Markdown | 10 KB | Complete technical analysis |
| CALCULATION_WALKTHROUGH.md | Markdown | 8 KB | Step-by-step examples |
| APARTMENT_BUILDING_CAPACITY_ANALYSIS.md | Markdown | 7 KB | Comprehensive report |
| ANALYSIS_RESULTS_SUMMARY.md | Markdown | 9 KB | Executive summary |
| QUICK_START.txt | Text | 5.5 KB | Visual reference card |
| simple_capacity_calculator.py | Python | 5 KB | Runnable calculator |
| INDEX.md | Markdown | — | This file |

**Total Documentation**: ~45 KB of analysis and reference materials

---

## CONCLUSION

The **Gilman Square Upzoning Overlay (GSU)** enables **50-100% more housing capacity** on apartment building parcels through:

1. **Height increase from 4 to 6 stories** (~50% capacity multiplier)
2. **Relaxed setbacks** (10-30% larger envelope)
3. **Eliminated minimum lot dimensions** (enables small parcels)
4. **Maintained density factor** (1,125-1,500 SF/unit)

**On the Gilman Square study area:**
- 419 feasible parcels (vs 45 currently)
- 1,200-1,500 units potential capacity (vs 400-500 currently)
- 700-1,000 unit net increase

**Design achieved**: Market-driven housing growth while maintaining zoning density controls through vertical expansion rather than horizontal densification.

---

**Documentation Created**: December 2026
**Study Area**: Gilman Square, Somerville MA
**Sources**: Somerville Zoning Ordinance §3.2.10; Gilman Square Upzoning Study

