"""Machine 1, the fab machine, v1: the UV laser only (2026-11-26). It turns a blank (pre-plated via grid blanks to
start) into a board with its copper isolated, both sides; machine 2 (paste, place, reflow) takes the same carrier.

A fixed galvo laser over the board, the board still: LPKF's ProtoLaser layout, with the laser riding a motorised Z
column (the usual galvo marking-machine column) so any lens's working distance and any board thickness can be
focused. The source and the galvo head ride together (UV has no fibre delivery). Laser parts are PLACEHOLDERS
(bought/*.py say so) until the laser is chosen: their working distance sets the Z height.

2026-12-02: the board comes in on the line's own conveyor module (projects/mini_conveyor, linked as `conveyor`), the
bare 150 x 140 board on its edges at the line's height (180.08 over the bench, smt_line's LINE_Z), and leaves on it
for the pick-and-place. It replaced the fixed nest, the 170 carrier and its two pins (parts/nest.py and
parts/carrier.py are kept, unused). The column and everything on it are raised by LIFT to keep the same working
distance over the higher board. The UV source (and the base beam under it) is turned to the upstream side (-x), and
the base ends at the conveyor's entry legs, so the conveyor runs on out of the +x side into the pick-and-place.

To add later: the enclosure (laser class 4 open beam: interlocked, 355 nm-blocking windows), fume extraction and
air assist, the camera that finds the board's holes, the flip frame.

Frame: z up from the bench, x along the line (+x to the pick-and-place), the laser's field centred on the board
(x 0, y 85).
"""
from build123d import Pos, Rot

from cad_agent.state import build_part, bought_solid

SLUG = "fab_laser"

BOARD_Y = 85.0                # the board's centre across the line: the laser's field centre
PASS_Z = 180.08               # the conveyor's belts: the board's bottom (mini_conveyor Z0, smt_line LINE_Z)
BOARD_T, BOARD_W = 1.6, 140.0
BOARD_TOP = PASS_Z + BOARD_T
LIFT = BOARD_TOP - 57.6       # how far above the old nest's board (top at 57.6) everything on the column now rides
LANE = 143.9                  # the conveyor's rails' inner faces apart
SUBASSEMBLIES = {"conveyor": {"project": "mini_conveyor", "at": [0.0, BOARD_Y - LANE / 2.0, 0.0], "turn": [0, 0, 0]}}
SIDE_X = -150.0               # the base's near side beam: outside the conveyor's entry legs (x -105, 2020). There is no
                              # beam on the exit side: the conveyor runs on out of the machine into the pick-and-place
WD = 185.0                    # lens bottom to the board: PLACEHOLDER, the chosen lens's working distance
LENS_L, ARM_T = 45.0, 12.0
COL_Y = 250.0                 # the column's axis; its front face at y 230
COL_TOP = 580.0 + LIFT
TOP_T = 15.0                  # the top plate: thick enough that the motor shaft (20) and the screw end (11) meet in the coupler
SCREW_TOP = 574.0 + LIFT
SCREW_X = 45.0
FAR_X = -330.0                # the far base beam, under the UV source: upstream (-x), away from the pick-and-place
RAIL_FACE = COL_Y - 20.0
BLOCK_FACE = RAIL_FACE - 13.0
CAR_T, CAR_H = 10.0, 140.0
ZC = BOARD_TOP + WD + LENS_L - ARM_T + CAR_H / 2.0   # the carriage centre that puts the lens bottom WD over the board
ARM_Z = ZC - CAR_H / 2.0      # the arm's bottom, level with the carriage's

CLEARANCE = {}
ALLOW_CONTACT = {
    "back_beam|y_beam_l", "back_beam|y_beam_far",
    "front_beam|y_beam_l", "front_beam|y_beam_far", "back_beam|column",
    "column|rail", "block_upper|rail", "block_lower|rail", "block_upper|carriage", "block_lower|carriage",
    "arm|carriage", "arm|galvo", "galvo|lens", "arm|uv_source", "galvo|uv_source", "carriage|nut_block",
    "lead_nut|nut_block", "lead_nut|lead_screw", "lead_screw|screw_support", "back_beam|screw_support",
    "column|top_plate", "coupler|lead_screw", "coupler|stepper", "stepper|top_plate", "coupler|top_plate",
}

