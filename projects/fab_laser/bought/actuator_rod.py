"""The shutter actuator's rod, 8 mm, its lower end on the shutter's lug. Frame: its bottom at z 0, axis z."""
from build123d import Cylinder, Pos

SOURCE = "part of the linear actuator (linear_actuator.py)"
VENDOR = None
VERIFIED = False
MATERIAL = "steel"

PARAMS = {"d": 8.0, "length": 60.0}


def build(d, length):
    return Pos(0, 0, length / 2.0) * Cylinder(d / 2.0, length)
