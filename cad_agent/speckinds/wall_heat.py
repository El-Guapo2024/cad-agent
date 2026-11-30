"""[[wall_heat]]: steady heat through an insulated wall: its outside temperature, the heat it loses, and whether the
heaters can hold it. A one-dimensional model on the real geometry, not a finite-element one.

    [[wall_heat]]
    bodies = ["oven_chamber"]   # the insulated body (or bodies, fused: a box and its lid)
    inside_c = 250              # the temperature held inside
    ambient_c = 25              # optional, default 25
    k_w_mk = 0.08               # the wall's thermal conductivity, W/m K
    k_source = "..."            # where k comes from (a datasheet); required
    h_w_m2k = 10                # optional: outside film coefficient, convection + radiation; default 10
    openings_mm2 = 21840        # optional: open area that radiates as a black body at inside_c (slots, vents)
    max_surface_c = 70          # optional: the hottest outside point allowed
    power_w = 3900              # optional: the heater power available
    max_duty = 0.5              # optional: the share of power_w the losses may take (needs power_w)
    contact_mm = 0.5            # optional: bodies this close to an outside face must be rated for its temperature
    fea = true                  # optional: the same wall by finite elements as well (cad_agent/ccx_heat.py)
    fea_mesh_mm = 20            # optional: the largest element, default 20
    max_lip_c = 160             # optional, with fea: the hottest the outside may be within 50 mm of an opening (a
                                # tunnel mouth); default max_surface_c

How. Every face of the bodies is sampled on a grid. A sample is on the outside when a ray along its outward normal
leaves without meeting the bodies again (a cavity's, a slot's or a hole's faces look at the bodies across a gap and
are not); a face is on the outside when most of its samples are (an inside face seen through an opening has
only the part the opening frames, and that heat is the openings' radiation). At each outside sample the wall's thickness is the length of the ray inward, through the solid, to where
it comes out, and a face takes the median of its samples (rays near an edge run down the next wall), applied over
its outside area. That errs on the safe side: a closed 340 mm cube with 40 mm walls loses 260 W by this model,
about 200 W by the shape-factor method and 190 W by the FEA (the outside area times the full wall counts the
corners' and edges' solid twice), so losses read high and duty conservative; the hottest point, mid-face, is the
same 62.5 C all three ways. The heat through that patch is (inside - ambient) / (t / k + 1 / h) per square metre, its surface
temperature ambient + q / h. The losses are the sum over the patches plus the openings' black-body radiation
(sigma (T_in^4 - T_amb^4) A). Rows: the hottest outside point, the total loss (and the duty it asks of power_w),
and every body touching an outside face against its rated temperature (bodies.py's max_temp_c).

With `fea = true` a further row gives the same wall by finite elements (Gmsh tetrahedra, CalculiX steady heat): the
outside faces cooled by h, every other face held at inside_c but an opening's sides (they meet the outside along an edge), which the gas
leaving heats by a 10 W/m2 K film at inside_c; the openings' radiation is added as above. It is
judged on the same limits and says how far the 1-D model is from it. Its hottest point is read away from the
held faces' edges. Without gmsh or ccx it is UNCHECKED.

What this is not. Heat goes straight through the wall; a joint, a gap or a metal fastener through the board (a thermal bridge) is not seen; hot air leaving through an
opening is not counted (only its radiation); the inside is one temperature. Every row says "1-D wall model". Check
it against a measurement (the heat-test rig) or the FEA before trusting it within about 40%.
"""
from __future__ import annotations

import math

from ..registry import spec_kind
from .kit import Unusable as _Unusable, get_body as _body, row as _row

KEYS = ("bodies", "inside_c", "ambient_c", "k_w_mk", "k_source", "h_w_m2k", "openings_mm2", "max_surface_c",
        "power_w", "max_duty", "contact_mm", "grid", "fea", "fea_mesh_mm", "max_lip_c", "lip_clear_mm", "through")
FEA = "3-D FEA (Gmsh + CalculiX)"
MODEL = "1-D wall model"
SIGMA = 5.670374e-8


