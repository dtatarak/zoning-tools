"""Summary tables for a Comparison."""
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


def profile_table(comp, columns=('lot_area', 'lot_width', 'lot_depth', 'after_envelope_area')):
    """Median of the given columns, and the number of parcels, for each outcome."""
    table = comp.df.groupby('change').agg(parcels=('lot_area', 'size'), **{f'median_{c}': (c, 'median') for c in columns})
    return table.reindex(comp.order).round(0)
