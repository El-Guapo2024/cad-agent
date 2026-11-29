"""Space for the controller: a bought, ready-made 240 V plug-in temperature controller box (Juan, 2026-11-29: buy the
electronics pre-made; the CAD is ours). Candidates: Inkbird IPB-26 (240 V, 30 A), Tempco PCM series (240 V, 16-48 A).
Not chosen yet, so it is drawn as a 300 x 200 x 150 box with its knob/display and a heatsink, to keep its space on
the bench and its distance from the hot box. It needs a 14-30 cord (or one fitted), and a separate over-temperature
cutoff if it has none.

Frame: its bottom at z 0, centred on x and y.
"""
from build123d import Box, Cylinder, Pos

SOURCE = "placeholder for a bought pre-wired 240 V controller box (Inkbird IPB-26 / Tempco PCM class); not chosen"
VENDOR = "bought pre-wired 240 V controller box, not chosen"
VERIFIED = False
MATERIAL = "steel"
MASS_G = 4000.0
MASS_SOURCE = "estimate for a pre-wired controller box"

PARAMS = {"length": 300.0, "width": 200.0, "height": 150.0}


def build(length, width, height):
    b = Pos(0, 0, height / 2) * Box(length, width, height)
    b += Pos(length / 2 - 60.0, 0, height + 15.0) * Cylinder(20.0, 30.0)                 # its knob / display
    b += Pos(-length / 2 + 70.0, -width / 2 - 20.0, height / 2) * Box(100.0, 40.0, 100.0)  # heatsink, outside
    return b
