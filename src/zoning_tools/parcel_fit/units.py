"""Unit conversion between real-world units and the length unit of a projected CRS."""

_METERS_PER = {'m': 1.0, 'meter': 1.0, 'meters': 1.0, 'km': 1000.0, 'ft': 0.3048, 'foot': 0.3048, 'feet': 0.3048,
               'mile': 1609.344, 'miles': 1609.344, 'mi': 1609.344}


def meters_per(unit):
    """Meters in one `unit` ('m', 'km', 'ft', 'mile')."""
    try:
        return _METERS_PER[unit.lower()]
    except KeyError:
        raise ValueError(f'unknown unit {unit!r}; use one of {sorted(set(_METERS_PER))}') from None


def crs_meters_per_unit(crs):
    """Meters in one unit of the CRS. Raises for geographic CRSs, whose units are degrees."""
    if crs is None or not crs.is_projected:
        raise ValueError('parcels need a projected CRS (for example a state plane); reproject with .to_crs() first')
    return crs.axis_info[0].unit_conversion_factor


def crs_units_per(unit, crs):
    """CRS length units in one `unit`; `unit=None` means the CRS's own unit."""
    return 1.0 if unit is None else meters_per(unit) / crs_meters_per_unit(crs)
