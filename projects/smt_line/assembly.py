"""The SMT line, v0 (2026-11-27): modules that dock along one board path, every one borrowed.

    [fab laser on its conveyor]  --SMEMA gap-->  [pick-and-place + its conveyor]  --SMEMA gap-->  [conveyor reflow oven]
                                                                                                    boards flow +x
  laser/*       machine 1, our own UV laser (projects/fab_laser, a sub-assembly, 2026-12-01): it isolates a blank's
                copper, both sides. 2026-12-02: it stands over the line's own conveyor module (mini_conveyor), whose
                belts run the bare board in at the line's height and hand it on to the pick-and-place's, docked in
                its lane, the rail ends 0.1 from the guide plates and the belts 9.2 apart (SMEMA: at most 9.5). The
                board is flipped by hand between its two sides. It is fab_laser as that project draws it, read where
                it lives (subassembly.py).

  pnp_v4        the LumenPnP v4 (Opulo, CERN-OHL-W v2), its own CAD, read by tools/fcstd_read.py.
  pnp_conveyor  the PCB conveyor of Deltaprintr's Rapid Star (CC BY-NC-SA 4.0, used with Deltaprintr's
                permission), both rails as drawn: each a 2020 x 640 extrusion carrying a 4 mm flat belt driven
                by an N20 gear motor, with a guide, hoods, a servo gripper and a board-stop switch (and on the
                front rail, a stop solenoid). Moved only: the rails span the LumenPnP's lower side extrusions
                (600 apart) on rail_blocks, the front guide where Opulo's own prototype had its front wall, the
                back one 143.9 behind it, and the belts end 8.0 short of the oven's end roller. The guide plates
                are cut 2.2 shorter at the oven end, with Deltaprintr's permission. Opulo's 2021
                prototype was here until v0.3; it never had its drive drawn.
  rail_blocks   four bought 20 x 20 x 23 blocks, one under each rail end on a side extrusion. Rapid Star rests its
                rails straight on its own side extrusions, 640 apart; the LumenPnP's are 600 apart, which puts the
                guide's low lobe (it carries the lower pulleys, 21.6 below the rail) on the right one. The blocks
                lift it 1.4 clear without changing the guide.
  oven_*        our own conveyor reflow oven (v0.6, Juan 2026-11-29), to prototype ourselves: a 2020/2040 aluminium
                frame (oven_frame, parts/oven_*.py), a ceramic-fibre hot box with a steel liner (oven_chamber),
                six 230 V 650 W ceramic emitters on 240 V (oven_heaters) and a stainless mesh belt on drums (oven_belt).
                Its sizes follow TPR's tabletop oven (bought/reflow_oven.py, from its catalog): 3 zones at its
                186 pitch, heaters 30 above and 20 below the belt, a 220 mesh, the hot box 125 past the heaters.
                v0.7 moves the heaters to 240 V (the garage dryer outlet). TPR's oven itself (v0.4) and a shrunk copy of it (v0.5) came before; the NeoDen IN6 before that.
  board_*       a board on the conveyor's belts, and one in the oven.

SMEMA 1.2 sets how modules hand a board over: the front rail fixed (here, the conveyor's front rail),
boards edge-carried, the gap between modules at most 9.5 mm. Its floor height (940-965) is for
floor-standing machines. On a bench, the LumenPnP stands on its own feet as Opulo built it, which puts its board
180.1 above the bench (LINE_Z). The oven's belt is set to that.

Frame: the bench top at z 0; x and y are the pick-and-place's own (x across it, y front to back), so its
parts read the same numbers as in Opulo's CAD.

"LumenPnP is (c) by Opulo. This notice must be included in any distributions of this project or derivative works."
Rapid Star conveyor by Deltaprintr (deltaprintr.com), CC BY-NC-SA 4.0. Deltaprintr and Rapid Star are trademarks of
Deltaprinter Inc.
"""
from build123d import Compound, Part, Pos, Rot

from cad_agent.state import bought_solid, build_part

SLUG = "smt_line"

BELT_Z = 80.067436      # the conveyor belts' top in the pick-and-place frame, as borrow.py prints it
FOOT_Z = -100.011092377    # the bottoms of the LumenPnP's front leg extensions, from their faces (the back ones are 0.11 higher)
PNP_Z = -FOOT_Z                          # the pick-and-place stands on the bench
LINE_Z = PNP_Z + BELT_Z                  # 180.08: board bottom above the bench, and the oven's pass line
OVEN_X = 656.0                           # the oven frame's entry end; its belt's outer wrap is 1 in from it, 1.05 past the guides
ZONES_X = (294.0, 480.0, 666.0)          # heater centres along the oven: TPR's 186 pitch, centred in the hot box
FAN_X = 935.0                            # the exit fan's centre along the oven: its 80 mm frame 895-975, behind the box's end at 884
BOX_X = 76.0                             # the hot box's entry face along the oven (808 long, to 884)

