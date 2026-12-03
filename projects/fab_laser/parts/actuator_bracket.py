"""Holds the shutter's actuator: a flange screwed to the outside of the outlet wall and a shelf the actuator's top
bolts under. Frame: the flange's back (on the wall) at x 0; y 0..w; its bottom at z 0.
"""
from build123d import Box, Pos

MATERIAL = "aluminium"
PROCESS = "cnc"
MIN_FEATURE_MM = 2.0

PARAMS = {"w": 30.0, "flange": (3.0, 60.0), "shelf": (19.0, 5.0), "shelf_z": 0.0}


def build(w, flange, shelf, shelf_z):
    b = Pos(flange[0] / 2.0, w / 2.0, flange[1] / 2.0) * Box(flange[0], w, flange[1])
    return b + Pos(shelf[0] / 2.0, w / 2.0, shelf_z + shelf[1] / 2.0) * Box(shelf[0], w, shelf[1])
