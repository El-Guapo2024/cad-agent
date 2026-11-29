"""A tabletop far-IR conveyor reflow oven after TPR Trading's 卓上リフロー炉 USTR-1210-NETIII, drawn from its maker's
catalog (one page, https://tpr-trading.co.jp/web/wp-content/uploads/rifufo-catalog.pdf; product page
https://tpr-trading.co.jp/products/table-reflow/). It is the only small conveyor oven found with a published
dimensioned drawing. There's no CAD of it, so it's drawn from the catalog's 外形図 (outline drawing), its side
view and its spec table.

PARAMS as given build TPR's oven as sold. The line (assembly.py) builds a compact version, shrunk to suit a
LumenPnP at Juan's request (2026-11-29). That version is our adaptation, not a product, and changes only three
things:
- fewer heaters (zones: 3 a side, not 5, each the same 186 long);
- a short entry bed (entry: 60, not 319), because the conveyor feeds the oven directly;
- a lower pass line (pass_z: the LumenPnP's board height, not 340), with the base cut down to suit.
Everything else keeps TPR's numbers and proportions: the cross-section, the heater spacing (30 above and 20
below the belt), the mesh, the hood's 125 margin past the heaters, its shape, the exit drive box, the chimney,
the handles and the panels.

Stated in TPR's spec table:
- outline L1700 x W760 x H540;
- 5 far-IR heaters top and bottom, 30 above and 20 below the belt; heating 930 x 220;
- an SUS mesh conveyor 200 wide (有効, usable), 100-1000 mm/min, flowing left to right seen from the panel;
- pass line about 340; parts up to 10 above the mesh;
- about 210 kg, three-phase AC 200 V, 12 kW.

Dimensioned in the outline drawing: 1700 long, 1180 hood, 930 heating, 720 deep (plus 10 for the front panel and
40 for the switches, which makes the W760), 590 hood depth, 200 usable mesh.

Measured off the drawings: the catalog page is one scanned JPEG (3508 x 2480 px).
- The top view is 2.78 mm a pixel along x and 2.20 across y. It isn't drawn to the same scale both ways, so each
  axis is scaled to its own dimension. Read off it:
  - the hood starts 319 from the entry end;
  - the hood's flat top is inset about 80 from its sides;
  - the mesh is 220 wide, its middle 363 from the back;
  - the mesh runs 46 past the hood to the exit roller;
  - the exit-end box is 155 long and 403 deep;
  - the chimney's middle is 143 from the hood's exit end;
  - the hood handles stand 46 proud.
- The side view is 2.21 mm a pixel both ways; its 540 is the base bottom to the chimney top, so the feet aren't in
  the H. Read off it:
  - the feet are 26 high;
  - the base top is 14.5 above the pass line, with its bottom corners chamfered 77 x 88;
  - the hood's straight sides rise 76.5 above the base top, then slope in to a flat top 81 higher;
  - the exit box's top is 71.5 above the base top;
  - the control panel and the switch block on the front.
- The roller radius (12) is measured off the catalog photo against the 220 mesh, to about +-5.
- The mesh's channel is 5 wider each side than the mesh; that gap isn't stated.

Take every measured number to about +-10 mm. VERIFIED stays False until someone measures a real one. The heaters,
fans and wiring inside aren't drawn. A board only meets the mesh, the channel and the tunnel 30 high under the top
heaters.

Frame: the feet's bottoms at z 0; the entry end at x 0; the mesh centred on y 0; +y toward the back (the control
panel is at the front, -y).
"""
from build123d import Box, Cylinder, Plane, Polyline, Pos, Rectangle, Rot, extrude, loft, make_face

SOURCE = ("TPR Trading 卓上リフロー炉 USTR-1210-NETIII catalog (rifufo-catalog.pdf): outline 1700 x 720(+40) x 540, "
          "hood 1180 x 590, heating 930 x 220, 200 usable mesh, pass line about 340; the rest measured off its "
          "outline drawing, side view and photo. The line's compact version is our adaptation of it.")
VENDOR = "TPR Trading (TPR商事), Japan, as sold; the line's compact version is not sold"
VERIFIED = False
MATERIAL = "steel"
MASS_G = 210000.0
MASS_SOURCE = "TPR catalog spec table, about 210 kg (N2 version about 220 kg), for the oven as sold"

ZONE = 186.0       # one heater's share of the 930 heating length (5 a side)
HOOD_MARGIN = 125.0  # the hood runs (1180 - 930) / 2 past the heaters each end

