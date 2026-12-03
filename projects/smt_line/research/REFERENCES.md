# SMT line: where every piece comes from

The rule for this project (Juan, 2026-11-26): see what everyone else made and mimic it; never draw our own.

| Module | Borrowed from | Licence | How it is in the CAD |
|---|---|---|---|
| Pick-and-place | LumenPnP v4, Opulo, `src/assembly.FCStd` at github.com/opulo-inc/lumenpnp | CERN-OHL-W v2 | `bought/pnp_v4.step`, Opulo's own geometry, read by `tools/fcstd_read.py` |
| Its conveyor | Deltaprintr's Rapid Star PCB conveyor, `Mechanics/Machine Assembly v27.step` at github.com/Deltaprintr/Rapid-Star (two `Conveyer` sub-assemblies: 2020 x 640 rail, N20 drive, 4 mm flat belt, 5 pulleys, guide, hoods, servo gripper, limit switch, stop solenoid) | CC BY-NC-SA 4.0, and Deltaprintr's permission (Juan, 2026-11-27) | `bought/pnp_conveyor.step`, 40 bodies, moved only (fasteners and corner brackets left out) |
| Conveyor rail blocks | any 20 x 20 x 23 block, one under each rail end | | `rail_blocks` in `assembly.py`, from `bought/riser.py` |
| Reflow oven (reference) | TPR Trading 卓上リフロー炉 USTR-1210-NETIII, its catalog (tpr-trading.co.jp `rifufo-catalog.pdf`): outline drawing 1700 x 720 (+40) x 540, hood 1180 x 590, heating 930 x 220, 200 mesh, pass line about 340; the rest measured off the outline drawing, side view and photo (v0.4; until then the NeoDen IN6, from photos) | maker's catalog | `bought/reflow_oven.py` |
| Our oven (v0.7) | our own design to prototype (Juan, 2026-11-29), sized after TPR's: 3 zones at its 186 pitch, heaters 30 above / 20 below the belt, 220 mesh, hot box 125 past the heaters. Stock parts: 2020/2040 extrusion frame, ceramic-fibre board + 1 mm steel liner, 6 x 230 V 650 W 245 x 60 ceramic emitters (Ceramicx FTE class) on the 240 V dryer outlet, stainless balanced-weave mesh on 50 mm drums, KP08 blocks, NEMA 17 + gearbox | ours | `parts/oven_*.py`, `bought/oven_chamber.py`, `oven_heater.py`, `oven_belt.py`; `cad cutlist smt_line` |
| Line height | the LumenPnP on its own feet, Rapid Star's belts on 23 mm blocks: board 180.1 above the bench; the compact oven's pass line is set to it | both CADs | `LINE_Z` in `assembly.py` |
| Hand-over between modules | SMEMA 1.2 (front rail fixed, gap at most 9.5 mm, edge-carried) | standard | `spec.toml` holds the gap |

"LumenPnP is (c) by Opulo. This notice must be included in any distributions of this project or derivative works."
Rapid Star conveyor by Deltaprintr (deltaprintr.com), CC BY-NC-SA 4.0, used with Deltaprintr's permission. Its
licence asks that adaptations carry the same licence. LumenPnP, Opulo, Deltaprintr and Rapid Star are their owners'
marks, so the parts here are called `pnp_*`.

**Deltaprintr's permission:** Juan got it on 2026-11-27. Its exact terms (which parts, and whether it covers selling)
are not on file here yet. Save the email in `~/work/smt-references/9-line-and-conveyor/deltaprintr-rapid-star/`.

The two STEPs are 140 MB and 48 MB, so they are not in git. `research/borrow.py` rebuilds them from the LumenPnP
clone (`~/work/smt-references/2-open-hardware-pnp/lumenpnp-src/repo`) and the Rapid Star one
(`~/work/smt-references/9-line-and-conveyor/deltaprintr-rapid-star`), and their sidecar `.json` files, which are in git, hold the
sources, licences, what was changed and each file's sha256.

## What changed from the borrowed designs, and why

- **LumenPnP:** fasteners, belts, cables, the motherboard, the strip feeders and the board holder are left out of
  the STEP (400 MB with them). The conveyor replaces the board holder.
  The two rear staging plates are also out, because the conveyor's rails and rollers run where they were. The
  strip feeders move to the front plate.
