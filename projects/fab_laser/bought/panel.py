"""A flat 3 mm aluminium enclosure panel (or 3 mm aluminium composite), cut to size by the framing supplier, with at
most one rectangular and one round cut-out: the enclosure's walls, roof and door. Opaque metal: blocks 355 nm and
1064 nm completely (the window is the only see-through part). Frame: flat in x-z, its corner at the origin, x 0..w,
y 0..t (its thickness), z 0..h; cut-outs in that x-z.
"""
from build123d import Box, Cylinder, Pos, Rot

SOURCE = "3 mm aluminium sheet or composite panel, cut to size (T-slot framing suppliers sell panels cut to order)"
VENDOR = None
VERIFIED = False
MATERIAL = "aluminium"

PARAMS = {"w": 500.0, "h": 500.0, "t": 3.0, "hole_x0": 0.0, "hole_x1": 0.0, "hole_z0": 0.0, "hole_z1": 0.0,
          "round_d": 0.0, "round_x": 0.0, "round_z": 0.0}


def build(w, h, t, hole_x0, hole_x1, hole_z0, hole_z1, round_d, round_x, round_z):
    p = Pos(w / 2.0, t / 2.0, h / 2.0) * Box(w, t, h)
    if hole_x1 > hole_x0 and hole_z1 > hole_z0:
        p -= Pos((hole_x0 + hole_x1) / 2.0, t / 2.0, (hole_z0 + hole_z1) / 2.0) * Box(hole_x1 - hole_x0, t + 2,
                                                                                          hole_z1 - hole_z0)
    if round_d > 0:
        p -= Pos(round_x, t / 2.0, round_z) * Rot(90, 0, 0) * Cylinder(round_d / 2.0, t + 2)
    return p
