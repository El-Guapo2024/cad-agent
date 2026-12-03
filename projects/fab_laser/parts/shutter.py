"""The outlet shutter: a 1.5 mm aluminium plate outside the outlet wall that drops over the board slot while the
laser fires (gravity closes it), notched over the conveyor's rails, with a lug on top for the actuator's rod. Frame:
its back face (toward the wall) at x 0, running +x; y as fab_laser's; its bottom at z 0.
"""
from build123d import Box, Pos

MATERIAL = "aluminium"
PROCESS = "cnc"
MIN_FEATURE_MM = 1.5

PARAMS = {"t": 1.5, "y0": -10.0, "y1": 180.0, "h": 83.0, "notch_f": (1.0, 19.5), "notch_r": (150.4, 168.9),
          "notch_h": 8.0, "lug": (16.0, 12.0, 12.0), "lug_y": 85.0}


def build(t, y0, y1, h, notch_f, notch_r, notch_h, lug, lug_y):
    s = Pos(t / 2.0, (y0 + y1) / 2.0, h / 2.0) * Box(t, y1 - y0, h)
    for a, b in (notch_f, notch_r):
        s -= Pos(t / 2.0, (a + b) / 2.0, notch_h / 2.0 - 1.0) * Box(t + 2, b - a, notch_h + 2.0)
    lx, ly, lz = lug
    return s + Pos(t + lx / 2.0, lug_y, h + 2.0 - lz / 2.0) * Box(lx, ly, lz)
