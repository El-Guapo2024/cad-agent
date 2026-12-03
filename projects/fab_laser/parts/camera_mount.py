"""A block under the laser arm that the board camera screws to, beside the f-theta lens. Frame: its top (on the
arm's underside) at z 0, centred.
"""
from build123d import Box, Pos

MATERIAL = "aluminium"
PROCESS = "cnc"
MIN_FEATURE_MM = 2.0

PARAMS = {"w": 50.0, "t": 10.0}


def build(w, t):
    return Pos(0, 0, -t / 2.0) * Box(w, w, t)
