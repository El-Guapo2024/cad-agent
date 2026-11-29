"""[[expansion]]: a part that gets hot grows; whether it then runs into its neighbours.

    [[expansion]]
    body = "oven_belt"          # the part that heats
    against = ["oven_chamber"]  # the bodies its growth must not reach
    axis = "x"                  # the direction it grows along: x, y or z
    grows = "+"                 # "+", "-" (held at the other end) or "both" (held in the middle: half each way)
    length_mm = 728             # optional: the hot length that grows; default the body's extent along the axis
    temp_c = 250                # its working temperature
    ambient_c = 25              # optional, default 25 (the temperature it is built at)
    alpha_per_c = 17.3e-6       # its expansion coefficient, 1/C
    alpha_source = "..."        # where alpha comes from; required
    margin_mm = 0.5             # optional: room left after it has grown; default 0

How. The growth is length x alpha x (temp - ambient). The body is moved by the growth along the axis (by half of
it each way for "both") and must still not overlap any body in `against` (more than margin_mm clear: the moved
body is tested against each neighbour grown by nothing, with the margin added to the move). Moving the whole body
by its full growth is how its far end moves; the rest moves less, so the test is on the safe side.

What this is not. Only the listed bodies are tested; the growth is uniform at one temperature; bending from a
temperature difference (one face hotter) is not modelled; neither is the neighbour's own growth (give it its own
entry). Every row says "uniform growth".
"""
from __future__ import annotations

import math

from ..registry import spec_kind
from .kit import Unusable as _Unusable, get_body as _body, row as _row

KEYS = ("body", "against", "axis", "grows", "length_mm", "temp_c", "ambient_c", "alpha_per_c", "alpha_source",
        "margin_mm")
MODEL = "uniform growth"
AXES = {"x": 0, "y": 1, "z": 2}


@spec_kind("expansion", order=84)
def expansion(entry: dict, ctx):
    """Whether a hot body, grown by its thermal expansion, stays clear of its neighbours."""
    from build123d import Pos
    from ..geom import intersection_volume, min_distance
    unknown = sorted(set(entry) - set(KEYS))
    if unknown:
        raise _Unusable(f"[[expansion]] does not take {', '.join(unknown)} (keys: {', '.join(KEYS)})")
    name = entry.get("body")
    if not isinstance(name, str):
        raise _Unusable("[[expansion]] needs `body`")
    others = entry.get("against")
    if isinstance(others, str):
        others = [others]
    if not others or not all(isinstance(o, str) for o in others):
        raise _Unusable("[[expansion]] needs `against`, a list of body names")
    axis = entry.get("axis")
    if axis not in AXES:
        raise _Unusable("axis must be x, y or z")
    grows = entry.get("grows", "+")
    if grows not in ("+", "-", "both"):
        raise _Unusable('grows must be "+", "-" or "both"')
    if not isinstance(entry.get("alpha_source"), str) or not entry["alpha_source"].strip():
        raise _Unusable("[[expansion]] needs `alpha_source`: where the coefficient comes from")
    temp = _num(entry, "temp_c")
    amb = _num(entry, "ambient_c", default=25.0)
    alpha = _num(entry, "alpha_per_c", least=0.0)
    margin = _num(entry, "margin_mm", least=0.0, default=0.0)
    solid = _body(ctx.parts, name)
    i = AXES[axis]
    bb = solid.bounding_box()
    extent = (bb.size.X, bb.size.Y, bb.size.Z)[i]
    length = _num(entry, "length_mm", least=0.0, default=extent)
    growth = length * alpha * (temp - amb)
    moves = {"+": (growth + margin,), "-": (-(growth + margin),), "both": ((growth / 2 + margin), -(growth / 2 + margin))}[grows]
    limit = f"{growth:.2f} mm of growth ({length:g} mm x {alpha:g}/C x {temp - amb:g} C; {entry['alpha_source']})" \
            + (f" + {margin:g} margin" if margin else "") + f", {MODEL}"
    for other in others:
        o = _body(ctx.parts, other)
        worst = 0.0
        for m in moves:
            v = [0.0, 0.0, 0.0]
            v[i] = m
            worst = max(worst, intersection_volume(Pos(*v) * solid, o))
        gap = min_distance(solid, o)
        sign = {"+": f"+{axis}", "-": f"-{axis}", "both": f"+-{axis}"}[grows]
        if worst > 1e-6:
            yield _row(f"{name}|{other}", "expansion", "FAIL",
                       f"grown {sign} it overlaps {other} by {worst:.1f} mm3 (now {gap:.2f} mm apart at the nearest)", limit)
        else:
            yield _row(f"{name}|{other}", "expansion", "PASS",
                       f"grown {sign} it stays clear of {other} (now {gap:.2f} mm apart at the nearest)", limit)


def _num(entry: dict, key: str, least: float | None = None, default=...):
    if key not in entry:
        if default is not ...:
            return default
        raise _Unusable(f"[[expansion]] is missing `{key}`")
    v = entry[key]
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise _Unusable(f"{key} must be a number, got {v!r}")
    if least is not None and v < least:
        raise _Unusable(f"{key} must be at least {least:g}, got {v:g}")
    return float(v)
