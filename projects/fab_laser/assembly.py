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

2026-12-03: the enclosure, fume extraction and camera (see ENCLOSURE below). A 2020 frame with 3 mm aluminium walls
and roof (opaque to 355 and 1064 nm) standing on the bench round the machine; the whole front is a door with a
laser-safety window and an interlock switch in the laser's enable chain. The board is loaded by hand through the door
onto the conveyor's upstream end, inside. The outlet wall (toward the pick-and-place) is cut to the conveyor's own
section, and a shutter outside it drops over the board slot while the laser fires (gravity closes it, a small
actuator lifts it to let the board out). Its residual gaps round the rails are to be brush-sealed and checked with a
UV card before the laser is run: the light-tightness is a design intent here, not a measurement. Fumes: a slotted
suction bar behind the board, ducted out through the back wall to an extractor (outside the model: pre-filter,
HEPA and activated carbon, 180-200 m3/h class; FR4 fumes are hazardous). The camera looks down from under the arm,
beside the lens, at the board's left tooling hole and front edge.

To add later: air assist, the stop and pin lift that hold the board, the flip, hinges and the e-stop.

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

# ENCLOSURE: the panels' outside faces. The outlet wall stops short of the pick-and-place, which in this frame starts
# at x 86.1 (smt_line); the roof clears the Z motor's top by 40, so it follows the column if the lens changes.
EX0, EX1 = -440.0, 80.0
EY0, EY1 = -100.0, 310.0
EZ1 = COL_TOP + TOP_T + 40.0 + 40.0
PANEL_T, BAR = 3.0, 20.0
WINDOW = (-140.0, 40.0, 170.0, 430.0)   # the door's cut-out, x0 x1 z0 z1
FUME = (-200.0, 195.0, 210.0)           # the duct's axis x, the bar's axis y, both at z
CAM = (-95.0, 85.0)                     # the camera's axis, under the arm beside the lens
SHUT_Z, SHUT_TRAVEL = 177.0, 20.0       # the shutter's bottom when closed (over the board slot) and its lift

CLEARANCE = {}
ALLOW_CONTACT = {
    "back_beam|y_beam_l", "back_beam|y_beam_far",
    "front_beam|y_beam_l", "front_beam|y_beam_far", "back_beam|column",
    "column|rail", "block_upper|rail", "block_lower|rail", "block_upper|carriage", "block_lower|carriage",
    "arm|carriage", "arm|galvo", "galvo|lens", "arm|uv_source", "galvo|uv_source", "carriage|nut_block",
    "lead_nut|nut_block", "lead_nut|lead_screw", "lead_screw|screw_support", "back_beam|screw_support",
    "column|top_plate", "coupler|lead_screw", "coupler|stepper", "stepper|top_plate", "coupler|top_plate",
}

Z_MOVES = ("block_upper", "block_lower", "carriage", "arm", "galvo", "lens", "uv_source", "nut_block", "lead_nut",
           "camera_mount", "camera")
AXES = {"z": {"moves": Z_MOVES, "direction": (0, 0, 1), "travel": (-80.0, 100.0)},
        "shutter": {"moves": ("shutter", "shutter_rod"), "direction": (0, 0, 1), "travel": (0.0, SHUT_TRAVEL)}}

POSTS = ("post_fl", "post_fr", "post_rl", "post_rr")
RAILS = tuple(f"{lvl}_{side}" for lvl in ("bot", "top") for side in ("front", "rear", "left", "right"))
PANELS = ("door", "back_panel", "left_panel", "outlet_panel", "roof")
ALLOW_CONTACT |= {f"{a}|{b}" for a in POSTS + RAILS + PANELS for b in POSTS + RAILS + PANELS if a < b}
ALLOW_CONTACT |= {
    "door|window", "interlock|post_fr", "arm|camera_mount", "camera|camera_mount", "fume_bar|fume_duct",
    "shutter_guide_f|outlet_panel", "shutter_guide_r|outlet_panel", "shutter|shutter_rod",
    "shutter_actuator|shutter_rod", "actuator_bracket|outlet_panel", "actuator_bracket|shutter_actuator",
}