PARAMS = {"zones": 5, "entry": 319.0, "pass_z": 340.0, "depth": 720.0, "feet": 26.0, "clear": 30.0,
          "mesh": 220.0, "roller": 12.0, "hood_depth": 590.0, "mesh_from_back": 363.0}


def build(zones, entry, pass_z, depth, feet, clear, mesh, roller, hood_depth, mesh_from_back):
    hx0 = entry                                   # hood: from the entry bed's end
    hx1 = hx0 + zones * ZONE + 2 * HOOD_MARGIN    # 1499 as sold
    mesh_end = hx1 + 46.0                         # the exit roller's far side
    L = mesh_end + 155.0                          # the exit drive box; 1700 as sold
    back = mesh_from_back                         # y of the back face
    front = back - depth                          # y of the front face (-357)
    top = pass_z + 14.5                           # the base's top
    base = top - feet
    ch = min(88.0, base / 2)                      # bottom-corner chamfer, 77 x 88 as sold
    prof = [(0, feet + ch), (77, feet), (L - 77, feet), (L, feet + ch), (L, top), (0, top)]
    body = Pos(0, (back + front) / 2, 0) * extrude(Plane.XZ * make_face(Polyline(*prof, close=True)),
                                                    amount=depth / 2, both=True)
    # feet: four levellers
    for x in (100.0, L - 100.0):
        for y in (front + 60.0, back - 60.0):
            body += Pos(x, y, feet / 2) * Cylinder(20.0, feet)
    # hood: straight sides 76.5 above the base top, then sloping in about 80 to a flat top 81 higher
    hb, hf = back - 59.0, back - 59.0 - hood_depth
    zs, zt = top + 76.5, top + 157.5
    body += Pos((hx0 + hx1) / 2, (hb + hf) / 2, (top + zs) / 2) * Box(hx1 - hx0, hood_depth, zs - top)
    body += loft([Pos((hx0 + hx1) / 2, (hb + hf) / 2, zs) * Rectangle(hx1 - hx0, hood_depth),
                  Pos((hx0 + hx1) / 2, (hb + hf) / 2, zt) * Rectangle(hx1 - hx0 - 160.0, hood_depth - 160.0)])
    # exit-end box (the conveyor drive), 155 long, 71.5 above the base top
    eb, ef = back - 155.0, back - 558.0
    body += Pos(L - 155.0 / 2, (eb + ef) / 2, top + 71.5 / 2) * Box(155.0, eb - ef, 71.5)
    # exhaust chimney on the hood, 54 high (to the H540 as sold)
    body += Pos(hx1 - 143.0, back - 362.0, zt + 27.0) * Cylinder(48.5, 54.0)
    # hood handles on its front, 46 proud, 155 in from each hood end
    for x0 in (hx0 + 155.0, hx1 - 289.0):
        body += Pos(x0 + 64.0, hf - 23.0, top + 15.0) * Box(128.0, 46.0, 20.0)
    # front: the heater controllers' panel (10 proud) and the switch block (plate 10 proud, three switches to 40),
    # each kept within the base's height
    ph = min(154.0, base - 20.0)
    pz = feet + min(164.0 + 77.0, base / 2)
    body += Pos(211.0, front - 5.0, pz) * Box(396.0, 10.0, ph)
    sh = min(143.0, base - 20.0)
    sz = feet + min(149.0 + 71.5, base / 2)
    body += Pos(L - 111.5, front - 5.0, sz) * Box(121.0, 10.0, sh)
    for i in range(3):
        body += Pos(L - 150.0 + 38.0 * i, front - 25.0, sz) * Rot(90, 0, 0) * Cylinder(10.0, 30.0)
    # the mesh's channel along the base top, and the tunnel under the top heaters, clear end to end
    ch_bot = pass_z - 2 * roller - 6.0
    body -= Pos(L / 2, 0, (ch_bot + pass_z + clear) / 2) * Box(L + 2, mesh + 10.0, pass_z + clear - ch_bot)
    # the mesh: a 4 mm plate at the pass line between two end rollers, the entry one right at the end
    body += Pos(mesh_end / 2, 0, pass_z - 2.0) * Box(mesh_end - 2 * roller, mesh, 4.0)
    for xr in (roller, mesh_end - roller):
        body += Pos(xr, 0, pass_z - roller) * Rot(90, 0, 0) * Cylinder(roller, mesh)
    return body
