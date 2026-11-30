"""Test rig base: the two 2020 cross pieces between the 2040 rails' ends, on the bench, held by corner brackets.

Frame: along x from 0 to its length, the profile centred on y and z.
"""
from build123d import Pos
from cad_agent.parts import extrusion_blank

MATERIAL = "aluminium"
PROCESS = "extrusion_cut"
MIN_FEATURE_MM = 2.0
CUTLIST = [{"kind": "2020", "length_mm": 280.0, "qty": 2}]
PARAMS = {"length": 280.0}


def build(length):
    b = extrusion_blank("2020", length, "x")
    return Pos(length / 2, 0, 0) * b