- **Conveyor, swapped (v0.3):** Opulo's 2021 prototype never had its drive drawn (open item 1 of v0.2). Rapid
  Star's conveyor is the only open design found with the drive fully drawn, so it replaces it whole.
- **Conveyor, turned and placed:** Rapid Star is drawn y-up. Here it is turned z-up with its rails along x. Its
  front guide sits where Opulo's prototype had its front wall (y 270.6, clear of the control box), and its back rail
  143.9 behind it for a 140-wide board. Rapid Star's own spacing is fixed; ours is set for our board.
- **Conveyor, on blocks:** Rapid Star rests each rail end straight on its side extrusions, 640 apart, with corner
  brackets. The LumenPnP's are 600 apart. Each guide plate hangs 21.6 below its rail at 220 to 280 from the middle,
  where it carries the lower pulleys. On the LumenPnP the +x one lands on the right side extrusion. So each rail end
  stands on a bought 23 mm block.
- **Guide plates, cut 2.2 mm short at the oven end:** the only Rapid Star part changed, with Deltaprintr's
  permission, so the belts reach within 8.0 of the oven's roller (see open item 1).
- **Front limit switch, slid 5 mm:** lifted, the front rail's switch board reaches the LumenPnP's upper left side
  extrusion. It bolts to the rail's T-slot, so it slides along the rail to clear it by 1 mm.
- **Oven, swapped (v0.4, Juan 2026-11-29):** the NeoDen IN6 had no drawing, only photos. TPR's tabletop oven is
  the only small conveyor oven found with a dimensioned drawing (see open item 2), so it replaces it. TPR's
  oven is 1700 long, 210 kg and needs three-phase 200 V at 12 kW.
- **Oven, shrunk (v0.5, Juan 2026-11-29):** TPR's oven is 1700 long and its pass line 340, far bigger than a
  LumenPnP line needs. The line uses a compact version, which is our adaptation, not a product. It has 3 heaters a
  side instead of 5 (each the same 186), so heating is 558 long and the belt runs slower for the same time. Its
  entry bed is 60 instead of 319, because the conveyor feeds it. Its pass line is 180.1, the LumenPnP's board
  height, with the base cut down to suit. It comes out 1069 x 760 x 406; the line is 1791 long.
