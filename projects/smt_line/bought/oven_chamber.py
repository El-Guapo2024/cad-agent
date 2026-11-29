"""The oven's hot box: a 1 mm aluminised-steel liner inside ceramic-fibre board, cut to size. It isn't a catalogue part:
the board is bought in sheets and cut, and the liner is bent from sheet (a sheet-metal shop, or by hand on a brake).
Our own design (Juan, 2026-11-29), sized after TPR's tabletop oven (bought/reflow_oven.py, from its catalog):

- inside, 260 wide: TPR's 220 mesh plus 20 each side for the belt to wander;
- inside, from 60 below the belt to 70 above it: TPR's heaters sit 30 above and 20 below the belt; a 245 x 60
  ceramic emitter is 34 deep (Ceramicx FTE / RS 348-8942 datasheets); plus 6 for its brackets;
- outside, 808 long: TPR's hood runs 125 past its heating zone at each end, and ours does the same around 3 zones of
  TPR's 186 (558);
- board 40 thick on the sides, ends and top, 60 underneath: ceramic-fibre board at about 0.07-0.08 W/m K keeps its
  outside near 60 C with 250 C inside at about 40-50 mm (one-dimensional estimate; check with a datasheet);
- both end walls slotted the liner's full width, from 12 below the belt to 30 above it (TPR's tunnel: parts up to
  10 above the mesh, its top heaters 30 above).

VERIFIED is False: nobody has built one. Thermal performance (6 x 650 W, about 4.25 kW on the 240 V dryer outlet) is
untested.

Frame: x along the oven from the box's entry face (0) to its exit face (length); y centred; z 0 at the belt's top
(the pass line), so its bottom is at -below - floor.
"""
from build123d import Box, Pos

SOURCE = ("our design: liner and board cut to size; sizes after TPR USTR-1210-NETIII's catalog (heater spacing, mesh, "
          "hood margin), 245 x 60 x 34 emitter datasheets, and a conduction estimate for the board")
VENDOR = "ceramic-fibre board (e.g. 1260 C grade, 25 mm sheets doubled) and 1 mm aluminised steel sheet, cut and bent"
VERIFIED = False
MATERIAL = "steel"

PARAMS = {"length": 808.0, "width": 260.0, "below": 60.0, "above": 70.0, "wall": 40.0, "floor": 60.0,
          "slot_below": 12.0, "slot_above": 30.0}


def build(length, width, below, above, wall, floor, slot_below, slot_above):
    W = width + 2 * wall
    z0, z1 = -below - floor, above + wall
    box = Pos(length / 2, 0, (z0 + z1) / 2) * Box(length, W, z1 - z0)
    box -= Pos(length / 2, 0, (above - below) / 2) * Box(length - 2 * wall, width, above + below)   # the cavity
    box -= Pos(length / 2, 0, (slot_above - slot_below) / 2) * Box(length + 2, width, slot_above + slot_below)
    return box
