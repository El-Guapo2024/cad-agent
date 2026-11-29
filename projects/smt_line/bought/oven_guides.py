"""The oven belt's edge guides (v0.7, Juan 2026-11-29): four bent 1.5 mm stainless brackets, one at each edge of the
mesh at each end, between the drum and the hot box. Each is a short wall 2 outside the mesh's edge (the mesh is 220,
the walls 224 apart) that the belt rubs if it wanders, an arm out over the bearing rail and a leg down to a foot
screwed to the rail's top with T-nuts. Wire-mesh belts on plain drums are tracked this way, with side guides and
slightly crowned drums (Ashworth / Wire Belt installation notes); a wandering mesh rubs a stainless wall without harm.

They stay outside the hot box (cool), clear of the drums' shafts, the KP08 blocks and the frame's posts (x 70-90, 870-890),
and outside the board's path (42 outside a 140 board's edges; their tops are 3 over the pass line).

Frame: the oven belt's (x from the oven's entry end, y centred, z 0 at the pass line).
"""
from build123d import Box, Pos

SOURCE = "our design: side guides as used on wire-mesh conveyor belts; placed from the belt, drums and frame"
VENDOR = "1.5 mm stainless sheet, cut and bent"
VERIFIED = False
MATERIAL = "steel"
MASS_G = 400.0
MASS_SOURCE = "computed: four brackets, about 50 cm3 of 1.5 mm stainless at 7.9 g/cm3"

PARAMS = {"inner": 112.0, "t": 1.5, "top": 3.0, "arm_z": -8.0, "post_y": 198.5, "rail_z": -44.0, "foot_y": 212.0,
          "entry_x0": 36.0, "entry_x1": 68.0, "exit_x0": 892.0, "exit_x1": 926.0, "foot_l": 9.0}


def _guide(x0, x1, foot_x0, foot_x1, inner, t, top, arm_z, post_y, rail_z, foot_y):
    L, xm = x1 - x0, (x0 + x1) / 2
    g = Pos(xm, inner + t / 2, (top + arm_z) / 2) * Box(L, t, top - arm_z)                   # the wall
    g += Pos(xm, (inner + post_y + t) / 2, arm_z + t / 2) * Box(L, post_y + t - inner, t)    # the arm
    fx = (foot_x0 + foot_x1) / 2
    g += Pos(fx, post_y + t / 2, (arm_z + rail_z) / 2) * Box(foot_x1 - foot_x0, t, arm_z - rail_z)   # the leg
    g += Pos(fx, (post_y + foot_y) / 2, rail_z + t / 2) * Box(foot_x1 - foot_x0, foot_y - post_y, t)  # the foot
    return g


def build(inner, t, top, arm_z, post_y, rail_z, foot_y, entry_x0, entry_x1, exit_x0, exit_x1, foot_l):
    kw = dict(inner=inner, t=t, top=top, arm_z=arm_z, post_y=post_y, rail_z=rail_z, foot_y=foot_y)
    one = (_guide(entry_x0, entry_x1, entry_x1 - foot_l, entry_x1, **kw)       # entry: foot past the KP08 (to 57.5)
           + _guide(exit_x0, exit_x1, exit_x0, exit_x0 + foot_l, **kw))        # exit: foot before the KP08 (from 902.5)
    from build123d import Plane, mirror
    return one + mirror(one, Plane.XZ)
