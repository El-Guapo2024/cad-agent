"""The oven belt's take-up idler (v0.7): a 30 mm steel roller, 220 long (the mesh's width), on an 8 mm shaft 280 long
whose threaded ends run in the slotted take-up plates (parts/oven_takeup.py) on the 2040 rails. M5 jack screws in
the plates set its height and nuts on the shaft clamp it. Drawn on its own (not in oven_belt) so the check can move
it through its travel.

Frame: the shaft's axis along y, centred; x and z 0 on the axis.
"""
from build123d import Cylinder, Rot

SOURCE = "stock 30 mm steel tube roller on an 8 mm shaft, sized after the belt's other idler (oven_belt)"
VENDOR = "30 mm steel tube, 8 mm threaded rod or shaft, two 608-size bearings or bushings"
VERIFIED = False
MATERIAL = "steel"
MASS_G = 900.0
MASS_SOURCE = "estimate: 30 x 1.5 mm steel tube 220 long (about 0.25 kg) and an 8 mm shaft 280 long (0.11 kg), ends"

PARAMS = {"roller": 30.0, "length": 220.0, "shaft": 8.0, "shaft_len": 280.0}


def build(roller, length, shaft, shaft_len):
    return Rot(90, 0, 0) * Cylinder(roller / 2, length) + Rot(90, 0, 0) * Cylinder(shaft / 2, shaft_len)
