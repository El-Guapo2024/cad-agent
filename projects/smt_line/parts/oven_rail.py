"""Oven frame: the six 2020 rails along the oven: two on the bench, two on top of the posts, and two bolted to the posts' outer faces that carry the drum bearings.

Our own design (Juan, 2026-11-29): an aluminium extrusion frame, easy to build ourselves, around a hot box sized after
TPR's tabletop oven (see bought/oven_chamber.py). Aluminium extrusion keeps its strength only below about 150-200 C
(6063-T6), so every rail stays outside the 40-60 mm of ceramic-fibre board. Cut to length; the ends are tapped for
corner brackets or end-fasteners.

Frame: along x from 0 to its length, the profile centred on y and z (2040: 40 high in z).
"""
from build123d import Pos

from cad_agent.parts import extrusion_blank

MATERIAL = "aluminium"
PROCESS = "extrusion_cut"
MIN_FEATURE_MM = 2.0
CUTLIST = [{"kind": "2020", "length_mm": 960.0, "qty": 6}]

PARAMS = {"length": 960.0}


def build(length):
    b = extrusion_blank("2020", length, "x")
    return Pos(length / 2, 0, 0) * b
