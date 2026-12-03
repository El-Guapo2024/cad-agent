"""The outlet shutter's lifter: a small 12 V linear actuator (or a short pneumatic cylinder), 20 mm stroke, its rod
pointing down into a bore. Gravity closes the shutter; the actuator lifts it only to let a board out, and a switch
proves it closed before the laser may fire. Envelope only, PLACEHOLDER. Frame: its bottom at z 0, the rod's axis at
x 0 y 0.
"""
from build123d import Box, Cylinder, Pos

SOURCE = "class-typical micro linear actuator / compact air cylinder, 20 mm stroke, about 18 x 20 x 100; model not chosen"
VENDOR = None
VERIFIED = False

PARAMS = {"x": 18.0, "y": 20.0, "z": 100.0, "bore": 8.6, "depth": 60.0}


def build(x, y, z, bore, depth):
    return Pos(0, 0, z / 2.0) * Box(x, y, z) - Pos(0, 0, depth / 2.0) * Cylinder(bore / 2.0, depth)
