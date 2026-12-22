"""Helpers shared by the plotting modules."""
import re

import numpy as np


def limit(value, finite):
    """A color-scale limit: a number, a percentile as a string like 'p99', or None for the data's own limit."""
    if isinstance(value, str):
        if not re.fullmatch(r'p\d+(\.\d+)?', value):
            raise ValueError(f"limit {value!r} should be a number or a percentile such as 'p99'")
        return float(np.percentile(finite, float(value[1:]))) if len(finite) else None
    return value
