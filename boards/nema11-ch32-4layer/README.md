# NEMA11 version B: CH32X035 + SS8812T, 4 layers

**Status: routed, with firmware, checked in software only. Not built or hardware-tested.** Order 5 boards first.

| | Version A | Version B (this folder) |
|---|---|---|
| Folder | [`nema11-jst-4layer`](../nema11-jst-4layer) | `nema11-ch32-4layer` |
| Controller | RP2040 + flash + crystal | **WCH CH32X035G8R6** |
| Motor driver | A4988 | **Leadpower SS8812T** |
| USB-PD | CH224A chip | built into the CH32X035 |
| 3.3 V supply | buck converter | buck converter (AP63200, same as version A) |
| Finest step | 1/16 | **1/4** |
| Placed parts | 97 | 71 |
| Trace length | 807 mm | 480 mm |
| Size, USB ports, screws, motor plug, LEDs, enclosure | same | same |

![Before and after](artifacts/before-after.png)

The circuit follows [seveibar/nema17-usb-stepper v0.6.3](https://tscircuit.com/seveibar/nema17-usb-stepper?version=0.6.3#pcb), with the same chips, packages and GPIO map.

![Schematic](artifacts/schematic.png)

## Update 2026-12-21: buck converter and 20 V

* The HT7533-1 linear regulator is replaced by the AP63200 buck converter from version A (with its 4.7 uH inductor, 10 uF in, 2 x 22 uF out and 47 k / 15 k feedback). The regulator was fed from the motor supply and turned the extra voltage into heat: roughly 0.3 W at 15 V and 0.4 W at 20 V, more with the buzzer on, in a closed case. That was too much for its SOT-89 package.
* The firmware (0.1.1) now offers 20 V as well as 9, 12 and 15 V, and reports it to the Motors app.
* Built with tscircuit 0.0.3379 (core 0.0.2548). Every other part stayed where it was. Only the new parts were placed, then the board was re-routed with the same rules and the lid-screw notch kept clear.

## Update 2026-12-19: notch for a lid screw

The enclosure lid now has its own M2 screw between the two USB ports (enclosure v2.4). The board got a 2.4 mm wide, 1.85 mm deep notch in the USB edge, centred on x = 0. No part and no signal trace moved; only the ground pour and a few ground stitching vias near the edge changed. Copper stays at least 0.25 mm from the notch.

## Current limit for this motor

The 11HS12-0674S is rated **0.67 A per phase** (5.6 ohm).

* I = VREF / (5 x R_ISEN). R_ISEN is 0.25 ohm, as on the NEMA17 board.
* VREF comes from a CH32 PWM pin through **30 k / 10 k** (NEMA17: 10 k / 10 k). Full PWM gives 0.825 V.
* **Hardware ceiling: 0.66 A peak**, against 1.32 A on the NEMA17 board. Firmware cannot go above it, apart from part tolerances (about 5 %).
* **Firmware default: 0.50 A peak, 0.25 A while holding.** Change it with `{"cmd":"set_current","current_ma":400}` (100 to 660, forgotten at restart).
* Below 1 V the SS8812T datasheet allows VREF but says accuracy drops. Measure the real current on the first board.

## Other changes from the NEMA17 v0.6.3 board

| Part | NEMA17 | Here | Why |
|---|---|---|---|
| Bulk capacitor | 100 uF | 47 uF | fits, smaller motor |
| Blocking diode | SS34 | B5819W (1 A) | supply current is under 1 A |
| Surge protection | SMAJ22CA | SMF22A | fits, same 22 V |
| Logic diodes | 1N4148W | 1N4148WS | smaller package |
| Buzzer | FUET-1230, 12 mm | MLT-5020 with transistor and 47 ohm | fits. The resistor limits its current |
| BOOT button | button | two bottom pads, BOOT and DP | no room. Same claw spacing as version A |
| Status LED | NH-B1515 | LTST-C19HE1WT | same as version A |
| USB data protection | none | USBLC6-2SC6 | kept from version A |
| 3.3 V supply | HT7533-1 linear regulator | AP63200 buck, 4.7 uH | the linear regulator burns the motor voltage down to 3.3 V as heat: about 0.4 W at 20 V inside the closed case. The buck takes 3.8 to 32 V and stays cool |

## Power

* **The motor port needs a USB-C PD supply with 9, 12, 15 or 20 V. 12 V or more is better.** 20 V gives more torque at high speed; the current limit is the same at every voltage. At 21 V (20 V + 5 %) the surge diode SMF22A still has about 1 V before it starts to conduct. The SS8812T may need up to 8.2 V to start, and at 9 V the fuse and diode leave only about 0.4 V spare.
* Plain 5 V powers the logic but cannot run the motor.
* DATA alone powers the logic, for flashing and testing.

## Layout

![All four layers](artifacts/layers.png)

* Inner 1 is an unbroken ground plane. No trace crosses it.
* Nine vias under the SS8812T carry its heat into the ground copper.
* Trace resistance (`artifacts/power-paths.txt`): supply to driver 7 and 19 mOhm, motor outputs 12 to 24 mOhm.

## Firmware

`firmware/` is a new SS8812T firmware, version 0.1.1 (adds 20 V). [tscircuit/motorcontrol PR #54](https://github.com/tscircuit/motorcontrol/pull/54) teaches the Motors app to recognise an SS8812T board, but its CH32 firmware is for the NEMA8 with a TMC2209, and I found no SS8812T motor code in that repository. The protocol, USB-PD and safety structure here follow its NEMA8 firmware. The driver, current limit, LED, buzzer and temperature code are new.

* Motion: jog, steps, speed, ramps, hold, at full, half and quarter steps.
* The motor stops on: lost browser (1.5 s), lost motor power, 75 C, a bad temperature reading, or a driver fault.
* Works with the Motors app. `motorcontrol-app.patch` adds the NEMA11 name, 12 V as the default and the right firmware version. Without it the app says "Stepper motor" and wrongly offers an update.

```sh
cd firmware
make deps && make      # needs gcc-riscv64-unknown-elf and libnewlib-dev
make test              # runs the motion and driver code on the PC
wchisp flash nema11.bin
```

First flash: PWR and motor unplugged, short **BOOT** to **DP** while plugging in DATA, then run `wchisp info`. It must say CH32X035G8R6. After that, `python3 flash.py nema11.bin` updates over USB.

## Checks

| Check | Result |
|---|---|
| Nets connected (exact geometry) | 58/58 |
| Copper closer than 0.15 mm | 0 (minimum 0.154 mm) |
| Opens and shorts, rebuilt from the Gerber and drill files only | 0 and 0 |
| Chip pins, connectors, diodes, LEDs and capacitor polarity (`scripts/polarity.py`) | 104 pads, 0 errors |
| Solder paste | all 259 openings on their own pads |
| Silkscreen on solder-mask openings | 0 mm2 |
| Enclosure v2.4 and v2.5 ([PR #3](https://github.com/AnasSarkiz/NEMA11_RP2040/pull/3)), with the suppliers' 3D models | no collisions, both LEDs under their holes |
| Firmware | builds (15 KB of 62 KB), host tests pass |

The polarity check exists because it caught a real fault: tscircuit numbers diode pins by pad order, and four diodes came out reversed in the first layout. They are fixed here.

Native `@tscircuit/checks` 0.0.286 leaves 16 findings, all expected: 14 vias in pads (filled and capped) and the 2 USB-C overhangs.

## Ordering (JLCPCB)

| Setting | Value |
|---|---|
| Layers / thickness | 4 / 1.6 mm |
| Finish | ENIG |
| Via covering | **Epoxy filled & capped (required)** |
| Min trace / space | 0.15 / 0.15 mm |
| Vias | 0.3 mm hole, 0.45 mm pad |
| Assembly | **Standard PCBA, both sides**, 24 parts top and 47 bottom |

* LCSC stock seen on 2026-12-19: SS8812T-ET-TP 2,261 (undated page), **CH32X035G8R6 704**, HT7533-1 over 280,000, 1N4148WS over 500,000. Enough for prototypes. The other new parts (RL12FTNR250, LTC1206-1300TS, 30 k, 1 M, 47 ohm) were not all checked: confirm the BOM in JLCPCB before paying.
* In the JLCPCB preview, check pin 1 of U_MCU and U_DRV and the direction of every diode and LED.

## Bring-up, in this order

1. Motor and PWR unplugged. Check for a short between VMOTOR (C_BULK +) and GND.
2. Plug in DATA. Check 3.3 V on the 3V3 pad, then flash.
3. In the app, check the temperature, Identify (LED) and Test buzzer.
4. Plug in PWR with a 12 V PD supply, motor still off. The LED turns from yellow to green once 12 V is selected and confirmed.
5. Power off, connect the motor, start with `set_current` 200 and a slow jog.
6. Measure winding current before going higher, and watch the temperature: this board is smaller than the NEMA17 one.

Still unproven until hardware exists: USB-PD negotiation, current accuracy below 1 V VREF, temperatures, and motor direction.

## Reproduce

`index.circuit.tsx` (tscircuit 0.0.2764) is the source. `layout/` holds the placement and routes. `sh scripts/all.sh` rebuilds `index.circuit.json` and runs every check; `scripts/fabfiles.py` writes `fab/`.
