"""The exit fan's plate: a 3 mm aluminium plate across the two top 2020 rails just behind the hot box, with the fan
(bought/oven_fan.py) screwed under it over a 76 mm hole. Two M5 slots at each end take T-nuts in the rails' top
slots, so it slides along them to set the fan over the exit. Our own design (2026-11-30): the usual way a fan is
hung over a conveyor's exit, a flat bracket bolted to the frame. Its far edge overhangs the rails' ends by 20 mm,
which a 3 mm plate carries easily under a 90 g fan; the slots (slot_x) sit on the rails.

Frame: centred on x (along the oven) and y (across it), its bottom face (on the rails) at z 0.
"""
from build123d import Box, Cylinder, Pos, SlotCenterToCenter, extrude, Plane

MATERIAL = "aluminium"
PROCESS = "laser_cut"
MIN_FEATURE_MM = 2.0
PARAMS = {"along": 90.0, "across": 400.0, "thick": 3.0, "rail_y": 182.0, "slot_len": 20.0, "slot_w": 5.5, "slot_x": (-27.0, 3.0),
          "fan_x": 0.0, "bore": 76.0, "pitch": 71.5, "hole": 4.3}


def build(along, across, thick, rail_y, slot_len, slot_w, slot_x, fan_x, bore, pitch, hole):
    p = Pos(0, 0, thick / 2) * Box(along, across, thick)
    p -= Pos(fan_x, 0, thick / 2) * Cylinder(bore / 2, thick + 2)
    for x in (-pitch / 2, pitch / 2):
        for y in (-pitch / 2, pitch / 2):
            p -= Pos(fan_x + x, y, thick / 2) * Cylinder(hole / 2, thick + 2)
    for y in (-rail_y, rail_y):
        for x in slot_x:
            slot = Plane.XY * SlotCenterToCenter(slot_len - slot_w, slot_w)
            p -= Pos(x, y, 0) * extrude(slot, amount=thick)
    return p