@spec_kind("wall_heat", order=82)
def wall_heat(entry: dict, ctx):
    """An insulated body's outside temperature, heat loss and duty, by a 1-D wall model on its geometry."""
    unknown = sorted(set(entry) - set(KEYS))
    if unknown:
        raise _Unusable(f"[[wall_heat]] does not take {', '.join(unknown)} (keys: {', '.join(KEYS)})")
    names = entry.get("bodies")
    if isinstance(names, str):
        names = [names]
    if not names or not all(isinstance(n, str) for n in names):
        raise _Unusable("[[wall_heat]] needs `bodies`, a list of body names")
    if not isinstance(entry.get("k_source"), str) or not entry["k_source"].strip():
        raise _Unusable("[[wall_heat]] needs `k_source`: where the conductivity comes from")
    t_in = _num(entry, "inside_c")
    t_amb = _num(entry, "ambient_c", default=25.0)
    if t_in <= t_amb:
        raise _Unusable(f"inside_c ({t_in:g}) must be above ambient_c ({t_amb:g})")
    k = _num(entry, "k_w_mk", least=1e-6)
    h = _num(entry, "h_w_m2k", least=1e-6, default=10.0)
    openings = _num(entry, "openings_mm2", least=0.0, default=0.0)
    contact = _num(entry, "contact_mm", least=0.0, default=0.5)
    grid = int(_num(entry, "grid", least=2, default=7))
    power = _num(entry, "power_w", least=1e-6, default=None)
    duty_max = _num(entry, "max_duty", least=1e-6, default=None)
    if duty_max is not None and power is None:
        raise _Unusable("max_duty needs power_w")
    surface_max = _num(entry, "max_surface_c", default=None)

    solids = [_body(ctx.parts, n) for n in names]
    from build123d import Compound
    shape = Compound(solids) if len(solids) > 1 else solids[0]
    where = " + ".join(names)
    patches = _patches(shape, grid)
    if not patches:
        yield _row(where, "wall_heat", "UNCHECKED", "no outside face found", MODEL)
        return
    dT = t_in - t_amb
    loss = 0.0
    hottest, thinnest = t_amb, math.inf
    area_out = 0.0
    for area_mm2, thick_mm in patches:
        q = dT / (thick_mm / 1000.0 / k + 1.0 / h)              # W/m^2
        loss += q * area_mm2 * 1e-6
        area_out += area_mm2
        thinnest = min(thinnest, thick_mm)
        hottest = max(hottest, t_amb + q / h)
    rad = SIGMA * ((t_in + 273.15) ** 4 - (t_amb + 273.15) ** 4) * openings * 1e-6
    total = loss + rad
    basis = (f"{area_out / 1e6:.3f} m2 outside, walls {thinnest:.0f} mm at the thinnest, k {k:g} W/m K "
             f"({entry['k_source']}), h {h:g} W/m2 K, {t_in:g} C in, {t_amb:g} C out; {MODEL}")

    if surface_max is not None:
        yield _row(where, "wall_heat", "PASS" if hottest <= surface_max + 1e-9 else "FAIL",
                   f"hottest outside {hottest:.1f} C ({basis})", f"<= {surface_max:g} C, {MODEL}")
    else:
        yield _row(where, "wall_heat", "PASS", f"hottest outside {hottest:.1f} C ({basis})", f"no limit, {MODEL}")
    words = f"loses {total:.0f} W ({loss:.0f} through the walls, {rad:.0f} radiated from {openings:g} mm2 open)"
    if power is not None:
        duty = total / power
        state = "PASS" if duty_max is None or duty <= duty_max + 1e-9 else "FAIL"
        yield _row(where, "wall_heat", state, f"{words}: {duty * 100:.0f}% of {power:g} W",
                   (f"<= {duty_max * 100:g}% of {power:g} W" if duty_max is not None else "no limit") + f", {MODEL}")
    else:
        yield _row(where, "wall_heat", "PASS", words, f"no limit, {MODEL}")

    through = entry.get("through", [])
    if isinstance(through, str):
        through = [through]
    if not isinstance(through, list) or not all(isinstance(n, str) for n in through):
        raise _Unusable("`through` is a list of the bodies that pass through the openings by design (a belt, a board)")
    if entry.get("fea"):
        yield from _fea(entry, shape, where, t_in, t_amb, k, h, rad, power, duty_max, surface_max, hottest, total,
                        ctx, set(names) | set(through))

    from ..geom import min_distance
    for name in sorted(ctx.parts):
        if name in names:
            continue
        if min_distance(shape, ctx.parts[name]) > contact:
            continue
        info = ctx.bodies.get(name)
        rating = info.max_temp_c if info is not None else None
        limit = f"rated >= {hottest:.0f} C (the hottest outside point), {MODEL}"
        if rating is None:
            yield _row(name, "wall_heat", "UNCHECKED", f"touches {where}; no rated temperature", limit)
        else:
            yield _row(name, "wall_heat", "PASS" if rating >= hottest else "FAIL",
                       f"touches {where}; rated {rating:g} C", limit)


