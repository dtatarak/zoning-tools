"""Lot geometry: edge classification, setback envelopes and rectangle-fit tests.

Everything here works in the CRS's own length unit; unit conversion to feet/meters is done by the caller.
"""
import math

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon
from shapely.geometry.polygon import orient


def classify_edges(geom, is_front, abutting, simplify, min_edge):
    """Split a lot boundary into segments tagged front/side/rear and find the primary frontage angle.

    is_front(seg)        True if the segment runs along a street
    abutting             {name: test(seg)} for each kind of neighbour that changes setbacks
    simplify, min_edge   noise tolerances in CRS units (vertices closer than `simplify`, edges shorter than `min_edge`)

    The longest front edge is the primary front; other non-front edges facing away from it are rear edges and the
    rest are side edges. Returns (simplified lot polygon, list of segment dicts, primary frontage angle or None).
    """
    geom = geom.simplify(simplify)
    if isinstance(geom, MultiPolygon):
        geom = max(geom.geoms, key=lambda g: g.area)
    geom = orient(geom, 1.0)        # counter-clockwise, so the outward normal is to the right of each segment
    rows = []
    for (x0, y0), (x1, y1) in zip(list(geom.exterior.coords)[:-1], list(geom.exterior.coords)[1:]):
        length = math.hypot(x1 - x0, y1 - y0)
        if length < min_edge:
            continue
        seg = LineString([(x0, y0), (x1, y1)])
        rows.append({'seg': seg, 'nx': (y1 - y0) / length, 'ny': -(x1 - x0) / length, 'length': length,
                     'dx': x1 - x0, 'dy': y1 - y0, 'front': bool(is_front(seg)),
                     'abuts': {name: bool(test(seg)) for name, test in abutting.items()}})
    fronts = [r for r in rows if r['front']]
    if not fronts:
        return geom, rows, None
    primary = max(fronts, key=lambda r: r['length'])
    for r in rows:
        facing_away = r['nx'] * primary['nx'] + r['ny'] * primary['ny'] < -0.5
        r['kind'] = 'front' if r['front'] else ('rear' if facing_away else 'side')
    return geom, rows, math.degrees(math.atan2(primary['dy'], primary['dx']))


def lot_dimensions(lot, rows, angle):
    """Lot width (frontage length along the primary front) and depth (perpendicular extent)."""
    rotated = affinity.rotate(lot, -angle, origin=lot.centroid)
    _, miny, _, maxy = rotated.bounds
    along_primary = [r['length'] for r in rows if r['front']
                     and abs((math.degrees(math.atan2(r['dy'], r['dx'])) - angle + 90) % 180 - 90) < 15]
    return sum(along_primary), maxy - miny


def _setback(setbacks, edge):
    """Setback for an edge: the plain kind ('side') or the largest '<kind>_<neighbour>' value that applies."""
    values = [setbacks[edge['kind']]]
    values += [setbacks[f"{edge['kind']}_{name}"] for name, hit in edge['abuts'].items()
               if hit and f"{edge['kind']}_{name}" in setbacks]
    return max(values)


def buildable_envelope(geom, rows, setbacks):
    """Lot minus a setback band along every edge. `setbacks` maps edge kind to a distance in CRS units."""
    bands = [r['seg'].buffer(_setback(setbacks, r), cap_style='square') for r in rows]
    return geom.difference(shapely.union_all(bands))


def candidate_angles(rows, envelope):
    """Building orientations to try: every lot-edge direction, the envelope's best-fit rectangle and a coarse sweep."""
    angles = {math.degrees(math.atan2(r['dy'], r['dx'])) % 90 for r in rows}
    if not envelope.is_empty:
        (x0, y0), (x1, y1) = list(envelope.minimum_rotated_rectangle.exterior.coords)[:2]
        angles.add(math.degrees(math.atan2(y1 - y0, x1 - x0)) % 90)
    return sorted(angles | set(range(0, 90, 15)))


def fitting_sizes(envelope, sizes, angles, res):
    """The (w, h) rectangles in `sizes` that fit entirely inside `envelope` at any of the given orientations.

    Sizes and `res` (the raster cell size used for the test) are in the envelope's units.
    """
    fitted = set()
    if envelope.is_empty:
        return fitted
    center = envelope.centroid
    for angle in angles:
        remaining = [s for s in sizes if s not in fitted]
        if not remaining:
            break
        rot = affinity.rotate(envelope, -angle, origin=center)
        minx, miny, maxx, maxy = rot.bounds
        gx, gy = np.meshgrid(np.arange(minx + res / 2, maxx, res), np.arange(miny + res / 2, maxy, res))
        inside = shapely.contains_xy(rot, gx, gy).astype(np.int32)
        csum = np.pad(inside.cumsum(0).cumsum(1), ((1, 0), (1, 0)))      # summed-area table
        for w, h in remaining:
            for a, b in ((w, h), (h, w)):
                nx, ny = math.ceil(a / res), math.ceil(b / res)
                if nx > inside.shape[1] or ny > inside.shape[0]:
                    continue
                window_sum = csum[ny:, nx:] - csum[:-ny, nx:] - csum[ny:, :-nx] + csum[:-ny, :-nx]
                if (window_sum == nx * ny).any():
                    fitted.add((w, h))
                    break
    return fitted
