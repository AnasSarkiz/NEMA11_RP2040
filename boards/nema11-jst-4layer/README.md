# NEMA11 JST, 4 layers

**Status: routed and checked in software. Not built or hardware-tested.** Order 5 boards first.

NEMA11 version of [NEMA14 JST v0.1.22](https://github.com/AnasSarkiz/NEMA14_RP2040/tree/f0ca0bf82920d477f5e32161493d6855c80d2223/studies/nema14-jst-two-pcb-holes). The schematic, netlist, GPIO map and BOM are identical to it. Only the PCB is new.

![Before: NEMA14 JST. After: NEMA11](artifacts/before-after.png)

| | NEMA14 JST v0.1.22 | NEMA11 |
|---|---:|---:|
| Board | 31.4 × 31.4 mm | **24.6 × 24.6 mm** |
| Motor face | 35 mm | 28.2 mm |
| USB-C spacing | 12.85 mm, off centre by 1.675 mm | **12.85 mm, centred** (x = ±6.425) |
| Assembly | top only, 97 parts | both sides: 35 top, 62 bottom |
| Trace length | 2135 mm | 773 mm |
| Vias | 321 | 206 (51 are ground stitching) |

## Mechanics

* **Motor screws: 4 × M2.5 at (±11.5, ±11.5), with their heads under the board.** Two USB-C shells at 12.85 mm are 21.79 mm wide, and only 20.5 mm is free between two M2.5 shanks 23 mm apart. Full-height screws at the port edge are therefore impossible.
  * Screw the enclosure base to the motor first, then fit the board above the heads. The board must come out to reach the screws.
  * There are no corner notches and no mounting holes. The enclosure holds the board by its edges.
  * Bottom keepout: 2.45 mm radius around each screw axis (4.5 mm head + 0.2 mm). It has no parts, traces, vias or ground fill. **The exception is one USB shell leg (GND) per port corner, which sits above a head.** Leave an air gap or add insulation there.
  * Suggested starting point: at least 3.5 mm from the surface the board sits over to the board's underside. Confirm it against the real screw heads, the buzzer height and the USB leg length.
* **USB-C:** both shells overhang the edge by 0.72 mm, the same as NEMA14. DATA is at −X and POWER at +X.
* **Motor connector:** on the −X edge (on NEMA14 it is at +X).
* **AS5600 (DNP):** bottom side, centred on the shaft. Check the magnet gap against the bottom-side part heights before using it.
* **Test pads and BOOT pads are on the bottom.** Load the first firmware before mounting the board.

## Layout

![All four layers](artifacts/layers.png)

* Inner 1 is one unbroken ground plane. About 16 mm of traces cross it.
* A4988: 10 vias in its thermal pad, sense resistors directly under the SENSE pins, NTC under the driver.
* RP2040 decoupling capacitors are within 2 mm of their pins, many directly underneath.
* Power traces are 0.3–0.6 mm wherever there is room, with short 0.15–0.25 mm necks at fine-pitch pads.

## Checks

| Check | Result |
|---|---|
| Nets connected (exact geometry) | 71/71 |
| Copper closer than 0.15 mm | 0 (minimum 0.154 mm) |
| Narrowest trace | 0.15 mm |
| Copper to board edge | 0.25 mm or more |
| Opens and shorts, rebuilt from the Gerber and drill files only | 0 and 0 |
| Silkscreen on solder-mask openings | 0 mm² |
| Schematic, netlist and BOM against v0.1.22 | identical |
| 3D model poses | same models; bottom-side rotation matches the 67 comparable parts posed by tscircuit on the two-layer board |

Native `@tscircuit/checks` 0.0.286 leaves 47 findings, all expected:

* 43 vias in pads. They include the thermal vias and need filled, capped vias.
* 2 USB-C overhangs (by design).
* 2 courtyard overlaps between bottom-side 0402-size parts and J_DATA's shell legs. The pads are at least 0.217 mm apart.

## Ordering (JLCPCB)

| Setting | Value |
|---|---|
| Layers / thickness | 4 / 1.6 mm |
| Finish | ENIG |
| Via covering | **Epoxy filled & capped (required)** |
| Min trace / space | 0.15 / 0.15 mm |
| Vias | 0.3 mm hole, 0.45 mm pad |
| Assembly | **Standard PCBA, both sides** |

* Two-sided assembly needs Standard PCBA, which needs edge rails and has a 70 × 70 mm minimum size. Order it panelised or let JLCPCB add rails, and keep rails off the USB edge.
* Stock on JLCPCB, 2026-12-17: CH224A 45,727; BZX884-B5V6 21,429; BZX884-B6V8 58,344. The other parts were not re-checked for this board. Check them when you order.
* CPL rotations for bottom parts are given as seen from below. Check them in the JLCPCB preview, above all U_PD, U_FLASH, U_ESD, Q_BULK and the diodes.

## Bring-up

* The motor current is unchanged at 0.351 A per phase (VREF 0.67 V). The 11HS12-0674S is rated 0.67 A. Check the A4988 temperature with TEMP_NTC before raising it: this board has less copper than NEMA14.
* The inrush and surge notes in the NEMA14 README still apply.

## Reproduce

Run from this folder. Needs Python 3 (shapely, matplotlib, gerbonara, cairosvg, opencv-python), g++, and Node with `circuit-json-to-gerber` 0.0.119 and `@tscircuit/checks`.

```sh
python3 scripts/build.py layout/placement.txt layout/routes.txt index.circuit.json
python3 scripts/verify.py index.circuit.json
node scripts/fab.mjs index.circuit.json /tmp/gbr
python3 scripts/readback.py /tmp/gbr index.circuit.json
python3 scripts/fabfiles.py
```

`extract.py`, `mkplace.py` + `place.cpp`, `mkroute.py` + `route.cpp` and `finish.py` made the placement and the routes.
