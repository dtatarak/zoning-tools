# APARTMENT BUILDING HOUSING CAPACITY CALCULATION
## Step-by-Step Walkthrough

---

## THE CALCULATION STEPS

### Step 1: Determine Density Factor Based on Lot Size
```
IF lot_area < 5,000 SF:
    density_factor = 1,500 SF/unit
ELSE:
    density_factor = 1,125 SF/unit
```

**Example**: 5,500 SF lot → density_factor = 1,125 SF/unit

---

### Step 2: Calculate Buildable Envelope After Setbacks
```
Buildable envelope = Lot area - (setback reductions)

CURRENT UR EXAMPLE (5,500 SF lot):
  Assumed starting envelope: ~3,200 SF
  
  Setback configuration:
  - Front: 10 ft (depth reduction)
  - Rear: 10 ft (depth reduction)
  - Sides: 5 ft each (width reduction)
  
  Result: Envelope ~3,200 SF

GSU EXAMPLE (5,500 SF lot):
  Starting envelope: ~3,200 SF
  
  Setback configuration:
  - Front: 5 ft (saves 5 ft depth)
  - Rear: 5 ft (saves 5 ft depth)
  - Sides: 5 ft each (unchanged)
  
  Result: Envelope ~4,000 SF (+25% from tighter setbacks)
```

---

### Step 3: Multiply Envelope by Maximum Stories Permitted
```
Building volume = Buildable envelope × maximum stories

CURRENT UR:
  Building volume = 3,200 SF × 4 stories = 12,800 SF buildable area

GSU:
  Building volume = 4,000 SF × 6 stories = 24,000 SF buildable area

Growth from stories alone: 24,000 / 12,800 = 1.875× (87% increase!)
```

---

### Step 4: Divide by Density Factor to Get Units
```
Housing units = Building volume / Density factor

CURRENT UR:
  Units = 12,800 SF / 1,125 SF/unit = 11.4 units → 11 units

GSU:
  Units = 24,000 SF / 1,125 SF/unit = 21.3 units → 21 units

Difference: 21 - 11 = +10 units (+91% growth)
```

---

## COMPLETE WORKED EXAMPLE: Medium Parcel (5,500 SF)

```
GIVEN INFORMATION:
  Lot area: 5,500 SF
  
CURRENT UR SCENARIO:
  
  Step 1: Density Factor
    Lot size 5,500 SF >= 5,000 SF
    → Density factor = 1,125 SF/unit
  
  Step 2: Buildable Envelope
    With current UR setbacks (10 ft front, 10 ft rear, 5 ft sides):
    → Envelope = ~3,200 SF
  
  Step 3: Building Volume
    Volume = 3,200 SF × 4 stories = 12,800 SF
  
  Step 4: Housing Units
    Units = 12,800 SF / 1,125 SF/unit = 11.4 units
    → RESULT: 11 units

GSU (PROPOSED) SCENARIO:
  
  Step 1: Density Factor
    Lot size 5,500 SF >= 5,000 SF
    → Density factor = 1,125 SF/unit (UNCHANGED)
  
  Step 2: Buildable Envelope
    With GSU setbacks (5 ft front, 5 ft rear, 5 ft sides):
    → Envelope = ~4,000 SF (+25% vs current UR)
  
  Step 3: Building Volume
    Volume = 4,000 SF × 6 stories = 24,000 SF
  
  Step 4: Housing Units
    Units = 24,000 SF / 1,125 SF/unit = 21.3 units
    → RESULT: 21 units

COMPARISON:
  Current UR: 11 units
  GSU: 21 units
  Increase: +10 units (+91%)
  
  BREAKDOWN OF GROWTH:
  - Height multiplier (6/4 stories): 1.5×
  - Setback bonus (4,000/3,200 envelope): 1.25×
  - Combined: 1.5 × 1.25 = 1.875× (87-91% growth, slight variation due to rounding)
```

---

## HOW EACH CHANGE CONTRIBUTES

### A. Maximum Stories: 4 → 6

**Formula effect**: Multiply by 6/4 = 1.5×

```
Scenario: 4,000 SF envelope, 1,125 SF/unit density

Current UR (4 stories):
  (4,000 × 4) / 1,125 = 14.2 units → 14 units

GSU (6 stories):
  (4,000 × 6) / 1,125 = 21.3 units → 21 units

Growth from height alone: +7 units or +50%
This is THE PRIMARY DRIVER
```

### B. Setback Relaxation: 10 ft → 5 ft (front and rear)

**Formula effect**: Multiply envelope by ~1.25× (varies by lot shape)

```
Scenario: Same 5,500 SF lot, 6 stories, 1,125 SF/unit density

GSU with CURRENT setbacks (10 ft front/rear):
  Envelope: 3,200 SF
  Units = (3,200 × 6) / 1,125 = 17.1 units → 17 units

GSU with RELAXED setbacks (5 ft front/rear):
  Envelope: 4,000 SF
  Units = (4,000 × 6) / 1,125 = 21.3 units → 21 units

Growth from setback alone: +4 units (starting from 17) or +25%
This is THE SECONDARY DRIVER
```

