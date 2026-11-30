"""Oven frame: the two 2040 rails, 40 high, standing on the bench crosses and carrying the hot box (and the return idlers' shafts).

Our own design (Juan, 2026-11-29): an aluminium extrusion frame, easy to build ourselves, around a hot box sized after
TPR's tabletop oven (see bought/oven_chamber.py). Aluminium extrusion keeps its strength only below about 150-200 C
(6063-T6), so every rail stays outside the 40-60 mm of ceramic-fibre board. Cut to length; the ends are tapped for
corner brackets or end-fasteners.

Frame: along x from 0 to its length, the profile centred on y and z (2040: 40 high in z).
"""
from build123d import Pos, Rot

from cad_agent.parts import extrusion_blank

MATERIAL = "aluminium"
PROCESS = "extrusion_cut"
MIN_FEATURE_MM = 2.0
CUTLIST = [{"kind": "2040", "length_mm": 960.0, "qty": 2}]

PARAMS = {"length": 960.0}


def build(length):
    b = extrusion_blank("2040", length, "x")
    return Pos(length / 2, 0, 0) * Rot(90, 0, 0) * b        # turned so its 40 side stands up
