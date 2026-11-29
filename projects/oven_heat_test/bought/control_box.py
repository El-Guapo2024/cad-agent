"""The control box: a steel electrical enclosure (about 300 x 200 x 150) with, inside, on a DIN rail:

- a 2-pole 10 A breaker on L1 and L2 (both legs are live on 240 V), fed by a 4 ft NEMA 14-30P dryer cord;
- a 2-pole contactor (120 V coil) that only closes while the e-stop is out and the over-temperature limit is OK;
- a solid-state relay (zero-cross, 25 A, rated 480 VAC) on its heatsink, switching L1 to both heaters in parallel;
- a PID controller with a K thermocouple (zone air), and a separate limit controller with its own thermocouple on
  the liner that drops the contactor above its set point and needs a hand reset;
- a 1 A fuse on L1-N for the 120 V controls; ground to the box, the frame, the liner and the lid.

The e-stop (red mushroom) and the main switch are on its lid. Drawn as its outline with the heatsink fins and the
e-stop. VERIFIED is False: the enclosure and its parts aren't chosen yet.

Frame: its bottom at z 0, centred on x and y.
"""
from build123d import Box, Cylinder, Pos

SOURCE = "our layout: standard DIN-rail parts (2-pole breaker, contactor, SSR on heatsink, PID and limit controllers)"
VENDOR = "steel electrical enclosure, about 300 x 200 x 150"
VERIFIED = False
MATERIAL = "steel"
MASS_G = 4000.0
MASS_SOURCE = "estimate: steel enclosure with DIN parts and a heatsink"

PARAMS = {"length": 300.0, "width": 200.0, "height": 150.0}


def build(length, width, height):
    b = Pos(0, 0, height / 2) * Box(length, width, height)
    b += Pos(length / 2 - 60.0, 0, height + 15.0) * Cylinder(20.0, 30.0)                 # the e-stop
    b += Pos(-length / 2 + 70.0, -width / 2 - 20.0, height / 2) * Box(100.0, 40.0, 100.0)  # SSR heatsink, outside
    return b
