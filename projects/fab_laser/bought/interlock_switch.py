"""The door's safety interlock: a coded (tongue or magnetic) safety switch wired into the laser's enable and the
e-stop chain, so the laser cannot fire with the door open (the IEC 60825-1 class 1 enclosure idea). Envelope only,
PLACEHOLDER: class-typical tongue safety switch body. Frame: centred.
"""
from build123d import Box

SOURCE = "class-typical tongue-operated safety interlock switch, about 20 x 15 x 40 body; model not chosen"
VENDOR = None
VERIFIED = False

PARAMS = {"x": 20.0, "y": 15.0, "z": 40.0}


def build(x, y, z):
    return Box(x, y, z)
