"""Oven heat test (phase 1 of the smt_line oven, Juan 2026-11-29): one zone of the full oven's hot box, built first
to prove the heat before buying the rest.

It is a slice of smt_line's v0.7 hot box with the same cross-section: the same oven_chamber module (260 inside, 60
below and 70 above the pass line, 40 board walls, 60 floor, the same end slots) cut to one zone, 266 inside (TPR's
186 zone plus 40 each side). The same 230 V 650 W emitters sit at the full oven's heights, 30 above and 20 below the
pass line, and a board sits on a mesh rack where the belt would carry it. So what it measures carries over: how fast
one zone heats, how much power it holds at reflow temperature, the outside wall temperature, and whether a board
follows a lead-free profile.

  rig_frame    two 2040 rails on the bench, as in the full oven, and two 2020 crosses.
  box_body     the hot box below the lid: liner and ceramic-fibre board, slots at both ends (plug them with board
               offcut for a closed-box test, open for the tunnel's losses).
  box_lid      the top board and liner, lifted off to load a board; the top heater hangs from it.
  heater_*     one top (on the lid), one bottom, wired in parallel on 240 V (L1-L2): 1.3 kW, about 5.7 A at 240 V.
  rack         mesh on rod legs; its top is the pass line.
  board        a 150 x 140 test board.
  control_box  space for a bought, ready-made 240 V controller box (the electronics are bought pre-made).

Frame: x along the rails from their end (0); y centred; z 0 on the bench. The pass line is 160 up.
"""
from build123d import Box, Compound, Part, Pos, Rot

from cad_agent.state import bought_solid, build_part

SLUG = "oven_heat_test"

PASS_Z = 160.0                      # the pass line above the bench: 2040 (40) + floor (60) + 60 below the belt
BOX_L = 346.0                       # one zone: 186 + 40 each side inside, + 40 walls
BOX_X = 27.0                        # centred on the 400 rails
MID_X = BOX_X + BOX_L / 2           # the zone's centre: both heaters, the rack and the board
ABOVE = 70.0                        # the cavity's top above the pass line: where the lid comes off

ALLOW_CONTACT = {
    "box_body|rig_frame",           # the box sits on the 2040 rails
    "box_body|box_lid",             # the lid rests on the walls
    "box_lid|heater_top",           # the top heater's clips on the lid's liner
    "box_body|heater_bottom",       # the bottom heater's clips on the floor's liner
    "box_body|rack",                # the rack's legs on the floor
    "board|rack",                   # the board on the mesh
}

# the lid lifts straight up with the top heater hanging from it, 150 to load a board (by hand; its wires have slack)
AXES = {"lid": {"moves": ("box_lid", "heater_top"), "direction": (0, 0, 1), "travel": (0.0, 150.0)}}
POSES = {"open": {"lid": 150.0}}

MECHANISM = {"axes": {"lid": {"manual": "lifted straight up by hand and set back on the walls, which locate it"}},
             "static": {"rig_frame": "a frame", "box_body": "a box",
                        "heater_bottom": "a heater", "rack": "a rack", "board": "a board", "control_box": "a box"}}


def rig_frame():
    """A compound of its members, not fused, so [[frame]] sees each extrusion as a member."""
    p = lambda n, **o: build_part(SLUG, n, o or None)[0]
    f = []
    for y in (-150.0, 150.0):
        f.append(Pos(0, y, 20.0) * p("rig_rail"))
    for x in (10.0, 390.0):
        f.append(Pos(x, -140.0, 10.0) * Rot(0, 0, 90) * p("rig_cross"))
    return Compound(children=f)


def parts():
    b = lambda n, **o: bought_solid(SLUG, n, **o)
    box = Pos(BOX_X, 0, PASS_Z) * b("oven_chamber", length=BOX_L)
    top = Pos(BOX_X + BOX_L / 2, 0, PASS_Z + ABOVE + 100.0) * Box(BOX_L + 10, 400.0, 200.0)
    return {
        "rig_frame": rig_frame(),
        "box_body": box - top,
        "box_lid": box & top,
        "heater_top": Pos(MID_X, 0, PASS_Z + 30.0) * b("oven_heater"),
        "heater_bottom": Pos(MID_X, 0, PASS_Z - 20.0) * Rot(180, 0, 0) * b("oven_heater"),
        "rack": Pos(MID_X, 0, PASS_Z) * b("test_rack"),
        "board": Pos(MID_X - 75.0, -70.0, PASS_Z) * b("board"),
        "control_box": Pos(620.0, 0, 0) * b("control_box"),
    }