- **Our own oven (v0.6, Juan 2026-11-29):** no buildable open conveyor oven exists, so Juan asked for our own, easy
  to prototype from aluminium extrusion, with what we found as the baseline. Every size follows TPR's oven or a stock
  part (see the table and each module's docstring). The extrusion stays outside 40-60 mm of ceramic-fibre board,
  since 6063 extrusion loses strength above about 150-200 C. Research behind the part choices (2026-11-29):
  - heaters: Omega CRB00020 is the only 120 V 245 x 60 emitter found; the 300 W ones are 230 V only;
  - v0.7 CAD (2026-11-29): zone baffles in the hot box, two 50 mm exhaust collars on its roof, and a belt take-up
    (exit idler in slotted plates, 0-8 mm); the return run raised 10 to leave the take-up room. An entry bridge
    (1 mm stainless dead plate over the entry drum's curve: boards of 45 or longer hand over, was about 80) and
    belt edge guides at both ends, with crowned drums. Electronics: bought
    pre-made (Juan: "just worry about the CAD"), not drawn beyond their space;
  - v0.7 (2026-11-29): Juan will use his garage 240 V dryer outlet, so the heaters are now the common 230 V
    245 x 60 emitters (650 W), wired L1-L2: about 4.25 kW / 17.7 A at 240 V, under a 30 A circuit's 24 A continuous;
  - belt: flat-flex needs sprockets of 70 mm or more, so balanced weave on plain 50 mm drums (Ashworth bulletins);
  - controller: Klipper on a 3D-printer board (separate PID per heater, MAX31856 per zone, stepper for the belt),
    zero-cross SSRs, and a hardware over-temperature cutoff. Not drawn yet;
  - no DIY extrusion-framed conveyor oven was found to copy.
  - verifier (2026-11-29), all in spec.toml:
    - `[[wall_heat]]` with `fea = true` (Gmsh + CalculiX): the walls 63.1 C, 368 W against the 1-D model's 62.5 C and
      415 W; the tunnel mouths' lips about 141 C (limit 160: not a touch surface, nothing plastic within 50 mm).
    - `[[profile]]`: a SAC305 profile at 3.5-4.25 mm/s with a board settling to 230 / 190 / 280 C in the three
      zones. h (25 per side) and those temperatures are estimates until the heat-test rig's test 8 measures them.
    - `[[frame]]`: 31 um and 1.6 MPa at the most under the hot box, heaters and belt (about 23 kg) plus 5.2 kg of
      frame, on the real 2020/2040 sections with rigid joints. The frame is now a Compound of its members.
    - (2026-11-30) the frame and the heater bank are rated from their members (bodies._members): aluminium 170 C and
      the Ceramicx FTE's 750 C (product page / data sheet FTE 26W30), so their contact with the hot box (63 C) is a
      PASS, not UNCHECKED. Extrusion blanks now weigh their catalog profile, not a solid box (frame 5.2 kg, not 13).
  - exit cooling fan (2026-11-30): an 80 x 80 x 25 120 V AC fan (Pelonis PM8025HA1BAT-L class, -20 to +85 C) under a
    3 mm plate on the top rails, 11 mm behind the box's end wall and about 100 mm above the board; it is what
    `[[profile]]`'s cool_h_w_m2k = 25 stands for. Datasheet to confirm before it is bought.
- **Line height:** the LumenPnP stands on the bench as Opulo built it; its board is 180.1 above the bench, and so is
  the oven's mesh. (v0.4 stood the LumenPnP on a 159.9 block under TPR's 340.)

## Open, before anything is built

1. **How the board crosses to the oven:**
   - The LumenPnP's right Y motor sticks out to x 641.8, 42 mm past the frame, 194 to 265 above the bench.
     The oven's end is at x 657; the nearest LumenPnP part is 31.8 from the oven (kernel-measured).
   - Rapid Star's rails are 640 long, 40 more than the LumenPnP's frame. Their guide plates ran 9.1 past the
     belts; with Deltaprintr's permission each is cut 2.2 mm short at the oven end. The oven's end stands 1.05
     past the guides, so the belts end **8.0 from its end roller**. TPR's mesh runs right out to the base's end,
     over a roller about 12 in radius (measured off the photo, +-5), in a channel along the base top. The guides
     (143.9 apart) would fit in that 230 channel, so with the real oven the belts could probably reach closer.
   - The board is driven: each rail's N20 turns its belt, as Rapid Star does it.
   - Our oven's belt wraps a 50 mm drum at its very end; its outer face is 1.05 past the guides (kernel-measured
     7.4 at the nearest point) and 8.0 past the conveyor's belts. Whether a 50 drum suits the chosen weave is open.
   - Power (v0.7): the garage 240 V dryer outlet. Confirmed 2026-11-29: a 4-prong NEMA 14-30 (ground and neutral).
     To confirm: a double-pole 30 A breaker; nothing else on the circuit; GFCI (2020+ NEC
     asks for it on new garage receptacles up to 250 V / 50 A). An electrician checks the outlet and the oven's
     mains wiring before the first full-power run.
2. **Oven geometry:** TPR's outline is dimensioned, but its pass line is "about 340", and the roller, channel,
   feet and hood slopes are measured off a scanned drawing (+-10). Ask TPR for a DXF or measure one. Earlier:
   Searched 2026-11-28 for a better oven model. None found:
   - no open-source conveyor reflow oven (every open oven is a toaster-oven or hot-plate build);
   - no NeoDen, Puhui/Charmhigh T-960 or GF-12HT CAD on GrabCAD, 3D Warehouse or Printables (GrabCAD blocks
     automated search, so check it by hand);
   - no vendor dimensioned drawing for the IN6.
   A second search the same day (9 agents: model sites, open builds, vendors, patents, Chinese and Japanese sites)
   found no oven CAD anywhere. It found one dimensioned outline drawing of a small conveyor oven:
   - TPR Trading's 卓上リフロー炉 USTR-1210-NETIII (https://tpr-trading.co.jp/products/table-reflow/, catalog
     https://tpr-trading.co.jp/web/wp-content/uploads/rifufo-catalog.pdf; local copy in
     ~/work/smt-references/8-reflow/downloads-2026-11-28):
     - L1700 x W760 x H540, about 210 kg, three-phase 200 V, 12 kW;
     - heated box 1180 long; heating 930 x 220;
     - an SUS mesh belt 200 wide, 100-1000 mm/min;
     - pass line about 340 mm;
     - 5 far-IR heaters top and bottom, 30 above and 20 below the belt;
     - side-view zones 420 / 290 / 250 / 250 / 390;
     - parts up to 10 above the mesh.
   - Patent CN221676042U shows a small mesh-belt oven's layout (three conveyor sections, insulated lift gates), with
     no dimensions.
   - Industrial ovens' conveyor height is 900 +-20 (Suneast, JT). That height is for floor machines, not for us.
   Juan chose TPR's oven on 2026-11-29 (v0.4).
