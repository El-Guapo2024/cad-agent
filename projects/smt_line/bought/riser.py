"""A stand under a module, so its board height meets the line's. Bought, not designed: any block, shelf or
table of this size does. 
It goes under the pick-and-place: the TPR oven's pass line is about 340 above the bench and the LumenPnP's board,
on its own feet, 180.1, so the LumenPnP needs 159.9 under its legs (which stand within 623 x 653). Small ones
(20 x 20 x 23) also go under the conveyor's rail ends (assembly.py rail_blocks).

Frame: its top at z 0, centred on x and y.
"""
from build123d import Box, Pos

SOURCE = "any block or bench shelf of this size; footprint the LumenPnP's legs, from its CAD"
VENDOR = None
VERIFIED = False                 # not chosen yet

PARAMS = {"length": 640.0, "depth": 660.0, "height": 159.9}


def build(length, depth, height):
    return Pos(0, 0, -height / 2) * Box(length, depth, height)
