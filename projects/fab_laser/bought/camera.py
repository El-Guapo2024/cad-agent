"""The board camera: a 38 x 38 USB board camera with an M12 lens, looking straight down from under the laser arm.
It finds the board's tooling holes (and the side-A holes when side B is up) so the job is shifted and turned to
match before cutting. PLACEHOLDER: lens focal length and sensor not chosen. Frame: its top (the mounting face) at
z 0, the lens axis at x 0 y 0, looking -z.
"""
from build123d import Box, Cylinder, Pos

SOURCE = "class-typical 38 x 38 mm USB board camera (5 MP class) with an M12 lens; model not chosen"
VENDOR = None
VERIFIED = False

PARAMS = {"w": 38.0, "body": 25.0, "lens_d": 16.0, "lens_l": 18.0}


def build(w, body, lens_d, lens_l):
    return Pos(0, 0, -body / 2.0) * Box(w, w, body) + Pos(0, 0, -body - lens_l / 2.0) * Cylinder(lens_d / 2.0, lens_l)
