# Oven heat test: parts pricing (2026-11-30)

Research only. Nothing was bought, carted or signed into. All prices are in USD and were seen on 2026-11-30. They
exclude shipping, freight and tax.

How sure each price is:

- **loaded**: I read the price on the product page myself.
- **snippet**: the price comes from a search-result snippet because the page blocked the fetch. Check it before
  ordering.
- **not priced**: no price could be seen.

McMaster, Omega/DwyerOmega, Zoro, Amazon, Newegg, Platt, Home Depot, Misumi and 8020 blocked the fetch or render
their prices with JavaScript. None of their prices below were loaded.

## Summary

| | Electronics | Mechanical, heat and measurement (shared) | **Total** |
|---|---:|---:|---:|
| **A: bought plug-in controller** (BriskHeat SDX PID + BriskHeat HL101 limit + 14-30 adapter) | 1,232.20 | 1,091.94 | **about 2,324** |
| A, Tempco alternative (PCM10079 + HL101 + adapter) | 2,121.02 | 1,091.94 | about 3,213 |
| **B: DIY box from PLAN.md** | 625.88 (plus cord grips, not priced) | 1,091.94 | **about 1,718** |

The PLAN.md estimate was 580-760. The shared lines cost more than that estimate for three reasons:

- the 4-channel SD logger is $300, against $40-60 in the estimate;
- the glass-braid thermocouples plus a controller probe come to $186;
- the board is about $295 because it is bought as a 4-sheet carton.

To save about $55 on thermocouples, use Adafruit beads and fit plugs yourself (see line 6 alternate).

Key findings:

1. **No bought controller meets the spec in full.** A candidate needs:
   - both legs switched;
   - a separate latching over-temperature cutoff;
   - a 14-30 cord, or one that adapts to it;
   - a UL or ETL listing.

   The nearest match is a listed PID box with a listed limit box plugged in front of it. On both boxes I could not
   confirm that both legs are switched. Single-pole switching leaves the heaters at 120 V to ground even when "off".
2. **The Inkbird IPB-26 cannot do this job.** It is a brewing controller with an NTC probe that reads -50 to 125 C,
   so it cannot control at 250 C. It is also gone from Inkbird's US store (the URL redirects to a collection page) and
   is sold out in NZ.
3. **The Tempco PCM-1000 boxes are listed but expensive.** They are cULus listed (file E307875). The 240 V,
   16 A, K-type PCM10079 costs $1,383-1,539, has no limit, and uses one 25 A mechanical relay. McMaster's 240 V
   plug-in box (1797N102) is described as SPST-NO, meaning one leg is switched; it is probably the same unit.
4. **The DIY list matches the PLAN wiring for about $626**, with UL-listed breaker, SSR and e-stop. The PID and
   limit (Auber SYL-2362, which can latch as a limit) are not UL or FM listed. A listed limit (Tempco TEC16001, FM)
   costs $164.70 more.
5. **Emitters:** I found no US price for the Ceramicx FTE. Omega CRB00023/CRB10023 is the same 60 x 245 size at
   650 W, and is rated 220/240 V rather than 230 V. A 230 V part on 240 V gives about 9% more power (240/230
   squared); the Omega part should run close to its rating. Its maximum temperature is listed as 624 C, against the
   FTE's 750 C. That is plenty for a 250 C oven, but `bought/oven_heater.py` (MAX_TEMP_C 750) would need updating.

## Option A: bought 240 V plug-in controller

What it must have: about 1.3 kW of heaters (5.7 A at 240 V), both legs switched, a separate over-temperature cutoff,
a 14-30 cord or an adaptable one, and a UL/ETL listing.

