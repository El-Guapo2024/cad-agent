"""Bring the two borrowed designs into projects/smt_line/bought/ as STEP files, from the open sources themselves.

    .venv/bin/python -I projects/smt_line/research/borrow.py <lumenpnp clone> <Rapid-Star clone> [--check]

Each clone must be at the commit its sidecar names (`upstream_commit`; LUMENPNP_COMMIT and RAPID_STAR_COMMIT below
when written afresh). The STEPs are written by cad_agent.export.write_step, which gives the same bytes for the same
shape in any process, so the sha256 in each sidecar holds wherever this is run. `--check` (what CI runs, where the
STEPs are not in git) writes the STEPs and compares them with the sidecars' sha256 instead of rewriting the sidecars,
and exits 1 when they differ.

  pnp_v4.step       the LumenPnP v4 (Opulo, CERN-OHL-W v2), src/assembly.FCStd at github.com/opulo-inc/lumenpnp,
                    in its own frame (x across, y front to back, z up; the lower side extrusions' tops at z 40).
                    Kept: frame, legs, plates, gantry, head, cameras, nozzle rack, control box. Left out: fasteners,
                    belts, cable clips and tubes (no bearing on the fit, and 400 MB with them); the strip feeders
                    and the board holder (the conveyor takes their place); the two rear staging plates (the
                    conveyor's rollers and rails pass where they were).
  pnp_conveyor.step the PCB conveyor of Deltaprintr's Rapid Star (github.com/Deltaprintr/Rapid-Star, Mechanics/
                    Machine Assembly v27.step; CC BY-NC-SA 4.0, used with Deltaprintr's permission, which Juan got
                    on 2026-11-27): its two `Conveyer` sub-assemblies, every body but the fasteners and the corner
                    brackets (those bolt to Rapid Star's own frame). Each is a 2020 rail, 640 long, carrying a 4 mm
                    flat belt on five 13 mm pulleys, driven by an N20 gear motor at one end; a guide plate, two
                    hoods, a servo-lifted gripper bar that clamps the board up against the hoods, a limit-switch
                    board, and on one rail the board-stop solenoid. Moved, not changed: turned from Rapid Star's
                    y-up frame to z-up with the rails along x, the rails standing on 23 mm blocks across the tops
                    of the LumenPnP's lower side extrusions (see RS_LIFT), the front rail's guide on the line Opulo's
                    own conveyor prototype ran its front wall (y 270.6), the back rail 143.9 behind it for a
                    140-wide board (Rapid Star fixes its rails at one spacing, set here for our board), and along x so the
                    belts end 8.0 short of the oven's end roller. The one body changed: each guide plate is cut
                    about 2.2 mm short at the oven end (with Deltaprintr's permission), so it stays 1.05 clear.

Opulo's notice, which the licence asks every derivative to carry: "LumenPnP is (c) by Opulo. This notice must be
included in any distributions of this project or derivative works." Rapid Star's licence asks for credit to
Deltaprintr and the same licence on adaptations. LumenPnP, Opulo, Deltaprintr and Rapid Star are their owners' marks,
so the parts are called pnp_* here and the credit is in the sidecars.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
from fcstd_read import Doc, bbox, resolve, world          # noqa: E402

from OCP.gp import gp_Trsf, gp_Vec                          # noqa: E402
from OCP.TopLoc import TopLoc_Location              # noqa: E402
from build123d import Compound, Shape  # noqa: E402

from cad_agent.export import write_step  # noqa: E402

BOUGHT = HERE.parent / "bought"

# the upstream commits the STEPs were built from (github.com/opulo-inc/lumenpnp, github.com/Deltaprintr/Rapid-Star)
LUMENPNP_COMMIT = "64cf68d5b7980f095ef11913065e7f45a1e3e447"
RAPID_STAR_COMMIT = "e7688a09e362e54c97f327699d527f8a4519a147"
CHECK = False            # set by --check
MISMATCH = []

DROP = re.compile(r"screw|nut|washer|bhcs|shcs|clip|belt|tube|tee|union|cable|strip-feeder|board-support|t-nut|"
                  r"^Body0(0[89]|1\d|20)$|^Body001$|mobo", re.I)
# Body008/009: the rear staging plates. Body001, Body010..020: the board holder's clamps and slats.

RS_DROP = re.compile(r"screw|nut|washer|standoff|corner_bracket", re.I)
# Rapid Star is drawn y-up: x' = x, y' = -z, z' = y.
RS_UP = (1, 0, 0, 0,  0, 0, -1, 0,  0, 1, 0, 0)
RS_FRONT_GUIDE_Y = 270.6     # where Opulo's prototype had its front wall: clear of the LumenPnP's control box
RS_LANE = 143.9              # guide to guide: a 140-wide board with 3.9 to spare, as Opulo's prototype had it
# Rapid Star's frame is 640 wide and the LumenPnP's 600. Each guide plate hangs 21.6 below its rail at x 220..280 from
# the rail's middle, to carry the lower pulleys, which on Rapid Star is inside its side extrusions; on the LumenPnP the
# +x one lands on the right side extrusion. So each rail end stands on a bought 23 mm block (assembly.py `rail_blocks`),
# which lifts the guides 1.4 clear of the extrusions' tops, and no part of Rapid Star's is changed.
# The lift can't be more than 23.3: the front guide's -x end then meets a LumenPnP part outside its left side
# extrusion (x -60.7..-20.7, its bottom at z 84.4). At 23.0 the guide clears both by 1.4.
RS_LIFT = 23.0
# The guides run 9.1 past the belts at each end, and the oven can't come closer than the LumenPnP's right Y motor, so
# drawn whole they kept the belts 10.2 from the IN6's end roller (its front at x 657.00 as the check measures it), over
# SMEMA's 9.5. With Deltaprintr's permission each guide is cut short at the oven end (2.2 mm off a printed part): the
# belts end 8.0 from the roller and the guides 1.05 short of it.
RS_BELT_END_X = 649.0
RS_GUIDE_END_X = 655.95
# Lifted, the front rail's limit-switch board (it stands 8 above the rail, at the rail's -x end) reaches into the
# LumenPnP's upper left side extrusion (x 0..20). It bolts to the rail's T-slot, so it slides along the rail to 1 mm
# inside the extrusion's inner face. The back rail's switch is at the +x end, outside the frame, 3.9 clear.
UPPER_EXTRUSION_X = 20.0     # the upper left side extrusion's inner face (pnp_v4)


def bodies(path):
    d = Doc.get(path)
    for n, t in d.types.items():
        if t == "App::Link" or (t in ("Part::Feature", "Part::FeaturePython", "PartDesign::Body") and d.shape(n) is not None):
            if not d.visible(n):
                continue
            s = resolve(d, n)
            if s is None or s.IsNull():
                continue
            yield d.label(n), world(d, n, s)


def planes(s, axis):
    """(position, area, facing +1/-1) of each flat face of a body square to x, y or z."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.BRepGProp import BRepGProp
    from OCP.GeomAbs import GeomAbs_Plane
    from OCP.GProp import GProp_GProps
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    e = TopExp_Explorer(s, TopAbs_FACE)
    while e.More():
        f = TopoDS.Face(e.Current()); a = BRepAdaptor_Surface(f)
        if a.GetType() == GeomAbs_Plane:
            n = getattr(a.Plane().Axis().Direction(), axis)()
            if abs(abs(n) - 1) < 1e-9:
                g = GProp_GProps(); BRepGProp.SurfaceProperties_s(f, g)
                out = 1 if (n > 0) != (f.Orientation() == TopAbs_REVERSED) else -1
                yield getattr(a.Plane().Location(), axis)(), g.Mass(), out
        e.Next()