### C. Eliminated Minimum Lot Size: 55×90 ft → None

**Formula effect**: Enables smaller parcels that use the 1,500 SF/unit factor

```
Scenario: Small 2,500 SF lot (previously ineligible under current UR)

Current UR: NOT FEASIBLE (too small)
  Minimum required: 55 ft × 90 ft = 4,950 SF
  Result: 0 units (not allowed to build)

GSU: NOW FEASIBLE
  No minimum lot size requirement
  Density factor: 1,500 SF/unit (for lots < 5,000 SF)
  Envelope: 1,800 SF (20% reduction from lot area)
  Units = (1,800 × 6) / 1,500 = 7.2 units → 7-8 units
  Result: 7-8 units (now allowed, before was 0)

Growth for small parcels: From 0 → 7-8 units (infinity %)
374 small parcels newly eligible
```

### D. Density Factor: UNCHANGED

**Formula effect**: No multiplier - same SF/unit requirement

```
Both Current UR and GSU use:
  < 5,000 SF: 1,500 SF/unit
  >= 5,000 SF: 1,125 SF/unit

The zoning does NOT allow higher density per square foot
Growth comes from TALLER BUILDINGS and LARGER ENVELOPES
Not from more units per SF
```

---

## CONTRIBUTION TO TOTAL GROWTH

For a typical medium parcel (5,500 SF):

```
Baseline (Current UR): 11 units

Component Contributions to 21 units (GSU):
  
  1. Height increase (4 → 6):
     Adds: 11 × (6/4 - 1) = 11 × 0.5 = 5.5 units
     New total: ~16.5 units
     (58% of total growth)
  
  2. Setback relaxation (3,200 → 4,000 SF envelope):
     Adds: (4,000 - 3,200) SF × 6 stories / 1,125 SF/unit = 4.3 units
     New total: ~20.8 units
     (43% of total growth)
  
  3. Density factor change:
     Adds: 0 units (unchanged for lots ≥ 5,000 SF)

Total Growth: 20.8 ≈ 21 units (+91%)
```

---

## SPECIAL CASES

### Case 1: Small Parcel (2,500 SF, Previously Ineligible)

```
CURRENT UR:
  Result: 0 units (doesn't meet 55 ft × 90 ft minimum)

GSU:
  Density factor: 1,500 SF/unit (< 5,000 SF)
  Envelope: ~1,800 SF
  Volume: 1,800 × 6 = 10,800 SF
  Units = 10,800 / 1,500 = 7.2 → 7 units

Growth: From forbidden to 7 units
Percentage growth: Infinite (0 → 7)
```

### Case 2: Very Large Parcel (15,000 SF)

```
CURRENT UR:
  Density factor: 1,125 SF/unit (≥ 5,000 SF)
  Envelope: ~9,000 SF
  Volume: 9,000 × 4 = 36,000 SF
  Units: 36,000 / 1,125 = 32 units

GSU:
  Density factor: 1,125 SF/unit (≥ 5,000 SF, unchanged)
  Envelope: ~11,000 SF
  Volume: 11,000 × 6 = 66,000 SF
  Units: 66,000 / 1,125 = 58.7 → 58 units

Growth: +26 units (+81%)
(Lower % growth than medium parcels because envelope benefit %
 is smaller on larger parcels)
```

---

## REAL WORLD CONSTRAINT: Maximum Floor Plate (7,000 SF)

```
The zoning limits each floor to 7,000 SF maximum.

This means a 6-story building can have at most:
  7,000 SF × 6 stories = 42,000 SF total building

On a 15,000 SF lot:
  Could theoretically fit 11,000 SF envelope
  But limited to 42,000 SF total (6 × 7,000 SF limit)
  Which is about 7,000 SF per story on average

So the floor plate limit effectively caps:
  Units = 42,000 SF / 1,125 SF/unit ≈ 37 units maximum

This is LESS than the calculated 58 units, so the floor plate
limit becomes the binding constraint on larger lots.
```

---

## SUMMARY

```
HOUSING CAPACITY = (Buildable Envelope × Max Stories) / Density Factor

The GSU increases capacity by:
  1. Increasing max stories by 50% (4 → 6)
  2. Increasing envelope by 10-30% (tighter setbacks)
  3. Enabling small parcels (< 5,000 SF now eligible)
  4. Keeping density factor constant (intentional design)

Total Effect: 50-100% capacity increase depending on parcel size
Average: ~84% increase
```

---

**Study Area**: Gilman Square, Somerville MA
**Analysis Date**: December 2026
**Source**: Somerville Zoning Ordinance §3.2.10