Z_MOVES = ("block_upper", "block_lower", "carriage", "arm", "galvo", "lens", "uv_source", "nut_block", "lead_nut")
AXES = {"z": {"moves": Z_MOVES, "direction": (0, 0, 1), "travel": (-80.0, 100.0)}}

MECHANISM = {
    "rotating": {"lead_screw": {"axis": (0, 0, 1), "supports": ["screw_support", "coupler"]}},
    "axes": {"z": {"guides": [["block_upper", "rail"], ["block_lower", "rail"]], "drive": "lead_screw",
                   "actuator": "stepper"}},
}


def parts():
    p = lambda n, **o: build_part(SLUG, n, o or None)[0]
    b = lambda n, **o: bought_solid(SLUG, n, **o)
    up = Rot(90, 0, 0)                                    # a part drawn along y, stood up along z (its +z to -y)
    out = {}
    out["y_beam_l"] = Pos(SIDE_X, 130.0, 20.0) * up * b("extrusion_4040", length=300.0)
    # the base runs out under the source (about 9 kg at x ~225) so the machine cannot tip over to the right
    out["y_beam_far"] = Pos(FAR_X, 130.0, 20.0) * up * b("extrusion_4040", length=300.0)
    x0, x1 = FAR_X - 20.0, SIDE_X + 20.0                  # the front beam ties the far and near side beams
    out["front_beam"] = Pos((x0 + x1) / 2.0, -40.0, 20.0) * Rot(0, 90, 0) * b("extrusion_4040", length=x1 - x0)
    out["back_beam"] = Pos((x0 + 20.0) / 2.0, COL_Y, 60.0) * Rot(0, 90, 0) * b("extrusion_4040", length=20.0 - x0)  # to the column
    out["column"] = Pos(0, COL_Y, (80.0 + COL_TOP) / 2.0) * b("extrusion_4040", length=COL_TOP - 80.0)


    out["rail"] = Pos(0, RAIL_FACE, 320.0 + LIFT) * up * b("guide_rail", length=400.0)
    for k, dz in (("block_upper", 40.0), ("block_lower", -40.0)):
        out[k] = Pos(0, RAIL_FACE, ZC + dz) * up * b("guide_block")
    out["carriage"] = Pos(0, BLOCK_FACE, ZC) * p("carriage", h=CAR_H, t=CAR_T)
    arm_y = BLOCK_FACE - CAR_T
    out["arm"] = Pos(0, arm_y, ARM_Z) * p("arm", t=ARM_T, lens_y=arm_y - BOARD_Y, x0=-410.0, x1=70.0)
    top = ARM_Z + ARM_T
    out["galvo"] = Pos(0, BOARD_Y, top) * b("galvo_head")
    out["lens"] = Pos(0, BOARD_Y, top) * b("f_theta_lens", length=LENS_L)
    out["uv_source"] = Pos(-55.0, BOARD_Y, top) * Rot(0, 0, 180) * b("uv_source")    # its beam end toward +x, the galvo

    out["nut_block"] = Pos(SCREW_X, BLOCK_FACE, ZC) * p("nut_block", bore_y=COL_Y - BLOCK_FACE)
    out["lead_nut"] = Pos(SCREW_X, COL_Y, ZC - 20.0) * up * b("lead_nut")
    out["screw_support"] = Pos(SCREW_X, COL_Y, 80.0) * p("screw_support")
    out["lead_screw"] = Pos(SCREW_X, COL_Y, (85.0 + SCREW_TOP) / 2.0) * up * b("lead_screw", length=SCREW_TOP - 85.0)
    out["top_plate"] = Pos(0, COL_Y, COL_TOP) * p("top_plate", t=TOP_T)
    out["coupler"] = Pos(SCREW_X, COL_Y, SCREW_TOP - 11.0) * up * b("coupler")
    out["stepper"] = Pos(SCREW_X, COL_Y, COL_TOP + TOP_T) * Rot(-90, 0, 0) * b("stepper")
    return out