def move(s, d):
    f = gp_Trsf(); f.SetTranslation(gp_Vec(*d)); return s.Moved(TopLoc_Location(f))


def cut_beyond(s, x):
    """The body with everything past x (toward +x) cut off."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
    from OCP.gp import gp_Pnt
    x0, y0, z0, x1, y1, z1 = bbox(s)
    c = BRepAlgoAPI_Cut(s, BRepPrimAPI_MakeBox(gp_Pnt(x, y0 - 1, z0 - 1), gp_Pnt(x1 + 1, y1 + 1, z1 + 1)).Shape()); c.Build()
    return c.Shape()


def trsf(v):
    t = gp_Trsf(); t.SetValues(*v); return t


def rapid_star(path):
    """Each Rapid Star conveyor's bodies, in z-up Rapid Star coordinates, and which side it is ('front'/'back')."""
    from build123d import import_step
    a = import_step(str(path))
    convs = [c for c in a.children if re.match(r"Conveyer_v\d+", c.label)]
    assert len(convs) == 2, [c.label for c in a.children]
    up = trsf(RS_UP)
    out = {}
    for c in convs:
        m = up.Multiplied(c.location.wrapped.Transformation())
        bodies_ = [(k.label, k.wrapped.Moved(TopLoc_Location(m))) for k in c.children if not RS_DROP.search(k.label)]
        rail = next(s for lab, s in bodies_ if lab.startswith("2020-640"))
        out["front" if (bbox(rail)[1] + bbox(rail)[4]) / 2 < 0 else "back"] = bodies_
    return out


