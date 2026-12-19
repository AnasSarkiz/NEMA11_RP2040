# NEMA11 JST enclosure, v2.4

**Status: checked in CAD and simulation. Not printed or load-tested.** Print one set and check the fit first.

![Enclosure](enclosure.png)

[Exploded view](exploded.png) · [Download page](https://anassarkiz.github.io/NEMA11_RP2040/)

A two-part cap on the back of a StepperOnline 11HS12-0674S. It keeps the motor's 28.2 mm square and adds 13.2 mm of length. It fits both NEMA11 boards (RP2040 + A4988, and CH32X035 + SS8812T) from the versions with the lid-screw notch on.

## New in v2.4

* **Lid screw:** one M2 × 12 mm self-tapping screw between the USB ports holds the lid to the base. It passes a notch in the board edge and bites 4.3 mm into the base. No nut, no insert.
* 0.25 mm of room under the USB shells (was 0.05 mm), and more room around the buzzer.

## What holds what

* **USB ports, up and down:** base supports under the board, lid blocks on the USB shells (0.2 mm ribs that squeeze).
* **Board, in and out:** base walls at its edges, about 0.05 mm play.
* **Lid to base at the USB end:** the M2 screw, plus two tabs that drop in and slide 0.8 mm towards the ports. The tabs line the lid up before the screw goes in.
* **Base to motor at the USB end:** two short bolts, hidden under the board.
* **Lid, base and motor at the other end:** two long bolts through the board's notches.

## Open base

The base is an open frame with no floor, following the two-piece NEMA14 v0.1.29 enclosure: a 2.2 mm rim around the edge and nothing between the encoder and the motor. The nearest plastic is 6.2 mm from the encoder. Unlike the NEMA14 frame, it keeps board supports under the USB ports and along the rear edge, and the side walls that lock the lid. All bottom test pads, BOOT included, can be reached from below before the motor is fitted.

* The shaft end sits 3.0 mm below the motor's flat back, in a recess about 7 mm wide.
* Magnet: 6 mm across, diametrically magnetised, glued centred on the shaft end. It must turn without touching the bearing ring.
* Gap to the chip with 0.1 mm of glue: 3.2 mm for a 2.5 mm thick magnet, 2.7 mm for 3 mm, 1.7 mm for 4 mm. The AS5600 wants 0.5 to 3 mm, so use 3 or 4 mm.
* The AS5600 is not fitted by default (DNP in the board's BOM). Add it to the order to use the encoder.

## Parts

| Part | Qty | Notes |
|---|---:|---|
| Base, lid | 1 each | SLS/MJF nylon or resin. Walls are 0.4–0.5 mm next to the short bolts |
| Lid screw | 1 | M2 × 12 mm, self-tapping for plastic, flat-bottomed head up to Ø3.8 mm. Pilot hole in the base is Ø1.6 mm |
| Short bolt | 2 | original motor bolt length + 1.9 mm, head Ø4 mm or smaller |
| Long bolt | 2 | original length + 14 mm, head Ø4.5 mm |
| Small washer | 2 | under the long bolt heads, outer Ø5 mm, 0.5 mm thick |
| Short sleeve, metal | 2 | Ø3.5 × 1.8 mm, bore 2.64 mm |
| Long sleeve, metal | 2 | Ø4.0 × 13.4 mm, bore 2.64 mm |

**Measure an original rear bolt before buying anything.** The thread and length are not in the motor data. M2.5 and the drawn 21.5 mm length are assumptions. The bolts also hold the motor together, which is why the sleeves are metal.

## Quick fit-test prints (`stl-simple/`)

![Simple parts](simple.png)

* `pcb-simple`: one piece, flat underside. A 1.6 mm sheet with plain blocks for the USB ports, the motor connector and the tallest part. It leaves out the bottom-side parts.
* `motor-simple`: motor body, 31.5 mm, with four Ø2.8 mm holes right through. `motor-simple-short` is the last 12 mm only.
* Real board with parts, for reference: 24.6 mm wide, 25.3 mm long including the USB overhang, 9.0 mm high.

The real motor's holes are not through holes with clearance. These are only for checking fit and alignment.

## Assembly

1. Load the first firmware. The BOOT pads are closed in afterwards.
2. Take out the two motor bolts on the USB side only. They may have thread lock.
3. Put the base on, over the other two bolt heads. Fit the short sleeves and short bolts and tighten them.
4. Take out the two remaining original bolts through the base. The motor has always kept two bolts.
5. Drop in the board. Lower the lid and slide it towards the ports.
6. Push in the long sleeves, then fit the washers and long bolts.
7. Drive in the lid screw. It cuts its own thread, so stop as soon as it feels snug. Plug in the motor cable.

## Checks

`enclosure.py` (shapes and assembly path), `fit_check.py` (gaps, using the suppliers' part models), `stress_check.py` (finite elements).

| Check | Result |
|---|---|
| Overlaps: case against board, parts, bolts, motor | none, apart from the 0.20 mm rib squeeze on the USB shells |
| Lid path: lower, then slide 0.8 mm | free |
| Lid screw to board / USB shell / status LED | 0.20 / 0.96 / 1.10 mm |
| Widest plugs USB-C allows (12.35 × 6.5 mm) | fit, 0.50 mm between them |
| 20 N up at the USB ports, PA12 nylon: lid lift | 0.02 mm (0.32 mm without the screw) |
| Same load: force on the two tabs | 6 N (22 N without the screw) |
| Lid screw pull-out, estimate | 380 N in SLS nylon, 170 N in FDM plastic |

Refining the mesh changed the lift by 3% or less. The peak stress is at a sharp corner of the tabs and still rose with the finer mesh (49 to 60 MPa without the screw, 14 to 16 MPa with it), so read it as about four times lower, not as an exact value. The stress check is linear and leaves out print layers, creep and impact. The "before" case has the tabs only. The CH32X035 board has no supplier model for five parts, so those are plain boxes at nominal height.

`python3 export.py` and `python3 simple.py` write the print files. `fit_check.py` needs `PART_MODELS` set to a folder of the supplier OBJ files, and both board folders present. Run everything from this folder (needs cadquery, trimesh, rtree, gmsh, scikit-fem, pypardiso).
