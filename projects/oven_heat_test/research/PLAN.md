# Oven heat test — phase 1 (2026-11-29)

One zone of the smt_line oven (v0.7), built first. It answers the questions that decide whether the full oven works
before the belt, the long frame and four more heaters are bought.

## What it must show (pass / fail)

| # | Test | Pass if | Why it matters |
|---|------|---------|----------------|
| 1 | Cold start to 250 C air at the board, lid on, slots plugged | under 15 min | heat-up time of the full oven |
| 2 | Hold 250 C for 30 min | SSR duty under 50% (under 650 W average) | the full oven's 6 heaters will hold 3 zones with margin |
| 3 | Same with both slots open (tunnel losses) | still holds 250 C | the real oven's ends are open |
| 4 | Outside wall, lid and frame rails at the 250 C hold | wall under 70 C, rails under 80 C | 40 mm board is enough; extrusion stays far below 150 C |
| 5 | Board with a thermocouple taped on (Kapton), PID run as a profile: 150-180 C soak 60-90 s, peak 245 C | board follows within 5 C, 1-3 C/s ramp | a lead-free profile is reachable |
| 6 | Real reflow: paste + a few parts on a scrap board | joints wet and shiny, no burnt board | the point of it all |
| 7 | Limit test: set the limit 20 C under the PID, run | the contactor drops and stays off until reset | the safety chain works |
| 8 | Park a thermocoupled bare board (150 x 140 x 1.6) in the hot zone from cold, log it every second | the curve's end and its 63% time | calibrates the full oven's `[[profile]]`: zones_c is where it settles, h = m'' cp / (2 x the 63% time) |
| 9 | At the 250 C hold, a thermocouple on the outside of each slot's lip (tunnel mouth) | under 160 C | the FEA's hot spot (about 145 C); nothing plastic may go near it |

Rough heat numbers (one-dimensional, to check with the test): wall loss about 250 W at 250 C inside (0.55 m2 of
40 mm board at 0.08 W/m K), the open slots about 70 W more by radiation. 1.3 kW of heaters is four times that, so
1-3 should pass; heat-up is set by the steel liner and board (roughly 5-10 min). If 2 needs more than 50% duty,
the full oven needs more heater power or thicker board, and the 30 A outlet allows it (24 A continuous).

## Electronics: bought pre-made (Juan, 2026-11-29), re-opened by the pricing (2026-11-30)

Our job is the CAD. The plan was a ready-made 240 V plug-in box, drawn only as its space (bought/control_box.py),
checked against the wiring below: both legs switched, a separate over-temperature cutoff, a 14-30 cord, a UL/ETL
mark. The pricing (PRICING.md) found that **no bought box meets all four**:

- the Inkbird IPB-26 named here is a brewing controller (its probe reads to 125 C) and cannot do this job;
- the listed boxes that can (BriskHeat SDX, Tempco PCM-1000) switch one leg as far as their pages say, and have no
  cutoff of their own; a separate listed limit box (BriskHeat HL101) in front of one comes to about $1,230;
- the DIY box below is about $630, switches and breaks both legs, and has its own latching limit.

**Open (Juan):** A (bought boxes, single-leg switching unless the makers confirm 2-pole) or B (the DIY box below,
checked by an electrician). B is the one that meets the list as drawn.

## Wiring reference (240 V, NEMA 14-30)

```
14-30P cord ─ L1 ─┬─ 2-pole 10 A breaker ─ L1 ─ contactor ─ SSR ─┬─ top heater ─┐
              L2 ─┼─ (both legs)        ─ L2 ─ contactor ───────┼─ bottom heater┴─ L2
               N ─┤                                               (heaters in parallel, 5.7 A)
               G ─┴─ enclosure, frame rails, liner, lid (all bonded)

L1-N 120 V ─ 1 A fuse ─ e-stop (NC) ─ limit controller relay (latching, NC) ─ contactor coil ─ N
L1-N 120 V ─ 1 A fuse ─ PID controller ─ SSR input (DC)
Thermocouples: PID ─ zone air at the board;  limit ─ liner back;  logger ─ board, wall outside, lid, rail
```