GUIDE_END_X = 655.95    # the guides' far end, cut short there (borrow.py RS_GUIDE_END_X): 1.05 from the oven's belt
BELT_END_X = 649.0      # the belts' far end (borrow.py RS_BELT_END_X): 8.0 from the roller, inside SMEMA's 9.5
SMEMA_GAP = 9.5         # SMEMA 1.2: the most a board may jump between modules
PNP_GUIDE_X0 = -26.11     # the pick-and-place conveyor's guide plates start here (its STEP); its belts at -17.0
LASER_CONV_END = 125.0    # fab_laser's conveyor (mini_conveyor) rails and belts end here, in the laser's frame
LASER_LANE_Y = 13.05      # and its front rail's inner face here (fab_laser BOARD_Y - LANE / 2)
DOCK = 0.1                # the laser conveyor's rail ends to the guide plates: the belts are then 9.2 apart, inside 9.5
PNP_MOTOR_X = 641.8     # the LumenPnP's right Y motor sticks out to here, 194-265 above the bench
LANE_Y = (270.6, 414.5) # between the two guides
LANE_MID = sum(LANE_Y) / 2
SUBASSEMBLIES = {"laser": {"project": "fab_laser",
                           "at": [PNP_GUIDE_X0 - DOCK - LASER_CONV_END, LANE_Y[0] - LASER_LANE_Y, 0.0],
                           "turn": [0.0, 0.0, 0.0]}}
RAILS_Y = (LANE_Y[0] - 11.5, LANE_Y[1] + 11.5)   # each 2020 rail's middle: 1.5 to 21.5 outside its guide's face
EXTRUSIONS_X = (9.9363, 590.0685)  # the LumenPnP's lower side extrusions' middles, from their faces (borrow.py notes)
EXTRUSION_TOP = 40.0674           # the higher (left) one's top, as borrow.py measures it; the right one's is 0.063 lower
RS_LIFT = 23.0                    # borrow.py RS_LIFT. The blocks are drawn 1 um short, their tops on the rails, so the
                                  # two CADs' rounding (tenths of a um) doesn't read as overlap

CLEARANCE = {}
ALLOW_CONTACT = {
    "pnp_v4|rail_blocks",       # the blocks stand on the side extrusions
    "pnp_conveyor|rail_blocks", # the rails stand on the blocks
    "board_pnp|pnp_conveyor",   # on the belts
    "board_oven|oven_belt",     # on the belt
    "oven_chamber|oven_frame",  # the hot box sits on the 2040 rails
    "oven_belt|oven_frame",     # pillow blocks on the outer rails; idler shafts into the 2040 rails
    "oven_chamber|oven_heaters",# the heaters' clips on the liner
    "oven_belt|oven_chamber",   # the support rods rest in notches on the lower zone baffles
    "oven_chamber|oven_exhaust",# the duct collars' flanges on the roof
    "oven_frame|oven_guides",   # the edge guides' feet on the bearing rails
    "oven_belt|oven_takeup_idler",  # the belt's return run wraps the take-up idler
    "oven_frame|oven_takeup_idler", # its shaft's ends on the 2040 rails' inner faces
    "oven_frame|oven_takeup_front", # the take-up plates screwed to the 2040 rails
    "oven_frame|oven_takeup_back",
    "oven_fan_plate|oven_frame",# the fan plate on the top rails, by T-nuts
    "oven_fan|oven_fan_plate",  # the fan screwed under it
    "oven_belt|oven_bridge",    # the entry bridge's feet under the entry drum's pillow blocks' screws
}

# the belt's take-up: the exit idler set up or down in its slotted plates, 8 mm of travel, drawn at mid travel
AXES = {"takeup": {"moves": ("oven_takeup_idler",), "direction": (0, 0, -1), "travel": (-4.0, 4.0),
                   "flexes": ("oven_belt",)}}      # the mesh follows the idler (drawn at mid travel)

MECHANISM = {"axes": {"takeup": {"manual": "set by two M5 jack screws in the take-up plates, clamped by nuts on the shaft"}},
             "rotating": {"oven_takeup_idler": {"axis": (0, 1, 0), "supports": ["oven_takeup_front", "oven_takeup_back"]}},
             "static": {"pnp_v4": "a whole machine, its own CAD; its axes are Opulo's",
                        "pnp_conveyor": "Rapid Star's belts, driven by their N20s; drawn still",
                        "oven_frame": "a frame", "oven_chamber": "a box", "oven_heaters": "heaters", "oven_exhaust": "duct collars", "oven_bridge": "a fixed plate", "oven_fan_plate": "a plate", "oven_fan": "a fan, its blades drawn still", "oven_takeup_front": "a plate", "oven_takeup_back": "a plate", "oven_guides": "fixed guides", "oven_belt": "the oven belt, driven by its NEMA 17; drawn still",
                        "rail_blocks": "blocks"}}