def _fea(entry, shape, where, t_in, t_amb, k, h, rad, power, duty_max, surface_max, hottest_1d, total_1d,
         ctx=None, skip=frozenset()):
    """The same wall by finite elements: its hottest outside point and loss beside the 1-D model's, the openings'
    lips, and every other body within `lip_clear_mm` of a lip against the lips' temperature (bodies in `through`,
    such as the belt and the board, pass through the openings by design and are left out)."""
    from .. import ccx_heat
    mesh = _num(entry, "fea_mesh_mm", least=0.5, default=20.0)
    if len(getattr(shape, "solids", lambda: [shape])()) > 1:
        shape = shape.solids()[0].fuse(*shape.solids()[1:]).clean()
    faces = classify(shape, int(_num(entry, "grid", least=2, default=7)))
    outside = [f for f, out, _, _ in faces if out]
    lips = _lips([f for f, out, _, _ in faces if not out], outside)
    try:
        r = ccx_heat.solve(shape, outside, t_in, t_amb, k, h, mesh_mm=mesh, lip_faces=lips)
    except ccx_heat.FeaUnavailable as e:
        yield _row(where, "wall_heat", "UNCHECKED", f"FEA cross-check not run: {e}", FEA)
        return
    total = r.loss_w + rad
    at = ", ".join(f"{v:.0f}" for v in r.hottest_at)
    words = (f"FEA: hottest outside wall {r.hottest_c:.1f} C at ({at}), loses {total:.0f} W ({r.loss_w:.0f} through "
             f"the walls + {rad:.0f} radiated); the 1-D model said {hottest_1d:.1f} C and {total_1d:.0f} W "
             f"({total_1d / total:.2f}x); {r.elements} tetrahedra at {r.mesh_mm:g} mm")
    ok = (surface_max is None or r.hottest_c <= surface_max + 1e-9) and \
         (duty_max is None or total / power <= duty_max + 1e-9)
    limit = (f"<= {surface_max:g} C" if surface_max is not None else "no surface limit") + \
            (f", <= {duty_max * 100:g}% of {power:g} W" if duty_max is not None else "") + f", {FEA}"
    yield _row(where, "wall_heat", "PASS" if ok else "FAIL", words, limit)
    if r.lip_c is not None:
        lip_max = _num(entry, "max_lip_c", default=surface_max)
        lat = ", ".join(f"{v:.0f}" for v in r.lip_at)
        words = f"FEA: the openings' lips reach {r.lip_c:.1f} C at ({lat}) (within 50 mm of an opening's side)"
        if lip_max is None:
            yield _row(where, "wall_heat", "PASS", words, f"no limit, {FEA}")
        else:
            yield _row(where, "wall_heat", "PASS" if r.lip_c <= lip_max + 1e-9 else "FAIL", words,
                       f"<= {lip_max:g} C" + ("" if "max_lip_c" in entry else " (max_surface_c: no max_lip_c given)")
                       + f", {FEA}")
        if ctx is not None and lips:
            yield from _near_lips(ctx, lips, r.lip_c, _num(entry, "lip_clear_mm", least=0.0, default=50.0), skip)


