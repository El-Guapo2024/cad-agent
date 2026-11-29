"""Belt tension: two 4 mm aluminium plates, one on each 2040 rail's inner face at the exit idler, with a vertical slot
the idler's 8 mm shaft runs in. The shaft is clamped by nuts on its threaded ends; an M5 jack screw from the plate's
top edge (tapped) sets its height. 0-8 mm of travel. Our own design (Juan, 2026-11-29): a slotted take-up, the usual
way a conveyor belt is tensioned (Rapid Star's belts and most mesh-belt ovens adjust one roller in a slot).

Frame: the plate in the x-z plane, centred on x and z, its back face (on the rail) at y 0, standing in +y.
"""
from build123d import Box, Pos, SlotCenterToCenter, extrude, Plane

MATERIAL = "aluminium"
PROCESS = "laser_cut"
MIN_FEATURE_MM = 2.0
PARAMS = {"width": 36.0, "height": 40.0, "thick": 4.0, "slot_w": 8.4, "travel": 8.0, "slot_z": 6.0}


def build(width, height, thick, slot_w, travel, slot_z):
    p = Pos(0, thick / 2, 0) * Box(width, thick, height)
    slot = Plane.XZ.offset(-thick / 2) * SlotCenterToCenter(travel, slot_w, rotation=90)
    p -= Pos(0, 0, slot_z) * extrude(slot, amount=thick, both=True)
    return p
