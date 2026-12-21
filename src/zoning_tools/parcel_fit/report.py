"""Summary tables for a Comparison."""
import numpy as np
import pandas as pd

from .screening import ok_column


def summary_table(comp, by=None):
    """Parcel counts by outcome (and by the `by` column, if given), with % feasible before and after."""
    order, df = comp.order, comp.df
    if by is None:
        table = df.groupby('change').size().reindex(order, fill_value=0).to_frame().T
        table.index = ['All parcels']
    else:
        table = df.groupby([by, 'change']).size().unstack(fill_value=0).reindex(columns=order, fill_value=0)
        table.loc['All parcels'] = table.sum()
    table.columns.name = None
    both, gained, lost, _ = order
    table['Total'] = table[order].sum(axis=1)
    table[f'% feasible, {comp.before.requirements.name}'] = ((table[both] + table[lost]) / table['Total'] * 100).round(1)
    table[f'% feasible, {comp.after.requirements.name}'] = ((table[both] + table[gained]) / table['Total'] * 100).round(1)
    return table


def footprint_sensitivity(comp, vary_before=False):
    """Parcels that fit under each set of requirements, by assumed minimum building footprint.

    Both screens must have been run with `footprints=` covering the sizes to show (the `after` screen's footprints
    are used). With vary_before=False the `before` count stays at its own minimum building; set it to True when the
    footprint is an assumption shared by both sets of requirements.
    """
    before, after = comp.before, comp.after
    unit = after.requirements.unit
    counts = {}
    for size in after.footprints:
        col = ok_column(size)
        if vary_before and col not in before.df:
            raise KeyError(f'screen `before` with footprints={after.footprints} to vary its footprint')
        counts[f'{size[0]:g} x {size[1]:g} {unit}'] = [int(before.df[col if vary_before else 'ok'].sum()), int(after.df[col].sum())]
    return pd.DataFrame(counts, index=[before.requirements.name, after.requirements.name])


def housing_capacity(result, floors, density_factor):
    """Dwelling units each parcel of a ScreenResult can hold: building footprint x floors / density factor.

    The footprint is the buildable envelope, capped at the lot coverage limit (`max_coverage` of the requirements,
    as a fraction of the lot area) if there is one.

    floors          number of floors allowed
    density_factor  lot area (in the requirements' unit squared) per dwelling unit: a number, or a function of the lot
                    area that returns one (for factors that depend on lot size)
    Units are rounded down per parcel. A parcel that fails the screen (`ok` is False) holds none.
    """
    df = result.df
    footprint = df['envelope_area']
    if result.requirements.max_coverage is not None:
        footprint = np.minimum(footprint, result.requirements.max_coverage * df['lot_area'])
    factor = df['lot_area'].map(density_factor) if callable(density_factor) else density_factor
    units = np.floor(footprint * floors / factor)
    return units.where(df['ok'], 0).fillna(0).astype(int)


def capacity_table(comp, floors, density_factor, by=None):
    """Housing capacity before and after, in total (and by the `by` column, if given).

    floors          (floors before, floors after)
    density_factor  as for housing_capacity, applied to both
    """
    units = pd.DataFrame({'before': housing_capacity(comp.before, floors[0], density_factor).to_numpy(),
                          'after': housing_capacity(comp.after, floors[1], density_factor).to_numpy()},
                         index=comp.df.index)
    if by is None:
        table = units.sum().to_frame().T
        table.index = ['All parcels']
    else:
        table = units.groupby(comp.df[by].to_numpy()).sum()
        table.index.name = None
        table.loc['All parcels'] = table.sum()
    table['Added'] = table['after'] - table['before']
    table['% change'] = (table['Added'] / table['before'].replace(0, np.nan) * 100).round(1)
    table.columns = [f'Capacity, {comp.before.requirements.name}', f'Capacity, {comp.after.requirements.name}',
                     'Added units', '% change']
    return table


def profile_table(comp, columns=('lot_area', 'lot_width', 'lot_depth', 'after_envelope_area')):
    """Median of the given columns, and the number of parcels, for each outcome."""
    table = comp.df.groupby('change').agg(parcels=('lot_area', 'size'), **{f'median_{c}': (c, 'median') for c in columns})
    return table.reindex(comp.order).round(0)
