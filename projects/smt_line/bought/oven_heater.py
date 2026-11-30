"""One infrared heater: a 230 V curved-face ceramic emitter of the standard 245 x 60 mm size, 650 W (v0.7: Ceramicx
FTE class; RS PRO 348-8942 is the 300 W one; Omega CRB00020 is a 120 V alternative). The oven runs on Juan's garage
240 V dryer outlet (2026-11-29), wired L1-L2; a 230 V emitter on 240 V gives about 9% more power (240/230 squared).

Power plan (a 4-wire NEMA 14-30 outlet, confirmed by Juan 2026-11-29; 14-30 means a 30 A circuit, breaker to confirm): six at 650 W are
3.9 kW at 230 V, about 4.25 kW / 17.7 A at 240 V, all at once. That is under the 24 A a 30 A circuit may carry
continuously (80%), leaving about 6 A for the belt motor and controller, which run on 120 V from L-N.

Drawn as its 60 x 245 face, 34 deep (the Ceramicx FTE's depth), with two 6 mm legs standing for the mounting clip,
which hold it to the liner. VERIFIED is False until the chosen emitter's datasheet is checked.

Frame: the face centred on x and y at z 0, the body behind it in +z (it is turned over for the bottom row).
"""
from build123d import Box, Pos

SOURCE = "245 x 60 x 34 ceramic emitter datasheets (Ceramicx FTE, RS PRO 348-8942); 650 W at 230 V to confirm on the chosen part"
VENDOR = "Ceramicx FTE class, 230 V 650 W (or RS PRO 348-8942, 300 W)"
VERIFIED = False
MATERIAL = "ceramic"
MASS_G = 300.0
MASS_SOURCE = "estimate for a 245 x 60 ceramic emitter (Ceramicx FTE class); not from a datasheet"
MAX_TEMP_C = 750.0
MAX_TEMP_SOURCE = ("Ceramicx FTE product page and data sheet (ceramicx.com, FTE 26W30): maximum permissible "
                   "operating temperature 750 C; the 1000 W rating runs at a mean face of 726 C")
MAX_TEMP_C = 750.0
MAX_TEMP_SOURCE = ("Ceramicx FTE product page and data sheet (ceramicx.com, FTE 26W30): maximum permissible "
                   "operating temperature 750 C; the 1000 W rating runs at a mean face of 726 C")

PARAMS = {"along": 60.0, "across": 245.0, "deep": 34.0, "clip": 6.0}


def build(along, across, deep, clip):
    h = Pos(0, 0, deep / 2) * Box(along, across, deep)
    for y in (-across / 2 + 20.0, across / 2 - 20.0):
        h += Pos(0, y, deep + clip / 2) * Box(20.0, 10.0, clip)
    return h
