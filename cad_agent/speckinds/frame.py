"""[[frame]]: an extrusion frame as a space frame of beams, loaded by what rests on it: how far it sags and how hard
its members are worked. 3-D beam elements on the real sections, not a solid mesh.

    [[frame]]
    body = "oven_frame"             # the frame: each of its solids a member, every one an extrusion (2020, 2040, 4040)
    loads = ["oven_chamber", "oven_belt", "oven_heaters"]   # bodies resting on it, each one's mass (bodies.py) on the
                                    # members it touches; one touching none (the heaters) rests on a listed one that does
    supports = "bottom"             # optional: "bottom" (the members lowest in z rest on the bench; the default) or a
                                    # list of bodies it stands on
    self_weight = true              # optional, default true
    material = "aluminium"          # optional: when the body declares none (an assembled frame)
    max_um = 300                    # the most any point may move
    max_stress_mpa = 55             # optional: the most a member's outer fibre may see ...
    stress_source = "..."           # ... and where that comes from (required with it)
    contact_mm = 0.5                # optional: how close counts as touching, for joints, loads and supports
    mass_g = { box_body = 3500 }    # optional: the mass of a load bodies.py cannot give (stock geometry) ...
    mass_source = "..."             # ... and how it was worked out (required with it)

How. Each member must be its own solid: build the frame as `Compound(children=[...])`, since adding touching
solids fuses them into one. A member is a solid that parts.blank_of recognises as an extrusion's blank (a box of a 2020, 2040 or 4040's
size, however drilled), along one global axis. Its section is the real profile's, not the box's: the area and
second moments that the library measured on Framing Tech's models (SECTIONS below, each with the catalog entry it
comes from; tests hold the numbers to catalog.toml). Members join where they touch, rigidly, at the nearest points
of their axes, tied by a rigid offset where the axes do not meet (a rail on a post's top). Supports: every node of
a member resting on the bench (or touching a listed support body) is held fixed, as a member bolted down is. A load body's weight is
split over the members it touches by the length it touches them along, as three point loads over that length on
each; the frame's own weight is spread along every member. Solved by cad_agent/frame.py.

What this is not. Joints are rigid: corner brackets and T-nuts slip and give, so a real frame sags more, how much
depends on the brackets (a factor of 1.5 to 2 at a bolted joint is not unusual); give max_um room for it or
measure. Torsion: the T-slot sections' torsion constants are not published by the maker; J is taken as a quarter
of the polar moment (Iy + Iz) / 4, which a T-slot's open slots make an over-estimate, so twist reads low. A
member that is not an extrusion, or not along an axis, makes the check UNCHECKED, naming it. Every row says
"3-D frame model".
"""
from __future__ import annotations

import math

import numpy as np

from ..registry import spec_kind
from .kit import Unusable as _Unusable, get_body as _body, row as _row

KEYS = ("body", "loads", "supports", "self_weight", "material", "max_um", "max_stress_mpa", "stress_source",
        "contact_mm", "mass_g", "mass_source")
MODEL = "3-D frame model (rigid joints)"
G_MS2 = 9.80665
# area mm2, (I small, I large) mm4: the library's measurement of Framing Tech's models (cad_agent/library/catalog.toml)
SECTIONS = {
    "2020": (167.794, (6938.5, 6938.5), "catalog.toml extrusion-2020: 167.794 mm2, Ix = Iy = 6938.5 mm4"),
    "2040": (288.925, (12133.8, 46514.3), "catalog.toml extrusion-2040: 288.925 mm2, Ix 12133.8 and Iy 46514.3 mm4"),
    "4040": (648.495, (91742.9, 91742.9), "catalog.toml extrusion-4040: 648.495 mm2, Ix = Iy = 91742.9 mm4"),
}


