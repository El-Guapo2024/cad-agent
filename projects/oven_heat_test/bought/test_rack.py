"""The board's rack inside the test box: a piece of the same stainless balanced-weave mesh the oven's belt uses,
220 across (the belt's width) by 200 along, its top at the pass line, on four 6 mm stainless rod legs that stand on
the liner floor. It puts a board exactly where the belt carries it in the full oven (bought/oven_belt.py in smt_line:
mesh 4 thick, top at z 0, support rods at -7), so the heaters see the same gaps: 30 above, 20 below.

Legs at x +-90: clear of the bottom heater, which is 60 along x. Cut from mesh offcut and rod; bent or welded.

Frame: centred on x and y; z 0 at the mesh top (the pass line); legs down to -floor_z.
"""
from build123d import Box, Cylinder, Pos

SOURCE = "our design: mesh and height from the full oven's belt (smt_line bought/oven_belt.py)"
VENDOR = "stainless balanced-weave mesh offcut and 6 mm stainless rod"
VERIFIED = True
MATERIAL = "steel"

PARAMS = {"along": 200.0, "across": 220.0, "t": 4.0, "leg_x": 90.0, "leg_y": 100.0, "floor_z": 60.0}


def build(along, across, t, leg_x, leg_y, floor_z):
    r = Pos(0, 0, -t / 2) * Box(along, across, t)
    for x in (-leg_x, leg_x):
        for y in (-leg_y, leg_y):
            r += Pos(x, y, -(floor_z + t) / 2) * Cylinder(3.0, floor_z - t)
    return r
