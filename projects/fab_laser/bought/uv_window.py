"""The door's viewing window: laser-safety acrylic rated for both candidate lasers (OD 8 at 355 nm and OD 7 at
1064 nm class, amber), screwed behind the door's cut-out with 15 mm overlap all round. PLACEHOLDER size and rating
until the laser is chosen: the rating must be checked against the chosen laser's power and wavelength (EN 207/208
style), not assumed. Frame: centred in x and z, its back at y 0, running +y.
"""
from build123d import Box, Pos

SOURCE = "laser-safety acrylic window, e.g. OptoSigma's amber VTL Nd:YAG/YAG-UV class (OD8 @ 355, OD7 @ 1064); cut to size; UNVERIFIED rating for the chosen laser"
VENDOR = None
VERIFIED = False
MATERIAL = "acrylic"

PARAMS = {"w": 210.0, "h": 290.0, "t": 6.0}


def build(w, h, t):
    return Pos(0, t / 2.0, 0) * Box(w, t, h)