def guide_face(bodies_, side):
    """The guide plate's face the board's edge runs against: the inner (lane) side of the guide."""
    g = next(s for lab, s in bodies_ if lab.startswith("Conveyer_Guide"))
    ys = [(y, a) for y, a, o in planes(g, "Y") if a > 5000 and (o > 0) == (side == "front")]
    return max(ys, key=lambda t: t[1])[0]


def flat_tops(s):
    """The heights of the upward-facing flat faces of a body: the conveyor's ledges, for the board's height."""
    return [z for z, _, o in planes(s, "Z") if o > 0]


def commit_of(clone) -> str | None:
    head = Path(clone) / ".git" / "HEAD"
    try:
        import subprocess
        return subprocess.run(["git", "-C", str(clone), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:
        return head.read_text().strip() if head.exists() else None


def write(name, shapes, sidecar):
    p = BOUGHT / f"{name}.step"
    write_step(Compound([Shape(s) for s in shapes]), p)
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    side = p.with_suffix(".json")
    if CHECK:
        pinned = json.loads(side.read_text()).get("sha256")
        ok = pinned == sha
        print(f"{p.name}: {len(shapes)} bodies, sha256 {sha[:12]} {'matches' if ok else 'DIFFERS from'} the sidecar's "
              f"{(pinned or 'none')[:12]}")
        if not ok:
            MISMATCH.append(p.name)
        return
    sidecar["sha256"] = sha
    side.write_text(json.dumps(sidecar, indent=1) + "\n")
    print(f"wrote {p.name}: {len(shapes)} bodies, {p.stat().st_size / 1e6:.1f} MB")


def main(lumen, rs):
    for clone, want in ((lumen, LUMENPNP_COMMIT), (rs, RAPID_STAR_COMMIT)):
        got = commit_of(clone)
        if got != want:
            print(f"warning: {clone} is at {got}, not {want}; the STEP will not match its sidecar")
    pnp = [(lab, s) for lab, s in bodies(Path(lumen) / "src" / "assembly.FCStd") if not DROP.search(lab)]
    keep = [s for _, s in pnp]
    frame = dict(pnp)
    write("pnp_v4", keep, {
        "source": "https://github.com/opulo-inc/lumenpnp src/assembly.FCStd (LumenPnP v4), read by tools/fcstd_read.py",
        "vendor": "Opulo (open hardware)", "licence": "CERN-OHL-W-2.0",
        "notice": "LumenPnP is (c) by Opulo. This notice must be included in any distributions of this project or derivative works.",
        "verified": True, "geometry": "exact", "upstream_commit": LUMENPNP_COMMIT,
        "changes": "fasteners, belts, cables, strip feeders, board holder, the motherboard (inside the control box) and the two rear staging plates left out"})

    convs = rapid_star(Path(rs) / "Mechanics" / "Machine Assembly v27.step")
    top = max(max(z for z, a, _ in planes(frame[k], "Z") if a > 2000)
              for k in ("vslot-extrusion-20mmx20mmx600mm003", "vslot-extrusion-20mmx20mmx600mm001"))
    rail_bottom = min(bbox(s)[2] for side in convs.values() for lab, s in side if lab.startswith("2020-640"))
    belt_end = max(bbox(s)[3] for side in convs.values() for lab, s in side if lab.startswith("Belt"))
    dx, dz = RS_BELT_END_X - belt_end, top + RS_LIFT - rail_bottom
    move_by = {}
    for side, want in (("front", RS_FRONT_GUIDE_Y), ("back", RS_FRONT_GUIDE_Y + RS_LANE)):
        move_by[side] = (dx, want - guide_face(convs[side], side), dz)
    conv = []
    for side, bs in convs.items():
        for lab, s in bs:
            s = move(s, move_by[side])
            if lab.startswith("Conveyor_Limit_Switch") and bbox(s)[0] < UPPER_EXTRUSION_X + 1.0:
                slide = UPPER_EXTRUSION_X + 1.0 - bbox(s)[0]
                print(f"slid {lab} {slide:.3f} along its rail")
                s = move(s, (slide, 0.0, 0.0))
            if lab.startswith("Conveyer_Guide") and bbox(s)[3] > RS_GUIDE_END_X:
                print(f"cut {lab} {bbox(s)[3] - RS_GUIDE_END_X:.3f} short at the oven end")
                s = cut_beyond(s, RS_GUIDE_END_X)
            conv.append(s)
    belts = sorted({round(z, 6) for side, bs in convs.items() for lab, s in bs if lab.startswith("Belt")
                    for z in flat_tops(move(s, move_by[side]))})
    print("belt tops (z, pick-and-place frame):", belts)
    print("rails span x", [tuple(round(v, 3) for v in (bbox(move(s, move_by[sd]))[0], bbox(move(s, move_by[sd]))[3]))
                           for sd, bs in convs.items() for lab, s in bs if lab.startswith("2020-640")])
    print("conveyor reaches x", round(max(bbox(c)[3] for c in conv), 3))
    print("belts end at x", round(max(bbox(move(s, move_by[sd]))[3] for sd, bs in convs.items() for lab, s in bs if lab.startswith("Belt")), 3))
    write("pnp_conveyor", conv, {
        "source": "https://github.com/Deltaprintr/Rapid-Star Mechanics/Machine Assembly v27.step, the two Conveyer sub-assemblies",
        "vendor": "Deltaprintr (open hardware)", "licence": "CC BY-NC-SA 4.0; used with Deltaprintr's permission (Juan, 2026-11-27)",
        "notice": "Rapid Star conveyor by Deltaprintr (deltaprintr.com), CC BY-NC-SA 4.0. Deltaprintr and Rapid Star are trademarks of Deltaprinter Inc.",
        "verified": False, "geometry": "exact", "upstream_commit": RAPID_STAR_COMMIT,
        "changes": f"fasteners and the corner brackets (for Rapid Star's own frame) left out; turned from y-up to z-up; moved, front conveyor by {tuple(round(v, 4) for v in move_by['front'])}, back by {tuple(round(v, 4) for v in move_by['back'])}, so the rails stand on {RS_LIFT} mm blocks on the LumenPnP's lower side extrusions, the lane is {RS_LANE} guide to guide, and the belts end at x {RS_BELT_END_X}; the front rail's limit-switch board slid along its rail's T-slot to 1 mm inside the LumenPnP's upper left side extrusion; the one change to a body: both guide plates cut short at x {RS_GUIDE_END_X} (about 2.2 mm off the oven end), with Deltaprintr's permission, so the board's jump to the oven is within SMEMA's 9.5. Unverified: how the rails fasten to the blocks and extrusions is not drawn"})


if __name__ == "__main__":
    CHECK = "--check" in sys.argv[3:]
    main(*sys.argv[1:3])
    if MISMATCH:
        print("the rebuilt STEPs differ from their sidecars:", ", ".join(MISMATCH))
        sys.exit(1)
