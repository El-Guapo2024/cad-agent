"""The oven's conveyor: a stainless balanced-weave mesh belt and what carries and drives it. Our own layout (Juan,
2026-11-29), from stock parts:

- the mesh: 220 wide (TPR's) and 4 thick. Balanced weave suits plain drums: it is friction-driven and stainless takes
  far more heat than 260 C (Ashworth). Flat-flex belts need sprockets of 70 mm or more (Ashworth, Wire Belt), too big;
- two drums, 50 across, at belt height at each end, outside the hot box; the drum's top carries the belt's top run;
  crowned about 1 mm (drawn straight) so the mesh centres itself, with edge guides (oven_guides) to stop it wandering;
- two idlers, 30 across, just outside the hot box, that drop the return run under it;
- two 6 mm stainless rods under the mesh inside the hot box, so it doesn't sag (Puhui's T-960 has centre support
  bars under its mesh for the same reason). They rest in notches on the two lower zone baffles (oven_chamber),
  their ends free in the end slots, so they grow 2.8 mm at 250 C without pushing on anything (spec [[expansion]]).
  Each end overhangs about 195: under its share of the mesh (about 4 N/m) a 6 mm rod sags under 0.1 mm;
- 8 mm shafts in four KP08 pillow blocks (55 x 13 x 28, shaft 15 up: the common 3D-printer part), on the frame,
  outside the heat; bearings are rated to about 200 C;
- tension (v0.7): the exit idler's shaft runs in vertical slots in two 4 mm plates on the 2040 rails
  (parts/oven_takeup.py); lowering it lengthens the belt's path. 0-8 mm of travel, drawn at mid travel (4);
- a NEMA 17 stepper with a planetary gearbox on the exit drum's shaft. 100-600 mm/min on a 50 drum is 0.6-3.8 rpm.

The belt is drawn as its path: top run, half-wraps over the drums, drops to the idlers, and the return run.
VERIFIED is False: the drum size the chosen weave needs (the maker's 180 / CB number) isn't confirmed.

Frame: x along the oven from its entry end (0); y centred on the belt; z 0 at the belt's top (the pass line).
"""
from build123d import Box, Cylinder, Plane, Polyline, Pos, Rot, extrude, make_face

SOURCE = ("our layout: mesh after TPR's 220; drum and belt choice per Ashworth's balanced-weave and flat-wire bulletins; "
          "support rods after Puhui's T-960; KP08 pillow blocks and NEMA 17 + planetary gearbox, stock")
VENDOR = "stainless balanced-weave belt (cut and joined to length), steel tube drums, KP08 blocks, NEMA 17 geared"
VERIFIED = False
MATERIAL = "steel"

PARAMS = {"length": 960.0, "mesh": 220.0, "t": 4.0, "drum": 50.0, "drum_x": 30.0, "idler": 30.0, "idler_x": 55.0,
          "return_z": -149.0, "takeup": 4.0, "exit_idler": 1, "box_x0": 116.0, "box_x1": 844.0, "rod_y": 60.0, "bearing_y": 202.0, "motor_y": 220.0}


def _strip(pts, width):
    """A belt segment: a side-profile polygon (x, z) extruded across the belt's width."""
    return extrude(Plane.XZ * make_face(Polyline(*pts, close=True)), amount=width / 2, both=True)


def build(length, mesh, t, drum, drum_x, idler, idler_x, return_z, takeup, exit_idler, box_x0, box_x1, rod_y, bearing_y, motor_y):
    R, r = drum / 2, idler / 2
    dz = -t - R                                    # the drums' axes
    xs = (drum_x, length - drum_x)
    ix = (idler_x, length - idler_x)
    belt = Pos(length / 2, 0, -t / 2) * Box(xs[1] - xs[0], mesh, t)                    # top run
    rz = (return_z, return_z - takeup)             # the return run's ends: the exit idler is lowered by the take-up
    belt += _strip([(ix[0], rz[0]), (ix[1], rz[1]), (ix[1], rz[1] + t), (ix[0], rz[0] + t)], mesh)   # return run
    for x, xi, s, z in ((xs[0], ix[0], -1, rz[0]), (xs[1], ix[1], 1, rz[1])):
        # over the drum's outer half, then down to the idler
        belt += _strip([(x, 0), (x + s * (R + t), dz), (x + s * R, dz), (x, -t)], mesh)
        belt += _strip([(x + s * (R + t), dz), (x, dz - R - t), (x, dz - R), (x + s * R, dz)], mesh)
        iz = z + t + r                             # down to the idler's side facing the drum, at its axis height
        belt += _strip([(x, dz - R - t), (xi + s * (r + t), iz), (xi + s * r, iz), (x, dz - R)], mesh)
    for x in xs:                                   # drums and their shafts, and the pillow blocks
        belt += Pos(x, 0, dz) * Rot(90, 0, 0) * Cylinder(R, mesh)
        belt += Pos(x, 0, dz) * Rot(90, 0, 0) * Cylinder(4.0, 2 * bearing_y + 13.0)
        for y in (-bearing_y, bearing_y):
            belt += Pos(x, y, dz - 15.0 + 14.0) * Box(55.0, 13.0, 28.0)
    for k, (x, z) in enumerate(zip(ix, rz)):       # idlers on shafts to the 2040 rails' inner faces (y +-140)
        if k == 1 and not exit_idler:
            continue                               # the line draws the take-up idler on its own (oven_idler)
        belt += Pos(x, 0, z + t + r) * Rot(90, 0, 0) * Cylinder(r, mesh)
        belt += Pos(x, 0, z + t + r) * Rot(90, 0, 0) * Cylinder(4.0, 280.0)
    for y in (-rod_y, rod_y):                      # support rods under the mesh, end to end inside the hot box
        belt += Pos((box_x0 + box_x1) / 2, y, -t - 3.0) * Rot(0, 90, 0) * Cylinder(3.0, box_x1 - box_x0)
    # the drive: coupling, planetary gearbox and NEMA 17 on the exit drum's shaft, outboard at the back
    x = xs[1]
    belt += Pos(x, motor_y + 12.5, dz) * Rot(90, 0, 0) * Cylinder(10.0, 25.0)
    belt += Pos(x, motor_y + 25.0 + 20.0, dz) * Rot(90, 0, 0) * Cylinder(21.0, 40.0)
    belt += Pos(x, motor_y + 65.0 + 24.0, dz) * Box(42.0, 48.0, 42.0)
    return belt
