"""The exit cooling fan: an 80 x 80 x 25 mm 120 V AC axial fan, hung under the fan plate (parts/oven_fan_plate.py)
behind the hot box's exit, blowing straight down on the board as it leaves the tunnel. [[profile]]'s cooling step
(cool_h_w_m2k = 25) stands for this fan: a jet of a few m/s on a board about 100 mm below it gives a film
coefficient of 20-40 W/m2K. Test 8 on the heat-test rig is where that number gets measured.

It runs on 120 V from L-N, with the belt motor and the controller (bought/oven_heater.py's power plan), switched by
the controller so it only blows once the board is out. Pelonis PM8025HA1BAT-L class: 120 V AC, ball bearing, rated
-20 to +85 C. Its intake sits 11 mm behind the box's end wall (63 C at most by [[wall_heat]]) and about 76 mm above
the exit slot's lip (141 C by its FEA), so it draws bench air, not the tunnel's.

Frame: centred on x and y, its top face (on the plate) at z 0, the fan below it in -z, blowing down.
"""
from build123d import Box, Cylinder, Pos

SOURCE = ("Pelonis PM8025HA1BAT-L product page (catalog.pelonistechnologies.com): 80 x 80 x 25 mm, 120 V AC, "
          "14-19 CFM, -20 to +85 C; 71.5 mm hole pitch is the 80 mm fan standard")
VENDOR = "Pelonis PM8025HA1BAT-L (or any 80 x 80 x 25 mm 120 V AC axial fan rated to 70 C or more)"
VERIFIED = False
MATERIAL = "pbt"
MASS_G = 90.0
MASS_SOURCE = "estimate for an 80 x 80 x 25 mm AC fan (typically 80-120 g); not from the datasheet"
MAX_TEMP_C = 85.0
MAX_TEMP_SOURCE = "Pelonis PM8025HA1BAT-L product page: operating temperature -20 to +85 C"

PARAMS = {"size": 80.0, "deep": 25.0, "bore": 76.0, "pitch": 71.5, "hole": 4.3}


def build(size, deep, bore, pitch, hole):
    f = Pos(0, 0, -deep / 2) * Box(size, size, deep)
    f -= Pos(0, 0, -deep / 2) * Cylinder(bore / 2, deep + 2)
    f += Pos(0, 0, -deep / 2) * Cylinder(bore / 2 - 18.0, deep)          # the hub and motor
    for x in (-pitch / 2, pitch / 2):
        for y in (-pitch / 2, pitch / 2):
            f -= Pos(x, y, -deep / 2) * Cylinder(hole / 2, deep + 2)
    return f
