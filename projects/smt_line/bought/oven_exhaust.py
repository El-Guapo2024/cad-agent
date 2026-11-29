"""An exhaust collar on the hot box's roof, over a 50 mm hole: a short 2" steel duct stub with a round flange,
screwed through the board into the liner. Flexible aluminium duct runs from it to a small inline fan outside (bought
with the electronics). Two of them, near the entry and the exit, take the flux fumes out (commercial ovens exhaust at
both ends; TPR's has exhaust ports on its hood).

Frame: centred on x and y, the flange's bottom at z 0 (on the roof).
"""
from build123d import Cylinder, Pos

SOURCE = "stock 2 in steel duct collar with flange (HVAC start collar class)"
VENDOR = "2 in (50 mm) steel start collar / duct stub"
VERIFIED = False
MATERIAL = "steel"
MASS_G = 150.0
MASS_SOURCE = "estimate for a 2 in steel collar"

PARAMS = {"bore": 50.0, "wall": 1.0, "flange": 90.0, "flange_t": 2.0, "height": 60.0}


def build(bore, wall, flange, flange_t, height):
    c = Pos(0, 0, flange_t / 2) * Cylinder(flange / 2, flange_t)
    c += Pos(0, 0, height / 2) * Cylinder(bore / 2 + wall, height)
    c -= Pos(0, 0, height / 2) * Cylinder(bore / 2, height + 2)
    return c