3. **LumenPnP Z reach and head clearance:** the board on the belts sits at z 80.1 in the LumenPnP's frame,
   about 29 mm higher than on Opulo's own board supports (z 51.4). The nozzles reach it more easily. The head, the cameras and the
   hoods (1.4 above the board) must still clear each other at travel height, and the top camera refocused.
4. **LumenPnP Y reach:** the lane runs y 270.6 to 414.5. The rear edge is near what the head reaches (estimated
   ~414 from the 550 mm Y rails). Narrow boards keep to the front rail, as SMEMA has them.
5. **Board width:** set by where the back rail is bolted (143.9 guide to guide, a 140 board). Rapid Star has no
   width knob. Boards ride on 4 mm belts, so the edges need about 4 mm free of parts.
6. **How the rails fasten to the blocks and extrusions:** not drawn. Rapid Star's corner brackets are for its own
   frame.
7. **Electronics:** Rapid Star drives the N20s, the servos and the solenoid from its own board (`Electronics/Conveyor`,
   `OpenPNP Settings/machine.xml` "Conveyor Belt" and "Conveyor Grip"). The LumenPnP's board needs spare outputs
   for them.
8. **Next modules, borrowed the same way:** a transfer conveyor if the gap or heights differ (SuperHouse PCB
   conveyor, TAPR OHL; 3MF parts only), the SMEMA cable between modules, and the laser module.

## 2026-12-01: long parts are sawn extrusion (checked in)

