"""Fume-extraction tube, 50 OD aluminium or rigid PVC, cut to length: the suction bar behind the board (a slot along
it facing the board, the far end capped) and the duct out through the back wall to the extractor's hose. Axis along
z, centred; the slot on the -y side; the cap at +z; a side hole on +x at z side_z (for the bar to plug into).
"""
from build123d import Box, Cylinder, Pos, Rot

SOURCE = "50 mm OD x 2 tube, cut to length; the extractor's hose fits over the outside end"
VENDOR = None
VERIFIED = False
MATERIAL = "aluminium"

PARAMS = {"length": 200.0, "od": 50.0, "wall": 2.0, "cap": 0.0, "slot_w": 0.0, "slot_l": 0.0, "side_z": 0.0,
          "side_d": 0.0}


def build(length, od, wall, cap, slot_w, slot_l, side_z, side_d):
    t = Cylinder(od / 2.0, length) - Cylinder(od / 2.0 - wall, length + 2)
    if cap:
        t += Pos(0, 0, length / 2.0 - wall / 2.0) * Cylinder(od / 2.0, wall)
    if slot_w > 0:
        t -= Pos(0, -od / 2.0, 0) * Box(slot_w, od / 2.0, slot_l)
    if side_d > 0:
        t -= Pos(od / 2.0, 0, side_z) * Rot(0, 90, 0) * Cylinder(side_d / 2.0, od / 2.0)
    return t