MECHANISM = {
    "rotating": {"lead_screw": {"axis": (0, 0, 1), "supports": ["screw_support", "coupler"]}},
    "axes": {"z": {"guides": [["block_upper", "rail"], ["block_lower", "rail"]], "drive": "lead_screw",
                   "actuator": "stepper"},
             "shutter": {"guides": [["shutter", "shutter_guide_f"], ["shutter", "shutter_guide_r"]],
                         "drive": "shutter_rod", "actuator": "shutter_actuator"}},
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

    out["camera_mount"] = Pos(CAM[0], CAM[1], ARM_Z) * p("camera_mount")
    out["camera"] = Pos(CAM[0], CAM[1], ARM_Z - 10.0) * b("camera")
    out.update(enclosure(p, b))
    return out


def enclosure(p, b):
    """The frame, the panels, the door's window and interlock, the fume bar and duct, the outlet shutter."""
    out = {}
    t, h = PANEL_T, EZ1 - PANEL_T                          # walls stand on the bench under the roof
    x0, x1, y0, y1 = EX0 + t, EX1 - t, EY0 + t, EY1 - t    # the frame's outside faces
    xs = {"l": x0 + BAR / 2.0, "r": x1 - BAR / 2.0}
    ys = {"f": y0 + BAR / 2.0, "r": y1 - BAR / 2.0}
    for k, x in xs.items():
        for j, y in ys.items():
            out[f"post_{j}{k}"] = Pos(x, y, h / 2.0) * b("extrusion_2020", length=h)
    along_x, along_y = x1 - x0 - 2 * BAR, y1 - y0 - 2 * BAR
    for lvl, z in (("bot", BAR / 2.0), ("top", h - BAR / 2.0)):
        for side, y in (("front", ys["f"]), ("rear", ys["r"])):
            out[f"{lvl}_{side}"] = Pos((x0 + x1) / 2.0, y, z) * Rot(0, 90, 0) * b("extrusion_2020", length=along_x)
        for side, x in (("left", xs["l"]), ("right", xs["r"])):
            out[f"{lvl}_{side}"] = Pos(x, (y0 + y1) / 2.0, z) * Rot(90, 0, 0) * b("extrusion_2020", length=along_y)
    w = EX1 - EX0
    wx0, wx1, wz0, wz1 = WINDOW
    out["door"] = Pos(EX0, EY0, 0) * b("panel", w=w, h=h, t=t, hole_x0=wx0 - EX0, hole_x1=wx1 - EX0,
                                       hole_z0=wz0, hole_z1=wz1)
    out["window"] = Pos((wx0 + wx1) / 2.0, y0, (wz0 + wz1) / 2.0) * b("uv_window", w=wx1 - wx0 + 30.0,
                                                                     h=wz1 - wz0 + 30.0)
    out["interlock"] = Pos(xs["r"] - BAR / 2.0 - 10.0, y0 + 1.0 + 7.5, 620.0) * b("interlock_switch")
    fx, fy, fz = FUME
    out["back_panel"] = Pos(EX0, y1, 0) * b("panel", w=w, h=h, t=t, round_d=51.0, round_x=fx - EX0, round_z=fz)
    out["left_panel"] = Pos(x0, y0, 0) * Rot(0, 0, 90) * b("panel", w=y1 - y0, h=h, t=t)
    out["outlet_panel"] = Pos(EX1, y0, 0) * Rot(0, 0, 90) * b("outlet_panel", w=y1 - y0, h=h, t=t, y0=-y0)
    out["roof"] = Pos(EX0, EY0, EZ1) * Rot(-90, 0, 0) * b("panel", w=w, h=EY1 - EY0, t=t)

    bar_x0, bar_x1 = fx + 25.0, 60.0                       # the bar from the duct's side to past the field's edge
    out["fume_bar"] = Pos((bar_x0 + bar_x1) / 2.0, fy, fz) * Rot(0, 90, 0) * b(
        "duct", length=bar_x1 - bar_x0, cap=1.0, slot_w=8.0, slot_l=bar_x1 - bar_x0 - 30.0)
    d0, d1 = fy - 25.0, EY1 + 20.0                         # the duct from behind the bar out through the back wall
    out["fume_duct"] = Pos(fx, (d0 + d1) / 2.0, fz) * Rot(90, 0, 0) * b(
        "duct", length=d1 - d0, cap=1.0, side_z=(d0 + d1) / 2.0 - fy, side_d=46.0)

    sx = EX1 + 1.5                                         # outside the outlet wall, in the guides' slots
    out["shutter"] = Pos(sx, 0, SHUT_Z) * p("shutter")
    out["shutter_guide_f"] = Pos(EX1, -20.0, SHUT_Z - 7.0) * p("shutter_guide", side=1)
    out["shutter_guide_r"] = Pos(EX1, 172.0, SHUT_Z - 7.0) * p("shutter_guide", side=-1)
    lug_top = SHUT_Z + 83.0 + 2.0
    out["shutter_rod"] = Pos(EX1 + 10.0, 85.0, lug_top) * b("actuator_rod")
    act_z = lug_top + 38.0
    out["shutter_actuator"] = Pos(EX1 + 10.0, 85.0, act_z) * b("linear_actuator")
    out["actuator_bracket"] = Pos(EX1, 70.0, act_z + 100.0) * p("actuator_bracket")
    return out
