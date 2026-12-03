"""A guide the shutter's edge slides up and down in, screwed to the outside of the outlet wall: a block with a slot
2.1 wide. Frame: its back (on the wall) at x 0, running +x; y 0..w, the slot open toward +y when side is +1 (the
front guide) and toward y 0 when -1 (the rear); its bottom at z 0.
"""
from build123d import Box, Pos

MATERIAL = "aluminium"
PROCESS = "cnc"
MIN_FEATURE_MM = 1.5

PARAMS = {"t": 5.0, "w": 18.0, "h": 120.0, "slot": (1.2, 3.3), "depth": 9.0, "side": 1}


def build(t, w, h, slot, depth, side):
    g = Pos(t / 2.0, w / 2.0, h / 2.0) * Box(t, w, h)
    y = w - depth / 2.0 if side > 0 else depth / 2.0
    return g - Pos((slot[0] + slot[1]) / 2.0, y + (0.5 if side > 0 else -0.5), h / 2.0) * Box(slot[1] - slot[0], depth + 1.0, h + 2)