The `cnc_long` process is gone (it let any long bar pass a machine's envelope). A part longer than the cnc router's
300 mm is now legal only as `extrusion_cut`: a catalog 2020/2040/4040 blank sawn to length (dfm.STOCK_CUT, up to
6000 mm). The oven's and the rig's posts, rails, crosses and supports are such blanks and pass. fab_laser's arm is
laser cut. pcb_conveyor's 600 mm machined rail is now two 300 mm halves butted at x 0 and held in line by a bolted
splice bar on the outer face (parts/rail_splice.py, M5 into blind tapped holes, so the guide face and the ledge stay
unbroken); each half also bolts to its own mount block. A longer machine was ruled out: evals/beam_deflection's brief
rests on no machine reaching 640 mm. No FAIL is left in the projects.

## 2026-12-01: the laser joins the line (third module)

fab_laser (machine 1, the UV laser) is linked into smt_line as the sub-assembly `laser` (SUBASSEMBLIES in
assembly.py), read where it lives: on the bench left of the LumenPnP, 50 clear (116 measured, source to frame),
fronts in line. Boards go from it to the pick-and-place by hand in the carrier for now. The bench is now 2.4 m.
The mechanism rule now lifts a child's MECHANISM with its prefix, as AXES and ALLOW_CONTACT already were.

2026-12-02, done (Juan: "add it to our modular conveyor belt machines"): mini_conveyor retuned to the line (bare
150 x 140 board, 143.9 lane, belts at 180.08, guide lips 3 over the belts as Rapid Star's, end pulleys out to the
rail ends); fab_laser stands over it (linked), its column raised 124.08 to keep the 185 working distance, the UV
source and its base beam turned upstream; smt_line docks it to the pick-and-place: rail ends 0.3 from the guide
plates, belts about 9.2 apart (SMEMA 9.5), the front rail 1.29 under the LumenPnP's left Y motor bracket. The line
is 2.2 m. Still to do: the stop and pin lift that hold the board for the laser, and the board's tooling holes.

## 2026-12-03: is our laser design right? (web check) and the enclosure

The laser was drawn from general knowledge (LPKF ProtoLaser's layout, a galvo marker's Z column), not copied from a
real design; its laser parts are placeholders. Checked online (links only, no vendor files kept):

- **LPKF ProtoLaser U4:** 355 nm, about 6 W, 20 um spot. Its 50 um line / 20 um space is on **18 um (1/2 oz)
  copper**, not 35 um. It covers 229 x 305 by placing scan fields side by side (stitching), finds fiducials with a
  camera, holds the board on a vacuum table, needs an exhaust unit and compressed air.
  https://www.lpkf.com/en/industries-technologies/research-in-house-pcb-prototyping/products/lpkf-protolaser-u4,
  https://tjr-lab.mit.edu/hardware-assembly/pcb-fab-assemble-test-rework/equipment-lpkf-u4-01
- **The lens field is too small (confirmed).** 355 nm f-theta: F160 = 110 x 110 field, about 189-213 working distance
  (our 185 placeholder matches); F210 = 160 x 160, WD 247; F254 = 175 x 175, WD about 300
  (https://www.wavelength-ir.com/355nm-laser-f-theta-scan-lens-product/). A 150 x 140 board needs the F210 (or
  stitching): the field's corners are where the spot is worst.
- **3-5 W UV on 1 oz copper is weak (partly confirmed).** Feasible but slow; no hobby results found for 3-5 W UV
  direct isolation. Hobby routes that work: 20-30 W fiber removing a resist, then etching (0.1 mm traces,
  https://hackaday.com/2026/03/24/using-a-fiber-laser-to-etch-0-1-mm-pcb-traces); 20 W fiber direct, about 20
  passes, uneven (https://www.kurokesu.com/main/2021/01/07/making-fine-pitch-pcb-prototypes-with-fiber-laser/).
- **A real 5 W UV source:** JPT Lark-355-5A, 307.5 x 144.6 x 121.2, 6.5 kg, air cooled
  (https://jpt-laser.com/product/5w-uv-laser/). Our 340 x 110 x 110, 9 kg placeholder is close.
- **The heavy source on one MGN12 Z (confirmed concern).** The board thickness is fixed, so Z only sets focus once:
  a fixed rigid mount (focus by shims) or a small Z under the board is better than lifting about 9 kg.
- **Enclosure, fumes, camera: mandatory.** Laser-safety acrylic exists rated OD8 at 355 and OD7 at 1064
  (OptoSigma VTL class); marking-fume extractors are 180-200 m3/h with pre-filter + HEPA + carbon
  (https://www.gravotech.us/products/accessories/laser-exhaust-system); FR4 fumes are hazardous
  (https://ehs.stanford.edu/wp-content/uploads/Laser-Cutters-Safety-Guidance.pdf).

Not changed yet (Juan to choose): UV direct on 1/2 oz copper with an F210 lens, or a 20-30 W fiber with resist and
etch; and whether the Z column stays. **Done:** fab_laser's enclosure: a 2020 frame with 3 mm aluminium walls, a
front door with the laser-safety window and an interlock switch, the outlet wall cut to the conveyor's section with a
gravity-closed shutter outside it (actuator-lifted, mechanism declared), a slotted fume bar behind the board ducted
out the back wall, and a camera under the arm beside the lens. The roof follows the column's height. Light-tightness
round the rails is a design intent, to be checked with a UV card before the laser runs.

## 2026-12-03: next session (Juan's review of the model)

Juan: the machines look like "shapes put together", not functional; a real CNC design has the screws, curves and
detail. Agreed: the model is a layout (fit, gaps, motion checked), with no joints. The plan, in order:
1. Juan picks the laser: UV (about 5 W) direct on 1/2 oz copper with the F210 lens, or a 20-30 W fiber with resist
   and etch; and whether the Z column becomes a fixed, stiffer mount.
2. Find proven open-source laser PCB / galvo marker builds and base the laser on one (as the LumenPnP and Rapid Star
   were), not on general knowledge.
3. Detail mini_conveyor first as the "functional" example: the library's exact parts (`cad lib use`: extrusion-2020
   real section, nema17, fcl-608zz, iso4762-screw, iso4032-nut, iso7089-washer), a screw and T-nut at every joint,
   matching holes, counterbores, fillets; a BOM and drawings. Then the enclosure frame, then the laser.
4. Propose (shared code, Juan reviews before main) a rule that every touching pair is held by a fastener or a
   declared joint, so a model with no joints cannot look finished.
5. Show colour renders (or STEP exports for Fusion/FreeCAD; never share the LumenPnP's CC BY-NC-SA geometry) at
   each step.