def _near_lips(ctx, lips, lip_c, clear, skip):
    """Each body within `clear` of an opening's lips, against the lips' FEA temperature: a cable, a plastic guide or a
    sensor near a tunnel mouth sits in its heat even though it touches nothing."""
    from build123d import Compound
    from ..geom import min_distance
    lip_shape = Compound(lips)
    limit = f"rated >= {lip_c:.0f} C (the openings' lips) within {clear:g} mm of them, {FEA}"
    near = 0
    for name in sorted(ctx.parts):
        if name in skip:
            continue
        d = min_distance(lip_shape, ctx.parts[name])
        if d > clear:
            continue
        near += 1
        info = ctx.bodies.get(name)
        rating = info.max_temp_c if info is not None else None
        words = f"{d:.1f} mm from an opening's lip ({lip_c:.0f} C by the FEA)"
        if rating is None:
            yield _row(name, "wall_heat", "UNCHECKED", f"{words}; no rated temperature", limit)
        else:
            yield _row(name, "wall_heat", "PASS" if rating >= lip_c else "FAIL", f"{words}; rated {rating:g} C", limit)
    if not near:
        yield _row("openings", "wall_heat", "PASS", f"no body within {clear:g} mm of the lips (besides "
                   + ", ".join(sorted(skip)) + ")", limit)


def _lips(inside, outside):
    """The inside faces that meet an outside face along an edge: an opening's sides."""
    def keys(f):
        return {(round(e.center().X, 2), round(e.center().Y, 2), round(e.center().Z, 2), round(e.length, 2))
                for e in f.edges()}
    out_edges = set().union(*(keys(f) for f in outside)) if outside else set()
    return [f for f in inside if keys(f) & out_edges]


def _patches(shape, grid: int):
    """(area mm2, wall thickness mm) for every outside face of the shape."""
    return [(area, depth) for _, outside, area, depth in classify(shape, grid) if outside]


def classify(shape, grid: int = 7):
    """(face, outside, outside area mm2, typical wall thickness mm) for every face of the shape: the 1-D model's
    patches, and which faces an FEA (ccx_heat) holds at the inside temperature and which it cools."""
    from build123d import Edge
    bb = shape.bounding_box()
    far = bb.diagonal * 2 + 10.0
    out = []
    for face in shape.faces():
        pts = []
        for i in range(grid):
            for j in range(grid):
                u, v = (i + 0.5) / grid, (j + 0.5) / grid
                p = face.position_at(u, v)
                if face.distance_to(p) < 1e-4:
                    pts.append(p)
        if not pts:
            out.append((face, False, 0.0, 0.0))
            continue
        depths, escaped = [], 0
        for p in pts:
            n = face.normal_at(p)
            if _hits(shape, p + n * 0.01, p + n * far, Edge):
                continue                                    # looks at the shape across a gap: an inside face
            escaped += 1
            t = _depth(shape, p, n, far, Edge)
            if t is not None and t > 1e-3:
                depths.append(t)
        # an outside face looks out from most of it; an inside face seen through an opening (a baffle, the far end
        # wall through a slot) only from the part of it the opening frames: that is the openings' radiation
        if depths and escaped * 2 > len(pts):
            # the face's typical thickness over all of it: rays near an edge run down the next wall and see far
            # more than the wall; the median ignores them. On the outside area this over-states the loss a little
            depths.sort()
            out.append((face, True, face.area * len(depths) / len(pts), depths[len(depths) // 2]))
        else:
            out.append((face, False, 0.0, 0.0))
    return out


def _hits(shape, a, b, Edge) -> bool:
    seg = Edge.make_line(a, b)
    return shape.distance_to(seg) < 1e-6


def _depth(shape, p, n, far, Edge):
    """The length of solid along the inward normal from p: to the first point where the ray comes out."""
    seg = Edge.make_line(p - n * 0.001, p - n * far)
    inside = shape & seg
    best = None
    for e in inside.edges():
        s, f = e.position_at(0), e.position_at(1)
        d0, d1 = (s - p).length, (f - p).length
        if min(d0, d1) < 0.01:
            L = e.length
            best = L if best is None else min(best, L)
    return best


def _num(entry: dict, key: str, least: float | None = None, default=...):
    if key not in entry:
        if default is not ...:
            return default
        raise _Unusable(f"[[wall_heat]] is missing `{key}`")
    v = entry[key]
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise _Unusable(f"{key} must be a number, got {v!r}")
    if least is not None and v < least:
        raise _Unusable(f"{key} must be at least {least:g}, got {v:g}")
    return float(v)
