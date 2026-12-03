"""The enclosure's outlet wall (toward the pick-and-place): a 3 mm aluminium panel cut by the supplier to the
conveyor's own section, so only the rails (with their belts) and a 6 mm board slot between them pass through. The
board slot is closed by the shutter while the laser fires. Frame: flat in x-z, its corner at the origin, x 0..w, y
0..t, z 0..h; x is the conveyor's across-the-line position + y0 (the panel's edge at -y0 in fab_laser's frame).
"""
from build123d import Box, Pos

SOURCE = "3 mm aluminium panel cut to a drawing (waterjet or laser by the framing supplier)"
VENDOR = None
VERIFIED = False
MATERIAL = "aluminium"

PARAMS = {"w": 404.0, "h": 796.1, "t": 3.0, "y0": 97.0,
          "notch_f": (2.0, 18.5), "notch_r": (151.4, 168.0), "notch_z": (134.0, 184.5), "slot_z": (178.5, 184.5)}


def _cut(y0, y1, z0, z1, off, t):
    return Pos((y0 + y1) / 2.0 + off, t / 2.0, (z0 + z1) / 2.0) * Box(y1 - y0, t + 2, z1 - z0)


def build(w, h, t, y0, notch_f, notch_r, notch_z, slot_z):
    p = Pos(w / 2.0, t / 2.0, h / 2.0) * Box(w, t, h)
    for a, b in (notch_f, notch_r):                     # the rails and their belts, 1 mm clear all round
        p -= _cut(a, b, notch_z[0], notch_z[1], y0, t)
    return p - _cut(notch_f[1], notch_r[0], slot_z[0], slot_z[1], y0, t)   # the board's slot between them
