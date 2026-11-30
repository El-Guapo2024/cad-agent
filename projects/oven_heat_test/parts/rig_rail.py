"""Test rig base: the two 2040 rails, 40 high, lying on the bench and carrying the test box, the same way the full
oven's 2040 rails carry its hot box (smt_line parts/oven_support.py). Cut to length.

Frame: along x from 0 to its length, the profile centred on y and z (40 high in z).
"""
from build123d import Pos, Rot
from cad_agent.parts import extrusion_blank

MATERIAL = "aluminium"
PROCESS = "extrusion_cut"
MIN_FEATURE_MM = 2.0
CUTLIST = [{"kind": "2040", "length_mm": 400.0, "qty": 2}]
PARAMS = {"length": 400.0}


def build(length):
    b = extrusion_blank("2040", length, "x")
    return Pos(length / 2, 0, 0) * Rot(90, 0, 0) * b        # turned so its 40 side stands up