def oven_frame():
    """The oven's extrusion frame, in its own frame: x from its entry end, y centred on the belt, z from the bench.
    A compound of its members, not fused, so [[frame]] sees each extrusion as a member."""
    p = lambda n, **o: build_part(SLUG, n, o or None)[0]
    f = []
    for y in (-182.0, 182.0):
        f.append(Pos(0, y, 10.0) * p("oven_rail"))                      # on the bench
        f.append(Pos(0, y, 301.0) * p("oven_rail"))                     # on the posts (291 to 311)
        f.append(Pos(0, y + (20.0 if y > 0 else -20.0), LINE_Z - 54.001) * p("oven_rail"))   # bearing rails, on the posts' outsides (1 um low, as the rail blocks)
        f.append(Pos(0, y * 150.0 / 182.0, 40.08) * p("oven_support"))  # 2040 under the hot box, its top at 60.08 (the box's bottom)
        for x in (80.0, 880.0):
            f.append(Pos(x, y, 20.0) * Rot(0, -90, 0) * p("oven_post"))  # 20 to 291
    for x in (80.0, 880.0):
        for z in (10.0, 301.0):
            f.append(Pos(x, -172.0, z) * Rot(0, 0, 90) * p("oven_cross"))
    return Compound(children=f)


def takeup_plate(s):
    """A belt take-up plate on a 2040 rail's inner face (y +-140) at the exit idler, in the oven frame; its slot's
    centre is 6 above the plate's centre, at the idler's mid travel."""
    p = build_part(SLUG, "oven_takeup")[0]
    return Pos(905.0, s * 140.0, LINE_Z - 140.0) * Rot(0, 0, 0 if s < 0 else 180) * p


def parts():
    b = lambda n, **o: bought_solid(SLUG, n, **o)
    up = Pos(0, 0, PNP_Z)
    return {
        "pnp_v4": up * b("pnp_v4"),
        "pnp_conveyor": up * b("pnp_conveyor"),
        "rail_blocks": sum((Pos(x, y, PNP_Z + EXTRUSION_TOP + RS_LIFT) * b("riser", length=20.0, depth=20.0, height=RS_LIFT - 0.001)
                            for x in EXTRUSIONS_X for y in RAILS_Y), start=Part()),
        "board_pnp": Pos(230.0, LANE_Y[0] + 2.0, LINE_Z) * b("board"),
        "oven_frame": Pos(OVEN_X, LANE_MID, 0) * oven_frame(),
        "oven_chamber": Pos(OVEN_X + BOX_X, LANE_MID, LINE_Z) * b("oven_chamber", floor=LINE_Z - 120.08, baffles=2, baffle_bottom=10.0, vent_d=50.0),
        "oven_exhaust": sum((Pos(OVEN_X + BOX_X + x, LANE_MID, LINE_Z + 110.0) * b("oven_exhaust") for x in (120.0, 688.0)),
                            start=Part()),
        # a Compound, not a sum, so each emitter keeps its bought tag and the bank is rated as one (bodies._members)
        "oven_heaters": Compound(children=[Pos(OVEN_X + x, LANE_MID, LINE_Z + 30.0) * b("oven_heater") for x in ZONES_X]
                                 + [Pos(OVEN_X + x, LANE_MID, LINE_Z - 20.0) * Rot(180, 0, 0) * b("oven_heater")
                                    for x in ZONES_X]),
        "oven_belt": Pos(OVEN_X, LANE_MID, LINE_Z) * b("oven_belt", exit_idler=0),
        # the exit fan over the board as it leaves: its plate on the top rails (291-311), the fan under it, 11 behind
        # the box's end wall (884) and about 100 above the board
        "oven_fan_plate": Pos(OVEN_X + FAN_X, LANE_MID, 311.0) * build_part(SLUG, "oven_fan_plate")[0],
        "oven_fan": Pos(OVEN_X + FAN_X, LANE_MID, 311.0) * b("oven_fan"),
        "oven_takeup_front": Pos(OVEN_X, LANE_MID, 0) * takeup_plate(-1.0),
        "oven_takeup_back": Pos(OVEN_X, LANE_MID, 0) * takeup_plate(1.0),
        "oven_takeup_idler": Pos(OVEN_X + 905.0, LANE_MID, LINE_Z - 133.99) * b("oven_idler"),  # mid travel, 0.01 off the mesh
        "oven_bridge": Pos(OVEN_X, LANE_MID, LINE_Z) * b("oven_bridge"),
        "oven_guides": Pos(OVEN_X, LANE_MID, LINE_Z) * b("oven_guides"),
        "board_oven": Pos(OVEN_X + 300.0, LANE_MID - 70.0, LINE_Z) * b("board"),
    }