| Candidate | URL | Price seen | Listed? | Both legs? | Separate cutoff? | 14-30? | K, 250 C+? | Verdict |
|---|---|---:|---|---|---|---|---|---|
| Inkbird IPB-26 (30 A, 240 V brew controller) | https://inkbird.com/products/ipb-26 (redirects to a collection page; not offered in the US store) and https://inkbird.co.nz/products/30a-pid-temperature-controller-ipb-26 | NZ$599, sold out (loaded); no US price | not stated | not stated | no (alarm only) | 4-prong 30 A cord (fits) | **no: NTC probe, -50 to 125 C** | **Fails** |
| Tempco PCM10079 (240 V, 16 A, TEC-9400 PID, K jack, 6x6x6" box) | https://thermaldevices.com/?p=190234 | $1,539.00 (loaded); $1,383 on Tempco's part-number list (snippet) | yes, cULus E307875 (catalog) | no: one 25 A mechanical relay; McMaster's version says SPST-NO | no | 5 ft cord with a 6-20 plug (adapter needed) | yes, 0-2400 F | Partial: listed, but one leg and no limit |
| McMaster 1797N102 (240 V K plug-in, 16 A, 6-20 plug) | https://www.mcmaster.com/products/portable-temperature-controllers | not priced | filter shows UL/cUL, not per item | no (SPST-NO) | no (McMaster's limit boxes are 120 V only) | 6-20 | yes | Partial, probably the same box as the Tempco |
| **BriskHeat SDXKC (SDX PID, 240 V, K, 6-15 plug)**, Cary #19B643 | https://www.thecarycompany.com/sdx-benchtop-digital-pid-temperature-controller-240v-k-type-sensor-nema-6-15-plug | $650.18 (loaded) | not stated on the page | not stated | no | 6-15 plug | yes, 0-999 F/C | Partial. Its heater output is an **IEC C14** connector (10 A), so the heaters need a C13 lead into a junction box |
| **BriskHeat HL240KC-F (HL101 limit, 240 V, K, manual reset, 15 A)** | catalog: https://www.briskheat.com/cdn/shop/files/hl101_digital_temperature_limit_controller-catalog_1.pdf; seller: The Cary Company #19B690 (page redirected) | $532.43 Cary (snippet); $488.95 Weber Scientific (snippet, page 404); $497 ichome (snippet) | "safety-critical components UL listed/recognized", but not listed as a unit | not stated | **yes**: FM-approved relay module, manual reset, includes its own 10 ft K sensor | 6-15 plug and 6-15 receptacle | yes, 0-999 | Provides the limit |
| **AC Works S1430CB620** (14-30P to 6-15/20R, 1 ft, 20 A breaker) | https://acworks.com/products/s1430cb620-14-30p-dryer-plug-to-6-20-outlet | $49.59 sale (regular $61.99) (loaded) | cETLus | the breaker's pole count is not stated | n/a | yes | n/a | Needed for any 6-15 or 6-20 box |
| Thermomart 240 V kiln panel, 30 A (DTXG PID, 2 SSRs, 2-pole 30 A breaker) | https://www.thermomart.com/pid-temperature-control-panel-fr-240v-electric-kiln-oven-30a-40a-50a-2-hot-lines | $365.00 (loaded) | not stated | probably (2 SSRs), not confirmed | no | no cord (4-wire terminals) | yes | Fails the listing and cutoff requirements |
| Auber KIT-KLN102 (240 V, 30 A kiln kit: SYL-2352P, 40 A SSR, 2-pole 32 A contactor, 2-pole breaker) | https://www.auberins.com/index.php?main_page=product_info&products_id=677 | $394.99 (+$65 wiring kit) (loaded) | not stated | yes (2-pole contactor) | alarm only (adding a SYL-2362 as a latching limit costs $45.25) | no (strain relief, hard-wired) | yes | A kit you wire yourself, so it is really option B |

**Option A as priced (BriskHeat stack):** SDXKC $650.18 + HL240KC-F $532.43 + S1430CB620 $49.59 = **$1,232.20**.

Plug order: wall 14-30R, then the adapter (6-15/20R), then the HL101, then the HL101's 6-15R, then the SDX, then its
C14 output to the heaters. Both BriskHeat boxes are 15 A, against a 5.7 A load. Not priced: a C13 lead plus a small
steel junction box with ceramic terminals to change over to high-temperature wire at the oven.

Tempco version: PCM10079 $1,539 + HL101 + adapter = **$2,121.02**. Here the HL101 goes after the PCM: a 6-15P plugs
into the PCM's 6-20R. This needs the PCM to be configured so the heaters plug into the HL101's 6-15R.

## Option B: DIY box (PLAN.md list)

| Item | Pick | URL | Price seen | Qty | Line total | Meets spec? |
|---|---|---|---:|---:|---:|---|
| Steel enclosure, 12x10x6" (about 300x250x150) | Saginaw SCE-1210ELJ, NEMA 4/12 | https://www.automationdirect.com/adc/shopping/catalog/enclosures_-a-_racks/wall-mount_enclosures/sce-1210elj | $125.00 unit price ($105 in the header) (loaded) | 1 | 125.00 | Yes. The back subpanel is **not** included (sold separately, not priced) |
| DIN rail 35 mm, 1 m, 2-pack | DN-R35S1-2 | https://www.automationdirect.com/adc/shopping/catalog/wiring_solutions/din_rail/din_rail/dn-r35s1-2 | $9.25 (snippet) | 1 | 9.25 | Yes |
| Cord grips / glands | — | — | not priced | 3 | — | to choose |
| 2-pole 10 A breaker, UL 489 | Gladiator GMCBU-2C-10, C curve | https://www.automationdirect.com/adc/shopping/catalog/circuit_protection_-z-_fuses_-z-_disconnects/circuit_breakers_-a-_circuit_protectors/miniature_circuit_breakers_(mcb)/gmcbu-2c-10 | $39.50, 17 in stock (loaded) | 1 | 39.50 | Yes (480Y/277 V rating covers 240 V single phase) |
| 2-pole contactor, 120 V coil, 25 A | Resideo DP2020B5039/U | Zoro (from search; page 403) | $41.35 (snippet) | 1 | 41.35 | Yes per the snippet (25 A resistive). AutomationDirect's WDP30/40-2L-120 are **discontinued**. Carlo Gavazzi GDP251SS120V is $23.55 at Jameco for 5+, single-unit price not loaded |
| SSR 25 A, 480 V, with heatsink | Gefran GRSH-25-48-D-2-0 (DIN, 6-32 VDC in, 24-480 VAC load) | https://www.automationdirect.com/pn/GRSH-25-48-D-2-0 | $87.00, 34 in stock (loaded) | 1 | 87.00 | UL E243386. Genuine 480 V. Zero-cross is not stated on the page; check the datasheet. A heatsink appears to be built in (GRSH); confirm |
| PID controller, K input, SSR output | Auber SYL-2362 | https://www.auberins.com/index.php?main_page=product_info&products_id=106 | $45.25 (loaded) | 1 | 45.25 | Yes (85-260 VAC supply, SSR drive output). Not UL listed |
| Limit controller, latching | Auber SYL-2362 in limit mode ("heater will not be turned on until reset manually") | same as above | $45.25 (loaded) | 1 | 45.25 | Latches, with a 3 A relay to drive the contactor coil. **Not UL or FM listed.** Listed alternative: Tempco TEC16001 (FM/UL/CSA, 1/16 DIN) at $209.95 from https://www.globalindustrial.com/p/tempco-tempcon-prog-90-250v-relay2a-hi-limit-tec-910 (loaded); its latching behaviour is not stated on the page |
| E-stop, NC, twist-release, 40 mm | GCX1131 (metal, 22 mm) | https://www.automationdirect.com/adc/shopping/catalog/pushbuttons_-z-_switches_-z-_indicators/22mm_metal/emergency_stop_pushbuttons_illuminated_-a-_non-illuminated/gcx1131 | $17.50, 797 in stock (loaded) | 1 | 17.50 | Yes |
| 4 ft 14-30P cord, 10/4 | Southwire 9154SW8808 | https://www.platt.com/p/0047637/southwire/dryer-cord-30a-125-250v-4-wire-14-30p-4/029892091545/swc9154sw8808 | $36.62 (snippet) | 1 | 36.62 | Yes, UL listed (snippet). Its ring terminals need a terminal block inside the box |
| 1 A fuse holder, DIN, Midget | Socomec 57010015-1PK | https://www.automationdirect.com/adc/shopping/catalog/circuit_protection_-z-_fuses_-z-_disconnects/fuse_holders/modular_fuse_holders/57010015-1pk | $6.25 (snippet) | 1 | 6.25 | Yes |
| 1 A Midget fuses, 10-pack | Edison MOL1, 250 V fast-acting | https://www.automationdirect.com/adc/shopping/catalog/circuit_protection_-z-_fuses_-z-_disconnects/fuses/general_purpose_-_class_m_(midget)_fuses/mol1 | $44.00 (snippet) | 1 | 44.00 | Yes (you only need 1-2) |
| High-temperature wire, 14 AWG, 200 C, 600 V, 50 ft | AllPoints/Mavrik 253-1161, fibreglass | https://www.allpointsfps.com/253-1161-wirehi-temp-14-gablack50/ | $87.92 (snippet) | 1 | 87.92 | Yes per the snippet. Cheaper option: a 40 ft silicone 14 AWG 200 C kit on Newegg at $38.59 (snippet; listing not confirmed) |
| Ferrule crimper, 22-10 AWG | ProsKit CP-751E | https://www.zoro.com/proskit-crimper-wire-ferrules-awg-22-10-cp-751e/i/G705128532/ | $40.99 (snippet) | 1 | 40.99 | Crimper only; ferrules not priced |
| **Option B electronics** | | | | | **625.88** | plus cord grips and subpanel |

## Mechanical, heat and measurement (shared by A and B)

| # | Item | Seller / URL | Price seen | Qty | Line total | Meets spec? |
|---|---|---|---:|---:|---:|---|
| 1 | 650 W 60 x 245 curved ceramic emitter, 220/240 V | Omega CRB00023: https://www.dwyeromega.com/en-us/curved-faced-ceramic-heaters-1420-f-max-and-1-kw-max/CRB-Series/p/CRB00023 | $62.99 each, qty 1-9 (snippet; page 403) | 2 | 125.98 | Mostly. Same size and wattage; max 624 C (FTE: 750 C); rated 220/240 V, so it does not run 9% over at 240 V. Alternate: CRB10023 at Zot Supply, $56.96, **out of stock, 13-week lead** (loaded): https://zotsupply.com/Omega-CRB10023. RS PRO 650 W 245x60 (#3762701) is listed only on non-US RS sites. No US price found for Ceramicx FTE |
| 2 | Emitter clips | come with Omega/Tempco emitters; they fit a 0.593 x 1.688" slot in 20-22 ga sheet | — | — | 0 | Cut the slots in the liner. CRK00008/CRK00018 brackets: not priced |
| 2 | Ceramic terminal block, 2-pole, 600 V, 20 A, 450 C | Tempco EHD-108-101: https://www.zoro.com/tempco-ceramic-terminal-block-1-14x1-916-in-ehd-108-101/i/G1481934/ | $15.89 (snippet) | 2 | 31.78 | Yes |
| 3 | Ceramic-fibre board, 2300 F, 1" x 24x36, carton of 4 (16-18 pcf) | CeraMaterials: https://www.ceramaterials.com/ceramic-fiber-boards/ | $230.00 per carton (loaded) | 1 | 230.00 | Yes. 4 sheets: 2 for the walls and 2 for the 60 mm floor. Freight is quoted after the order |
| 3 | Ceramic-fibre board, 2300 F, 1/2" x 23.6x23.6 | Simond Store, via https://www.walmart.com/c/kp/ceramic-insulation-board | $64.99 (snippet) | 1 | 64.99 | Yes; density not listed. Alternate: Simond 1" 23.6x35.4 at $114.99 each (snippet) |
| 4 | Liner sheet: 304 stainless, 20 ga (0.036"), 12x24 | Speedy Metals: https://speedymetals.com/p-1915-20ga-0036-304-stainless-steel-sheet-2-finish.aspx | $34.02 each (loaded) | 2 | 68.04 | 304 rather than 430 or aluminised steel, which is fine at 250 C. 12x24 is the largest size, so the liner is in pieces. 430 at Online Metals is $172.63 (snippet, size unclear). I found no small aluminised sheet |
| 5 | 304 woven mesh, 4 mesh, 0.047" wire, 12x12 | eBay: https://www.ebay.com/itm/292556997366 | $31.46 (snippet) | 1 | 31.46 | Yes (opening about 5.2 mm). eBay used as the fallback seller |
| 5 | 1/4" 304 rod, 12" | Speedy Metals: https://www.speedymetals.com/p-1842-14-rd-304-stainless-steel-cold-finished-annealed.aspx | $2.63 (loaded) | 1 | 2.63 | Yes (6.35 mm against 6 mm in the model) |
| 6 | 2040 extrusion, 16" cut | RSP Supply (Tslots 650046): https://www.rspsupply.com/p-696550-tslots-650046-aluminum-extrusion-per-inch-20mm-x-40mm-clear-must-order-cut-charge-per-piece.aspx | $0.45/in + $2.85 cut (loaded) | 2 | 20.10 | Yes (400 mm = 15.75") |
| 6 | 2020 extrusion, 12" cut | RSP Supply (Tslots 650045): https://rspsupply.com/p-245255-tslots-650045-aluminum-extrusion-per-inch-20mm-x-20mm-clear-must-order-cut-charge-per-piece.aspx | $0.27/in + $2.96 cut (loaded) | 2 | 12.40 | 280 mm = 11.02"; trim the extra or order 11". Confirm the 6 mm slot |
| 6 | 20 corner brackets + 40 M5 T-nuts + 40 M5x8 screws | VXB: https://vxb.com/products/pack-of-20-aluminum-profile-2020-series-corner-bra | $18.94 (loaded) | 1 | 18.94 | Yes |
| 7 | K thermocouples, glass braid, exposed bead, mini plug, 480 C, 36", pack of 5 | Omega 5SRTC-GG-K-20-36 via Global Test Supply: https://www.globaltestsupply.com/product/omega-5srtc-series-ready-made-insulated-thermocouple-5srtc-gg-k-20-36 | $117.18 (loaded) | 1 | 117.18 | Yes: 4 for the logger plus the limit sensor (B). Keep the plugs outside the box (rated 220 C). Alternate: Adafruit #270 at $9.95 each (loaded) plus Omega SMPW-K-M plugs at about $5.16 each (snippet), about $60 for 4 |
| 7 | Controller probe, K, 1/8 x 6", ungrounded, mini plug | Dayton 798GE5: https://www.zoro.com/dayton-thermocouple-probe-mini-plug-type-k-798ge5/i/G006600737/ | $68.49 (snippet) | 1 | 68.49 | Yes |
| 8 | 4-channel K logging thermometer | REED R2450SD (4 TC + 2 RTD, SD card): https://www.globalindustrial.com/p/data-logging-thermometer-4-ch-thermocouple-2-ch-rtd | $299.95 (loaded) | 1 | 299.95 | Yes. Comes with 1 probe; an SD card may not be included. Alternate: Extech SDL200 at $469 from Instrumart (loaded; 4 probes and SD included). PerfectPrime TC0520 $229.99 is sold out |
| | **Shared subtotal** | | | | **1,091.94** | board freight not included |

## Open questions for the owner

1. **A or B?** No candidate for A has a confirmed 2-pole switch, and A costs about $600 more. Should A be accepted
   with single-leg switching plus the separate HL101 limit, or should Tempco or BriskHeat be asked whether the relay is
   2-pole? Or should the DIY box (B) be built with its 2-pole contactor and breaker, and checked by an electrician?
2. **Listed limit in B:** keep the Auber SYL-2362 latching limit ($45, not listed), or pay $210 for the FM-approved
   Tempco TEC16001?
3. **Emitter:** accept Omega CRB00023 (240 V, 624 C max, $63, about 8 weeks if not in stock), or ask a Ceramicx
   distributor for an FTE quote? If Omega, update `bought/oven_heater.py` (MAX_TEMP_C, VENDOR).
4. **Liner material:** 304 stainless in 12x24 pieces (in stock, cheap), or a single 430 or aluminised sheet (custom
   cut, about $170+)?
5. **Logger:** REED R2450SD ($300, 1 probe) or Extech SDL200 ($469, 4 probes and SD card)? Or a cheaper Amazon
   4-channel SD logger, whose prices I could not load?
6. **Thermocouples:** Omega 5-pack ($117, 20 AWG, stiff on a PCB) or Adafruit beads plus plugs (about $60)? A finer
   30 AWG Omega version exists but is not priced.
7. **The dryer circuit's breaker size** is still to be confirmed (see PLAN.md). Every option here assumes 30 A.