- Both legs are live on 240 V: switch and break both (2-pole breaker and contactor), not one.
- The SSR must be a genuine 480 VAC part (Crydom, Omron); fake "Fotek" SSRs fail shorted.
- Wire inside the box and to the heaters: high-temperature (silicone or glass-fibre, 200 C+), 14 AWG, ceramic
  terminal blocks at the heaters.
- **An electrician checks the cord, enclosure and bonding before the first power-up.** First power-up with the
  PID set to 100 C.

## Parts list

**Priced 2026-11-30 in PRICING.md** (links, prices, which meet the spec): about **$1,720 for B** and $2,320 for A,
not the 580-760 estimated below. The shared parts are $1,092 of it. The gaps: the logger ($300; a MAX31856 board
from the full oven's controller would do it for about $40), thermocouples and a probe ($186), and ceramic-fibre
board as a 4-sheet carton ($295 with a half-inch sheet, freight extra). Still to choose there: the emitter
(Omega CRB00023, 240 V, 624 C max, about $63, if no Ceramicx FTE quote; bought/oven_heater.py's MAX_TEMP_C and
VENDOR change with it), the logger, the thermocouples, the liner (304 in 12 x 24 pieces or one 430 sheet).

The first estimate, kept for comparison:

| Item | Qty | Est. USD | Reused in the full oven? |
|------|-----|---------:|--------------------------|
| 230 V 650 W ceramic emitter, 245 x 60 (Ceramicx FTE class) | 2 | 90-140 | yes (2 of 6) |
| emitter holders / clips, ceramic terminal blocks | 1 set | 15 | yes |
| ceramic-fibre board 1260 C, 1" sheets (+ 1/2") | 2-3 | 80-140 | partly (offcuts) |
| 1 mm aluminised or 430 stainless sheet for the liner | 1 | 30-50 | no (slice only) |
| stainless balanced-weave mesh offcut, 6 mm rod | 1 | 25 | no |
| 2040 x 400 (2), 2020 x 280 (2), brackets, T-nuts | 1 set | 20-25 | no |
| steel enclosure about 300 x 200 x 150, DIN rail, glands | 1 | 40 | yes |
| 2-pole 10 A DIN breaker | 1 | 15 | yes (maybe a 25 A for 6 heaters) |
| 2-pole contactor, 120 V coil | 1 | 20 | yes |
| SSR 25 A zero-cross 480 VAC (genuine) + heatsink | 1 | 60-90 | yes |
| PID controller (K input, SSR output) | 1 | 25 | replaced by Klipper later |
| limit controller with latching alarm relay | 1 | 25 | yes |
| K thermocouples, glass-braid | 4 | 20 | yes |
| e-stop, NC mushroom | 1 | 12 | yes |
| 4 ft NEMA 14-30P dryer cord | 1 | 25 | yes |
| 1 A fuse holder, high-temp 14 AWG wire, ferrules | 1 set | 35 | yes |
| 4-channel K thermometer with logging | 1 | 40-60 | yes (test tool) |
| **Total** | | **about 580-760** | **about 80% reused** |

This is more than the 150-250 first guessed: that guess left out the safety chain (contactor, limit, e-stop,
breaker, enclosure) and the logger, which this rig should not skip at 240 V. Only about 100-120 of it (liner,
mesh, short extrusions, part of the board) is for the test alone.

## What the verifier predicts (to hold the measurements against)

- 1-D wall model: outside wall 62.5 C, 216 W lost (133 walls + 83 radiated from the open slots), 17% duty.
- FEA (Gmsh + CalculiX): outside wall 62.6 C, 213 W, and the slots' lips about 145 C (test 9).
- smt_line `[[profile]]` with an estimated h of 25 W/m2 K per side and zone temperatures 230 / 190 / 280: a SAC305
  profile at 3.75-4.5 mm/s. Test 8 replaces both estimates with measurements; then the speed band is real.
- Frame: the rig's rails lie flat on the bench, so nothing spans; the full oven's frame is checked by `[[frame]]`.

## Model

`bin/cad check oven_heat_test` (0 FAIL); the workbench shows it as `oven_heat_test`. The hot box, heaters and board
are smt_line's own part files (linked), so the slice can't drift from the full oven.
