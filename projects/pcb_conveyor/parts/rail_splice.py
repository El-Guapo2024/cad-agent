"""Rail splice: the bar bolted across the joint of a transport rail's two halves (parts/rail.py), on the rail's outer
face, so the halves stay in line and the guide face and the belt ledge run on unbroken. Machined aluminium.

Frame: its inner face (against the rail's outer face) at y 0, the bar in -y; centred in x on the joint; z 0 at the
belt's top, as the rail's. Two M5 bolts each side, through its 5.5 holes into the rail's blind tapped holes, so
nothing comes through to the rail's inner face, the board's guide.
"""
from build123d import Box, Cylinder, Pos, Rot

MATERIAL = "aluminium"
PROCESS = "cnc"
MIN_FEATURE_MM = 2.0
EXPECT_FEATURES = 4

PARAMS = {"length": 100.0, "thick": 8.0, "z0": -60.0, "z1": -20.0, "hole_x": (12.0, 38.0), "hole_z": -40.0,
          "hole": 5.5}


def build(length, thick, z0, z1, hole_x, hole_z, hole):
    bar = Pos(0, -thick / 2.0, (z0 + z1) / 2.0) * Box(length, thick, z1 - z0)
    for x in hole_x:
        for sx in (-1, 1):
            bar -= Pos(sx * x, -thick / 2.0, hole_z) * Rot(90, 0, 0) * Cylinder(hole / 2.0, thick + 2)
    return bar
