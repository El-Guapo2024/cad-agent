"""TPR Trading's 卓上リフロー炉 USTR-1210-NETIII, a tabletop far-IR conveyor reflow oven, drawn from its maker's
catalog (one page, https://tpr-trading.co.jp/web/wp-content/uploads/rifufo-catalog.pdf; product page
https://tpr-trading.co.jp/products/table-reflow/). It is the only small conveyor oven found with a published
dimensioned drawing. There's no CAD of it, so it's drawn from the catalog's 外形図 (outline drawing), its side
view and its spec table.

Stated in the spec table:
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
  - the hood's flat top is inset about 85 from its sides;
  - the mesh is 220 wide, its middle 363 from the back;
  - the mesh is open over the base from the entry end to the hood, and runs to 1545 at the exit;
  - the exit-end box is 155 long and 403 deep;
  - the chimney's middle is 1356 along;
  - the hood handles stand 46 proud.
- The side view is 2.21 mm a pixel both ways; its 540 is the base bottom to the chimney top, so the feet aren't in
  the H. Read off it:
  - the feet are 26 high;
  - the base is 328 high, with its bottom corners chamfered 77 x 88;
  - the hood's sides rise to 405 above the base bottom, its top to 486;
  - the exit box's top is 400 above the base bottom;
  - the control panel and the switch block on the front.
- The roller radius (12) is measured off the catalog photo against the 220 mesh, to about +-5.
- The mesh's channel is 5 wider each side than the mesh; that gap isn't stated.

Take every measured number to about +-10 mm. The pass line (340, "about") sets the whole line's height.
VERIFIED stays False until someone measures a real one. The heaters, fans and wiring inside aren't drawn. A board
only meets the mesh, the channel and the tunnel 30 high under the top heaters.

Frame: the feet's bottoms at z 0; the entry end at x 0; the mesh centred on y 0; +y toward the back (the control
panel is at the front, -y).
"""
from build123d import Box, Cylinder, Plane, Polyline, Pos, Rectangle, Rot, extrude, loft, make_face

SOURCE = ("TPR Trading 卓上リフロー炉 USTR-1210-NETIII catalog (rifufo-catalog.pdf): outline 1700 x 720(+40) x 540, "
          "hood 1180 x 590, heating 930 x 220, 200 usable mesh, pass line about 340; the rest measured off its "
          "outline drawing, side view and photo")
VENDOR = "TPR Trading (TPR商事), Japan"
VERIFIED = False
MATERIAL = "steel"
MASS_G = 210000.0
MASS_SOURCE = "TPR catalog spec table, about 210 kg (N2 version about 220 kg)"

PARAMS = {"length": 1700.0, "depth": 720.0, "feet": 26.0, "base": 328.5, "pass_z": 340.0, "clear": 30.0,
          "mesh": 220.0, "roller": 12.0, "hood_x": 319.0, "hood_len": 1180.0, "hood_depth": 590.0,
          "mesh_from_back": 363.0, "mesh_end": 1545.0}


def build(length, depth, feet, base, pass_z, clear, mesh, roller, hood_x, hood_len, hood_depth, mesh_from_back,
          mesh_end):
    L = length
    back = mesh_from_back            # y of the back face
    front = back - depth             # y of the front face (-357)
    top = feet + base                # the base's top, 354.5
    # base: its side profile with the bottom corners chamfered 77 x 88, through the full depth
    prof = [(0, feet + 88), (77, feet), (L - 77, feet), (L, feet + 88), (L, top), (0, top)]
    body = Pos(0, (back + front) / 2, 0) * extrude(Plane.XZ * make_face(Polyline(*prof, close=True)),
                                                    amount=depth / 2, both=True)
    # feet: four levellers
    for x in (100.0, L - 100.0):
        for y in (front + 60.0, back - 60.0):
            body += Pos(x, y, feet / 2) * Cylinder(20.0, feet)
    # hood: straight sides to 405 above the base bottom, then sloping in about 85 to a flat top at 486
    hb, hf = back - 59.0, back - 59.0 - hood_depth
    hx0, hx1 = hood_x, hood_x + hood_len
    zs, zt = feet + 405.0, feet + 486.0
    body += Pos((hx0 + hx1) / 2, (hb + hf) / 2, (top + zs) / 2) * Box(hood_len, hood_depth, zs - top)
    body += loft([Pos((hx0 + hx1) / 2, (hb + hf) / 2, zs) * Rectangle(hood_len, hood_depth),
                  Pos((404.0 + 1425.0) / 2, (back - 143.0 + back - 577.0) / 2, zt) * Rectangle(1425.0 - 404.0, 434.0)])
    # exit-end box (the conveyor drive), 155 long, to 400 above the base bottom
    eb, ef = back - 155.0, back - 558.0
    body += Pos(L - 155.0 / 2, (eb + ef) / 2, (top + feet + 400.0) / 2) * Box(155.0, eb - ef, feet + 400.0 - top)
    # exhaust chimney on the hood, up to the H540
    body += Pos(1356.0, back - 362.0, (zt + feet + 540.0) / 2) * Cylinder(48.5, feet + 540.0 - zt)
    # hood handles on its front, 46 proud
    for x0, x1 in ((474.0, 602.0), (1210.0, 1335.0)):
        body += Pos((x0 + x1) / 2, hf - 23.0, top + 15.0) * Box(x1 - x0, 46.0, 20.0)
    # front: the heater controllers' panel (10 proud) and the switch block (plate 10 proud, three switches to 40)
    body += Pos((13.0 + 409.0) / 2, front - 5.0, feet + (164.0 + 318.0) / 2) * Box(396.0, 10.0, 154.0)
    body += Pos((1528.0 + 1649.0) / 2, front - 5.0, feet + (149.0 + 292.0) / 2) * Box(121.0, 10.0, 143.0)
    for i in range(3):
        body += Pos(1550.0 + 38.0 * i, front - 25.0, feet + 220.0) * Rot(90, 0, 0) * Cylinder(10.0, 30.0)
    # the mesh's channel along the base top, and the tunnel under the top heaters, clear end to end
    ch_bot = pass_z - 2 * roller - 6.0
    body -= Pos(L / 2, 0, (ch_bot + pass_z + clear) / 2) * Box(L + 2, mesh + 10.0, pass_z + clear - ch_bot)
    # the mesh: a 4 mm plate at the pass line between two end rollers, the entry one right at the end
    body += Pos((roller + mesh_end - roller) / 2, 0, pass_z - 2.0) * Box(mesh_end - 2 * roller, mesh, 4.0)
    for xr in (roller, mesh_end - roller):
        body += Pos(xr, 0, pass_z - roller) * Rot(90, 0, 0) * Cylinder(roller, mesh)
    return body