@spec_kind("frame", order=83)
def frame(entry: dict, ctx):
    """An extrusion frame's sag and member stress under the bodies resting on it, by 3-D beam elements."""
    from .. import frame as fr, materials
    from ..geom import min_distance
    from ..parts import blank_of
    unknown = sorted(set(entry) - set(KEYS))
    if unknown:
        raise _Unusable(f"[[frame]] does not take {', '.join(unknown)} (keys: {', '.join(KEYS)})")
    name = entry.get("body")
    if not isinstance(name, str):
        raise _Unusable("[[frame]] needs `body`")
    loads = entry.get("loads", [])
    if isinstance(loads, str):
        loads = [loads]
    if not all(isinstance(x, str) for x in loads):
        raise _Unusable("loads must be a list of body names")
    supports = entry.get("supports", "bottom")
    if supports != "bottom" and not (isinstance(supports, list) and all(isinstance(x, str) for x in supports)):
        raise _Unusable('supports must be "bottom" or a list of body names')
    max_um = _num(entry, "max_um", least=0.0)
    max_stress = _num(entry, "max_stress_mpa", least=0.0, default=None)
    if max_stress is not None and not str(entry.get("stress_source", "")).strip():
        raise _Unusable("max_stress_mpa needs `stress_source`")
    tol = _num(entry, "contact_mm", least=0.0, default=0.5)
    self_weight = entry.get("self_weight", True)
    given = entry.get("mass_g", {})
    if not isinstance(given, dict) or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0
                                              for v in given.values()):
        raise _Unusable("mass_g must be a table of body = grams")
    if given and not str(entry.get("mass_source", "")).strip():
        raise _Unusable("mass_g needs `mass_source`")

    body = _body(ctx.parts, name)
    info = ctx.bodies.get(name)
    mat = (info.material if info is not None and info.material else None) or entry.get("material")
    E = materials.prop(mat, "youngs_modulus_mpa") if mat else None
    rho = materials.prop(mat, "density_g_cm3") if mat else None
    nu = materials.prop(mat, "poisson_ratio") if mat else None
    if E is None:
        yield _row(name, "frame", "UNCHECKED", f"no Young's modulus for its material ({mat!r})", MODEL)
        return
    G = E.value / (2 * (1 + (nu.value if nu else 0.3)))

    # members
    members, odd = [], []
    for s in body.solids():
        bb = s.bounding_box()
        size = (bb.size.X, bb.size.Y, bb.size.Z)
        ax = max(range(3), key=size.__getitem__)
        across = tuple(size[j] for j in range(3) if j != ax)
        blank = blank_of(across, size[ax], s.volume)
        where = f"{size[0]:.0f} x {size[1]:.0f} x {size[2]:.0f} at ({bb.center().X:.0f}, {bb.center().Y:.0f}, {bb.center().Z:.0f})"
        if blank is None or blank.kind not in SECTIONS:
            odd.append(where)
            continue
        A, (i_small, i_large), src = SECTIONS[blank.kind]
        y, z = fr.NEXT[ax]
        deep = max(size[y], size[z])
        I = tuple(i_large if (size[d] >= deep - 1e-6 and size[y] != size[z]) else i_small for d in (y, z))
        lo = [bb.min.X, bb.min.Y, bb.min.Z]
        hi = [bb.max.X, bb.max.Y, bb.max.Z]
        c = [(a + b) / 2 for a, b in zip(lo, hi)]
        p0, p1 = list(c), list(c)
        p0[ax], p1[ax] = lo[ax], hi[ax]
        members.append({"solid": s, "axis": ax, "p0": np.array(p0), "p1": np.array(p1), "kind": blank.kind, "A": A,
                        "I": I, "half": (size[y] / 2, size[z] / 2), "where": f"{blank.kind} {where}", "src": src,
                        "stations": {0.0, float(hi[ax] - lo[ax])}, "zmin": lo[2]})
    if odd:
        yield _row(name, "frame", "UNCHECKED", f"not an extrusion along an axis: {'; '.join(odd[:4])}"
                   + (f" and {len(odd) - 4} more" if len(odd) > 4 else "")
                   + " (members fused together? build the frame as a Compound of its members, not a sum)", MODEL)
        return
    if not members:
        raise _Unusable(f"{name} has no members")

    def station(m, p):
        t = float(np.clip(np.dot(np.asarray(p) - m["p0"], m["p1"] - m["p0"]) / np.linalg.norm(m["p1"] - m["p0"]),
                          0.0, np.linalg.norm(m["p1"] - m["p0"])))
        m["stations"].add(round(t, 6))
        return t

    def point(m, t):
        d = (m["p1"] - m["p0"]) / np.linalg.norm(m["p1"] - m["p0"])
        return m["p0"] + d * t

    # joints
    joints = []
    for i in range(len(members)):
        for j in range(i + 1, len(members)):
            a, b = members[i], members[j]
            if min_distance(a["solid"], b["solid"]) > tol:
                continue
            pa, pb = _closest(a["p0"], a["p1"], b["p0"], b["p1"])
            joints.append((i, station(a, pa), j, station(b, pb)))
    # supports
    held = []
    if supports == "bottom":
        zmin = min(m["zmin"] for m in members)
        held = [k for k, m in enumerate(members) if m["zmin"] <= zmin + tol]
        held_words = f"the members resting at z {zmin:.0f} ({len(held)})"
    else:
        for k, m in enumerate(members):
            if any(min_distance(m["solid"], _body(ctx.parts, s)) <= tol for s in supports):
                held.append(k)
        held_words = f"the members touching {', '.join(supports)} ({len(held)})"
    if not held:
        yield _row(name, "frame", "UNCHECKED", "nothing holds it: no member rests on a support", MODEL)
        return
    # loads: a listed body touching no member hands its weight to a listed body it rests on that does
    applied, words = [], []
    masses, touching = {}, {}
    for lname in loads:
        lsolid = _body(ctx.parts, lname)
        linfo = ctx.bodies.get(lname)
        if lname in given:
            masses[lname] = float(given[lname])
        elif linfo is not None and linfo.mass_g:
            masses[lname] = linfo.mass_g
        else:
            yield _row(name, "frame", "UNCHECKED", f"the load {lname} has no mass (bodies.py has none; give it in "
                       "mass_g with a mass_source)", MODEL)
            return
        touching[lname] = [k for k, m in enumerate(members) if min_distance(m["solid"], lsolid) <= tol]
    # a chain: the heater on the lid, the lid on the box, the box on the frame
    root = {l: l for l in loads if touching[l]}
    left = [l for l in loads if not touching[l]]
    while left:
        moved = False
        for lname in list(left):
            host = next((o for o in root if min_distance(_body(ctx.parts, o), _body(ctx.parts, lname)) <= tol), None)
            if host is not None:
                root[lname] = root[host]
                left.remove(lname)
                moved = True
        if not moved:
            yield _row(name, "frame", "UNCHECKED", f"the load {left[0]} rests neither on {name} nor on a listed load "
                       "that does", MODEL)
            return
    carried = {l: [c for c in loads if c != l and root[c] == l] for l in loads}
    for lname in loads:
        if not touching[lname]:
            continue
        lsolid = _body(ctx.parts, lname)
        lb = lsolid.bounding_box()
        lo, hi = (lb.min.X, lb.min.Y, lb.min.Z), (lb.max.X, lb.max.Y, lb.max.Z)
        spans = []
        for k in touching[lname]:
            m = members[k]
            ax = m["axis"]
            a0, a1 = max(lo[ax] - tol, m["p0"][ax]), min(hi[ax] + tol, m["p1"][ax])
            if a1 < a0:
                continue
            spans.append((k, a0 - m["p0"][ax], a1 - m["p0"][ax]))
        total_len = sum(max(b - a, 1.0) for _, a, b in spans)
        grams = masses[lname] + sum(masses[c] for c in carried[lname])
        weight = grams / 1000.0 * G_MS2
        for k, a, b in spans:
            share = weight * max(b - a, 1.0) / total_len
            for t in (a, (a + b) / 2, b):
                applied.append((k, station(members[k], point(members[k], t)), share / 3))
        also = f" (with {', '.join(carried[lname])})" if carried[lname] else ""
        words.append(f"{lname}{also} {grams / 1000:.1f} kg on {len(spans)} members")

    # the model
    model = fr.Model()
    node_of = {}
    for k, m in enumerate(members):
        ts = sorted(m["stations"])
        ids = [model.node(point(m, t), tol=0.01) for t in ts]     # points a micrometre apart (drawn 1 um low) are one
        for t, n in zip(ts, ids):
            node_of[(k, round(t, 6))] = n
        for a, b in zip(ids, ids[1:]):
            if a != b:
                model.elements.append(fr.Element(a, b, m["axis"], E.value, G, m["A"], m["I"],
                                                 0.25 * sum(m["I"]), m["half"], tag=str(k)))
        if k in held:
            for n in ids:
                model.fixed[n] = (0, 1, 2, 3, 4, 5)
    big_a = 1e3 * max(m["A"] for m in members)          # rigid offsets: stiff, not so stiff the matrix is ill-conditioned
    big_i = 1e3 * max(max(m["I"]) for m in members)
    for i, ti, j, tj in joints:
        a, b = node_of[(i, round(ti, 6))], node_of[(j, round(tj, 6))]
        pa, pb = np.array(model.nodes[a]), np.array(model.nodes[b])
        cur = a
        if a == b:
            continue
        for ax in range(3):                          # an offset along each axis in turn: rigid, axis-aligned links
            if abs(pb[ax] - pa[ax]) < 1e-6:
                continue
            q = np.array(model.nodes[cur])
            q[ax] = pb[ax]
            nxt = model.node(q)
            model.elements.append(fr.Element(cur, nxt, ax, E.value * 10, G * 10, big_a, (big_i, big_i), big_i, (1, 1), "link"))
            cur = nxt
    self_kg = 0.0
    if self_weight:
        if rho is None:
            yield _row(name, "frame", "UNCHECKED", f"self weight needs a density for {mat!r}", MODEL)
            return
        for e in model.elements:
            if e.tag == "link":
                continue
            L = float(np.linalg.norm(np.subtract(model.nodes[e.b], model.nodes[e.a])))
            w = e.A * L * 1e-3 * rho.value / 1000.0           # mm3 -> cm3 x g/cm3 -> kg
            self_kg += w
            for n in (e.a, e.b):
                model.add_load(n, (0.0, 0.0, -w * G_MS2 / 2))
        words.append(f"its own {self_kg:.1f} kg")
    for k, t, f in applied:
        model.add_load(node_of[(k, round(t, 6))], (0.0, 0.0, -f))

    try:
        res = fr.solve(model)
    except np.linalg.LinAlgError as e:
        yield _row(name, "frame", "FAIL", f"{e} ({len(members)} members, {len(joints)} joints)", MODEL)
        return
    disp = np.linalg.norm(res.u[:, :3], axis=1)
    worst = int(np.argmax(disp))
    um = float(disp[worst]) * 1000.0
    wn = model.nodes[worst]
    basis = (f"{len(members)} members ({', '.join(sorted({m['kind'] for m in members}))}), {len(joints)} joints, held "
             f"at {held_words}; loads: {'; '.join(words) or 'none'}"
             + (f" (masses of {', '.join(sorted(given))}: {entry['mass_source']})" if given else "") + f"; E {E.value:g} MPa ({mat}); sections "
             f"{'; '.join(sorted({m['src'] for m in members}))}; {MODEL}")
    yield _row(name, "frame", "PASS" if um <= max_um + 1e-9 else "FAIL",
               f"moves {um:.0f} um at the most, at ({wn[0]:.0f}, {wn[1]:.0f}, {wn[2]:.0f}) ({basis})",
               f"<= {max_um:g} um, {MODEL}")
    beams = [(s, e) for s, e in zip(res.stress, model.elements) if e.tag != "link"]
    s, e = max(beams, key=lambda x: x[0])
    where = members[int(e.tag)]["where"]
    if max_stress is None:
        yield _row(name, "frame", "PASS", f"its members see {s:.1f} MPa at the most ({where})", f"no limit, {MODEL}")
    else:
        yield _row(name, "frame", "PASS" if s <= max_stress + 1e-9 else "FAIL",
                   f"its members see {s:.1f} MPa at the most ({where})",
                   f"<= {max_stress:g} MPa ({entry['stress_source']}), {MODEL}")


def _closest(p0, p1, q0, q1):
    """The nearest points of two segments (Ericson, Real-Time Collision Detection, 5.1.9)."""
    d1, d2, r = p1 - p0, q1 - q0, p0 - q0
    a, e, f = float(d1 @ d1), float(d2 @ d2), float(d2 @ r)
    c, b = float(d1 @ r), float(d1 @ d2)
    den = a * e - b * b
    s = float(np.clip((b * f - c * e) / den, 0, 1)) if den > 1e-12 else 0.0
    t = (b * s + f) / e
    if t < 0:
        t, s = 0.0, float(np.clip(-c / a, 0, 1))
    elif t > 1:
        t, s = 1.0, float(np.clip((b - c) / a, 0, 1))
    return p0 + d1 * s, q0 + d2 * t


def _num(entry: dict, key: str, least: float | None = None, default=...):
    if key not in entry:
        if default is not ...:
            return default
        raise _Unusable(f"[[frame]] is missing `{key}`")
    v = entry[key]
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise _Unusable(f"{key} must be a number, got {v!r}")
    if least is not None and v < least:
        raise _Unusable(f"{key} must be at least {least:g}, got {v:g}")
    return float(v)
