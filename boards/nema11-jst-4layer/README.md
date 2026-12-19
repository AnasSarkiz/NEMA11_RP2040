# NEMA11 JST, 4 layers

**Status: routed and checked in software. Not built or hardware-tested.** Order 5 boards first.

NEMA11 version of NEMA14 JST v0.1.28 ([NEMA14 PR #24](https://github.com/AnasSarkiz/NEMA14_RP2040/pull/24), commit 6987647). The schematic, netlist, GPIO map and BOM are identical to it. Only the PCB is new.

**Order only from the current `fab/` files.** The files from 2026-12-17 (commit 88bce6f) had the solder paste for the POWER USB-C shield legs 1.25 mm off.

![Before: NEMA14 JST. After: NEMA11](artifacts/before-after.png)

| | NEMA14 JST | NEMA11 |
|---|---:|---:|
| Board | 31.4 × 31.4 mm | **24.6 × 24.6 mm** |
| Motor face | 35 mm | 28.2 mm |
| USB-C spacing | 12.85 mm, off centre by 1.675 mm | **12.85 mm, centred** (x = ±6.425) |
| Assembly | top only, 97 parts | both sides: 33 top, 64 bottom |
| Trace length | 2135 mm | 807 mm |
| Vias | 321 | 207 (47 are ground stitching) |

## Mechanics

* **Two M2.5 motor screws at (−11.5, −11.5) and (+11.5, −11.5), on the edge opposite the USB ports.** They are full height, with a 2.5 mm radius notch in the board around each.
  * NEMA14 uses a diagonal pair. Here a diagonal would put one screw at the port edge, where it cannot fit: the two USB-C shells are 21.79 mm wide, and only 20.5 mm is free between two M2.5 shanks 23 mm apart.
  * Keepout: 2.8 mm radius around each axis on all layers. No copper, vias or parts. It allows a 4.5 mm screw head with 0.25 mm to the board.
  * Nothing holds the enclosure down at the USB edge. **Give the enclosure a lip or hook there.** The other two motor bolts stay as the manufacturer fitted them.
* **USB-C:** both shells overhang the edge by 0.72 mm, the same as NEMA14. DATA is at −X and POWER at +X.
* **Motor connector:** on the −X edge (on NEMA14 it is at +X).
* **AS5600 (DNP):** bottom side, centred on the shaft. Check the magnet gap against the bottom-side part heights before using it.
* **BOOT pads:** two 1.1 mm round pads at 2.54 mm pitch on the bottom, under the DATA port, for a pogo-pin claw. TP_BOOT is at (−7.90, 8.00) and TP_BOOT_GND at (−5.36, 8.00). Short them while plugging in DATA to force the USB bootloader.
* **All test pads are on the bottom.** Load the first firmware before mounting the board.

## Layout

![All four layers](artifacts/layers.png)

* Inner 1 is one unbroken ground plane. About 19 mm of traces cross it.
* A4988: 10 vias in its thermal pad, sense resistors under the SENSE pins, NTC under the driver.
* RP2040 decoupling capacitors are within 2.0 mm of their pins, many directly underneath.
* USB D− is about 5 mm longer than D+. That is fine at full speed (12 Mbit/s).
* Power traces are 0.3–0.6 mm wherever there is room, with short 0.15–0.25 mm necks at fine-pitch pads.

## Update 2026-12-19: notch for a lid screw

The enclosure lid now has its own M2 screw between the two USB ports (enclosure v2.4). The board got a 2.4 mm wide, 1.85 mm deep notch in the USB edge, centred on x = 0, so the screw passes the board without touching it.

* `LED_G` ran along that edge. It now crosses on inner 2. Two status LED vias moved 0.05 mm. No part and no other signal trace moved.
* Copper stays at least 0.25 mm from the notch. `scripts/notch.py` made the change.

## Update 2026-12-18: NEMA14 v0.1.23 to v0.1.28 carried over

![Before and after](artifacts/update-0128-before-after.png)

| NEMA14 change | Here |
|---|---|
| 9 V at power-up: R_PD_CFG 56 kΩ → 6.8 kΩ (C25917) | Applied |
| SLEEP / PD_GOOD interlock in firmware | Same note, see Bring-up |
| POWER USB-C shield-leg paste was 1.25 mm off | **This board had the same fault. Fixed**, and paste is now part of the checks |
| Flash → BY25Q16ESMIG(R) (C50176342) | Applied |
| Buck inductor → FNR4018S4R7MT (C167806) | Applied |
| C_IO10 clear of D_TVS, R_PG clear of CH224A | Not needed: on this board no two parts are closer than 0.21 mm |
| Small resistors moved in from the board edge | R_STATUS_PD_R and R_BUZZER_PD were already well inside. R_ENABLE was 0.33 mm from the edge and is moved in |
| BOOT pads 1.1 mm at 2.54 mm pitch | Applied, under the DATA port |

The reroute also shortened the crystal's XIN trace from 5.7 to 1.3 mm and USB D− by about 6 mm.

## Checks

| Check | Result |
|---|---|
| Nets connected (exact geometry) | 71/71 |
| Copper closer than 0.15 mm | 0 (minimum 0.154 mm) |
| Narrowest trace | 0.15 mm |
| Copper to board edge | 0.25 mm or more |
| Opens and shorts, rebuilt from the Gerber and drill files only | 0 and 0 |
| Silkscreen on solder-mask openings | 0 mm² |
| Solder paste | all 343 openings on their own pads; 0 mm² outside the mask openings |
| Schematic, netlist and BOM against v0.1.28 | identical |
| 3D model poses | same models; bottom-side rotation matches the 67 comparable parts posed by tscircuit on the two-layer board |

Native `@tscircuit/checks` 0.0.286 leaves 44 findings, all expected:

* 1 trace reported as touching a screw keepout. It is 0.75 mm clear: the check treats the round keepout as a square.
* 39 vias in pads. They include the thermal vias and need filled, capped vias.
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

* Two-sided assembly needs Standard PCBA, which needs edge rails and has a 70 × 70 mm minimum size. Order it panelised or let JLCPCB add rails, and keep rails off the USB edge and the notches.
* **Flash stock is low: JLCPCB showed 101 of BY25Q16ESMIG(R) (C50176342) on 2026-12-18, at $0.36 each.** That covers a prototype batch, not volume. W25Q16JVUXIQ (C2843335) and GD25Q16EEIGR (C2986331) fit the same footprint.
* Other stock seen on 2026-12-17: CH224A 45,727; BZX884-B5V6 21,429; BZX884-B6V8 58,344. The rest were not re-checked for this board. Check them when you order.
* CPL rotations for bottom parts are given as seen from below. Check them in the JLCPCB preview, above all U_PD, U_FLASH, U_ESD, Q_BULK and the diodes.

## Bring-up

* **USB-C PD requests 9 V at power-up** (R_PD_CFG 6.8 kΩ). Firmware then selects 5/9/12/15/20 V over I2C (CH224A register 0x0A).
* **Firmware must hold SLEEP (GPIO9) low until PD_GOOD (GPIO10) reads low**, and drop SLEEP if PD_GOOD goes high. Nothing in hardware enforces this.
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
