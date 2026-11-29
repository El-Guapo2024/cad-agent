"""The oven's entry bridge (v0.7, Juan 2026-11-29): a 1 mm stainless plate, bent, that carries a board from the
conveyor's belt ends over the entry drum's curve to where the mesh comes up to the pass line.

Why: the mesh only reaches the pass line on top of the 50 mm drum, 37 past the conveyor's belt ends (x 649 in the
line). A board shorter than about 80 would tip into that gap. A nose roller can't go there: there are only 8 mm
before the drum, and a balanced-weave mesh can't wrap a small roller. A fixed transfer plate ("dead plate") is the
usual answer between two conveyors.

- the deck: 230 across (just past the 220 mesh), from 1 to 17 along the oven (x 657-673 in the line, 1.05 past the
  conveyor's guide ends), its top 0.5 under the pass line so a board's front edge can't stub on it. Under its far
  edge the real belt, wrapped on the drum (axis 29 down, 29 to the belt's outside), is at -3.1: 1.6 clear. (The
  model draws the wrap as a chord, lower than the real arc, so the kernel sees more.);
- two legs down at y +-115, outside the mesh (+-110) and the drum (220 long);
- two feet out to the KP08 pillow blocks' tops (-16), held under the blocks' screws (longer screws through the feet).

With it, a board is unsupported for 8 at the conveyor's end and 7 before the drum's top, and a board of 45 or
longer is always pushed by the conveyor or pulled by the mesh. Smaller boards ride on a carrier.

Frame: the oven belt's (x from the oven's entry end, y centred, z 0 at the pass line).
"""
from build123d import Box, Pos

SOURCE = "our design: a dead plate, the usual transfer between two conveyors; sized from the belt and drum (oven_belt)"
VENDOR = "1 mm stainless sheet, cut and bent (sheet-metal shop or a hand brake)"
VERIFIED = False
MATERIAL = "steel"
MASS_G = 120.0
MASS_SOURCE = "computed: about 15 cm3 of 1 mm stainless sheet at 7.9 g/cm3"

PARAMS = {"x0": 1.0, "x1": 17.0, "half": 115.0, "t": 1.0, "drop": 0.5, "foot_z": -16.0, "foot_x0": 2.6,
          "foot_y": 208.5}


def build(x0, x1, half, t, drop, foot_z, foot_x0, foot_y):
    L, xm = x1 - x0, (x0 + x1) / 2
    top = -drop
    b = Pos(xm, 0, top - t / 2) * Box(L, 2 * half + 2 * t, t)                        # the deck
    for s in (-1, 1):
        b += Pos(xm, s * (half + t / 2), (top + foot_z) / 2) * Box(L, t, top - foot_z)  # the legs
        fl = foot_y - half
        b += Pos((foot_x0 + x1) / 2, s * (half + fl / 2), foot_z + t / 2) * Box(x1 - foot_x0, fl, t)   # the feet
    return b
