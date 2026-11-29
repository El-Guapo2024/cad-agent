"""A stand under a module, so its board height meets the line's. Bought, not designed: any block, shelf or
table of this size does. 
Used for the small 20 x 20 x 23 blocks under the conveyor's rail ends (assembly.py rail_blocks). (v0.4 also stood
the LumenPnP on a 159.9 one, under TPR's 340 pass line; the compact oven made that unnecessary.)

Frame: its top at z 0, centred on x and y.
"""
from build123d import Box, Pos

SOURCE = "any block or bench shelf of this size; the rail blocks' size, from the rails and extrusions"
VENDOR = None
VERIFIED = False                 # not chosen yet

PARAMS = {"length": 20.0, "depth": 20.0, "height": 23.0}


def build(length, depth, height):
    return Pos(0, 0, -height / 2) * Box(length, depth, height)
