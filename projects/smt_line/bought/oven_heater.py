"""One infrared heater: Omega CRB00020, a curved-face ceramic emitter, 120 V, 650 W, 60 x 245 mm face, up to 624 C
(https://zotsupply.com/Omega-CRB00020, about $65). It is the only 120 V emitter of the standard 245 x 60 size found
(2026-11-29). The 300 W versions TPR-class ovens use (Ceramicx FTE, RS PRO 348-8942) are 230 V only.

Six of them (three above the belt, three below) are 3.9 kW if all run at once, far over a 120 V / 15 A outlet's
1440 W continuous. The controller must share power between them, so heat-up is slower than TPR's 12 kW.

Drawn as its 60 x 245 face, 34 deep (the depth of the same-size Ceramicx FTE; Omega's own depth wasn't readable),
with two 6 mm legs standing for the mounting clip, which hold it to the liner. VERIFIED is False until the Omega
drawing is checked.

Frame: the face centred on x and y at z 0, the body behind it in +z (it is turned over for the bottom row).
"""
from build123d import Box, Pos

SOURCE = "Omega CRB00020 listing (zotsupply): 120 V, 650 W, 60 x 245 mm; depth taken from the Ceramicx FTE (245 x 60 x 34)"
VENDOR = "Omega (CRB00020)"
VERIFIED = False
MATERIAL = "ceramic"
MASS_G = 300.0
MASS_SOURCE = "estimate for a 245 x 60 ceramic emitter (Ceramicx FTE class); not from Omega"

PARAMS = {"along": 60.0, "across": 245.0, "deep": 34.0, "clip": 6.0}


def build(along, across, deep, clip):
    h = Pos(0, 0, deep / 2) * Box(along, across, deep)
    for y in (-across / 2 + 20.0, across / 2 - 20.0):
        h += Pos(0, y, deep + clip / 2) * Box(20.0, 10.0, clip)
    return h
