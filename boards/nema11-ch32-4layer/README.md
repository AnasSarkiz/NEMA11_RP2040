# NEMA11 version B: CH32X035 + SS8812T, 4 layers

**Status: routed, with firmware, checked in software only. Not built or hardware-tested.** Order 5 boards first.

| | Version A | Version B (this folder) |
|---|---|---|
| Folder | [`nema11-jst-4layer`](../nema11-jst-4layer) | `nema11-ch32-4layer` |
| Controller | RP2040 + flash + crystal | **WCH CH32X035G8R6** |
| Motor driver | A4988 | **Leadpower SS8812T** |
| USB-PD | CH224A chip | built into the CH32X035 |
| 3.3 V supply | buck converter | HT7533-1 linear regulator, as on Seve's NEMA17 |
| Finest step | 1/16 | **1/4** |
| Placed parts | 97 | 68 |
| Trace length | 807 mm | 485 mm |
| Size, USB ports, screws, motor plug, LEDs, enclosure | same | same |

![Before and after](artifacts/seve-match-before-after.png)

The circuit follows [seveibar/nema17-usb-stepper v0.6.3](https://tscircuit.com/seveibar/nema17-usb-stepper?version=0.6.3#pcb), with the same chips, packages and GPIO map.

The schematic is split into seven A4 sheets, in the same style as the NEMA14 JST board: a header and footer on each sheet, sections with a short description, and design notes next to the parts they explain.

| Sheet | Contents |
|---|---|
| 1 Power & USB-PD | PD port, fuse, SS34, SMAJ22CA, bulk capacitors, VBUS sense, HT7533-1 3.3 V supply, power LED |
| 2 Programming & USB | data port, boot button, test pads |
| 3 Controller | CH32X035, decoupling, reset, NTC |
| 4 Stepper motor driver | SS8812T, charge pump, motor connector |
| 5 Current limit & sense | VREF dividers and sense resistors, both phases |
| 6 Status LED & buzzer | RGB LED, buzzer and its MOSFET |
| 7 Shaft encoder | AS5600 angle sensor, fitted |

![Schematic, all sheets](artifacts/schematic.png)

Single sheets: [1](artifacts/schematic-sheet-1.png) [2](artifacts/schematic-sheet-2.png) [3](artifacts/schematic-sheet-3.png) [4](artifacts/schematic-sheet-4.png) [5](artifacts/schematic-sheet-5.png) [6](artifacts/schematic-sheet-6.png) [7](artifacts/schematic-sheet-7.png). `scripts/schfix.py` (run by the build) centres each sheet frame and turns the few wires that would cross a whole sheet into net labels.

## Update 2026-12-21 (2): same parts and connections as Seve's NEMA17

The board now uses the parts and connections of [seveibar/nema17-usb-stepper v0.6.3](https://tscircuit.com/seveibar/nema17-usb-stepper?version=0.6.3#pcb) wherever they fit. Kept on purpose: the 0.66 A current limit, our USB-C and motor connectors (so the enclosure is unchanged) and the red power LED.

* **3.3 V:** HT7533-1 linear regulator again, fed from either port through two 1N4148W diodes, with 1 uF in and 10 uF out, as on Seve's board. The buck converter is gone.
* **Motor supply:** SS34 blocking diode (3 A) and SMAJ22CA surge diode, as on Seve's board.
* **Boot button:** TS-1187A push button between D+ and 3.3 V through 1 k, as on Seve's board. The two bottom BOOT/DP pads are gone.
* **Status LED:** NH-B1515RGBA-GF common-anode RGB LED with 330 ohm resistors, as on Seve's board.
* **USB data protection:** USBLC6 removed, as on Seve's board.
* **20 V:** still supported. SMAJ22CA stands off 22 V, SS8812T is rated 38 V, HT7533-1 30 V, the bulk capacitor 35 V and the motor capacitors 50 V. Firmware 0.1.1 offers 9, 12, 15 and 20 V.
* Built with tscircuit 0.0.3379. Connectors, chips, current-sense resistors and test pads stayed in place; the changed parts were placed again and the board re-routed.

The regulator turns the extra voltage into heat. At 20 V with about 15 mA of logic load that is about 0.25 W, roughly a 30 C rise for a SOT-89 on this small board, and about 0.5 W while the buzzer sounds. 12 or 15 V runs cooler. The NTC sits by the driver, not the regulator, so check the regulator's temperature on the first board.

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
| Bulk capacitor | 100 uF, 6.3 mm | 47 uF / 35 V, 5 mm | the 6.3 x 7.7 mm can does not fit next to the MCU |
| Buzzer | PKMCS0909 9 mm piezo, straight from the MCU through 330 ohm | MLT-5020 5 mm buzzer with transistor and 100 ohm | the 9 mm piezo does not fit on either side next to the encoder; no 5 mm piezo exists, the 5 mm parts are all magnetic and need a transistor. 100 ohm keeps the regulator load down |
| Thermistor | LCSC C95939 | NCP15XH103F03RC (C77131), 10 k | C95939 is no longer listed at LCSC |
| Status LED, motor capacitors, diodes, TVS, boot button, regulator, USB protection | | same as Seve's | |
| Power LED | none | red LED + 330 ohm | kept on request |
| Connectors | | TYPE-C-31-M-12 x 2, JST SH 4-pin | kept so the enclosure fits |

## Shaft encoder (fitted)

The AS5600 magnetic angle sensor (U_ENCODER, LCSC C499458 AS5600-ASOT, the tape-and-reel version of AS5600-ASOM) and its 100 nF and 1 uF capacitors are now assembled. The board is assembled on both sides anyway, so they add only the part cost. It sits on the bottom side on the motor axis and talks I2C (address 0x36) on PC18/PC19, the same pins as SWD, with 5.1 k pull-ups. It needs a diametric magnet on the rear shaft end of the motor. The firmware does not read it yet.

## Power

* **The motor port needs a USB-C PD supply with 9, 12, 15 or 20 V. 12 V or more is better.** 20 V gives more torque at high speed; the current limit is the same at every voltage. At 21 V (20 V + 5 %) the surge diode SMAJ22CA is still below its 22 V stand-off. The SS8812T may need up to 8.2 V to start, and at 9 V the fuse and diode leave only about 0.4 V spare.
* Plain 5 V powers the logic but cannot run the motor.
* DATA alone powers the logic, for flashing and testing.

## Layout

![All four layers](artifacts/layers.png)

* Inner 1 is an unbroken ground plane. No trace crosses it.
* Nine vias under the SS8812T carry its heat into the ground copper.
* Trace resistance (`artifacts/power-paths.txt`): supply to driver 15 and 25 mOhm, motor outputs 10 to 28 mOhm (under 20 mV at 0.66 A).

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

First flash: PWR and motor unplugged, hold the **BOOT button** while plugging in DATA, then run `wchisp info`. It must say CH32X035G8R6. After that, `python3 flash.py nema11.bin` updates over USB.

## Checks

| Check | Result |
|---|---|
| Nets connected (exact geometry) | 55/55 |
| Copper closer than 0.15 mm | 0 (minimum 0.154 mm) |
| Opens and shorts, rebuilt from the Gerber and drill files only | 0 and 0 |
| Chip pins, connectors, diodes, LEDs and capacitor polarity (`scripts/polarity.py`) | 102 pads, 0 errors |
| Solder paste | all 243 openings on their own pads |
| Silkscreen on solder-mask openings | 0 mm2 |
| Enclosure v2.4 and v2.5 ([PR #3](https://github.com/AnasSarkiz/NEMA11_RP2040/pull/3)), with the suppliers' 3D models (boxes for the new parts) | no collisions; smallest gap 0.2 mm, the 47 uF capacitor 0.4 mm under the lid |
| Firmware | builds (15 KB of 62 KB), host tests pass |

The polarity check exists because it caught a real fault: tscircuit numbers diode pins by pad order, and four diodes came out reversed in the first layout. They are fixed here.

Native `@tscircuit/checks` 0.0.286 leaves 17 findings, all expected: 14 vias in pads (filled and capped), the 2 USB-C overhangs, and one ground trace reported in a motor-screw keepout. That keepout is a 2.8 mm circle; the check tests its square outline. The trace is 3.8 mm from the screw centre, and `scripts/verify.py` finds no copper inside the circle.

## Ordering (JLCPCB)

| Setting | Value |
|---|---|
| Layers / thickness | 4 / 1.6 mm |
| Finish | ENIG |
| Via covering | **Epoxy filled & capped (required)** |
| Min trace / space | 0.15 / 0.15 mm |
| Vias | 0.3 mm hole, 0.45 mm pad |
| Assembly | **Standard PCBA, both sides**, 20 parts top and 48 bottom |

* LCSC stock seen on 2026-12-21: SS34 (C2891718) 37,460; SMAJ22CA (C2842387) 4,960; 1N4148W (C81598) about 1.58 million; TS-1187A (C318884) over 370,000; NH-B1515RGBA-GF (C52212029) 109,200; HT7533-1 (C347186) 219,340; 1 uF 50 V 0603 (C7472958) 294,900; 10 uF 0603 (C33546003) 241,250; 100 ohm 0603 (C22775) over 4 million. Earlier: SS8812T-ET-TP 2,261, CH32X035G8R6 704. Confirm the BOM in JLCPCB before paying.
* In the JLCPCB preview, check pin 1 of U_MCU and U_DRV and the direction of every diode and LED. The SS34, 1N4148W, SMAJ22CA, boot button and RGB LED use generic land patterns here (the supplier model server was blocked), so check their rotation especially.

## Bring-up, in this order

1. Motor and PWR unplugged. Check for a short between VMOTOR (C_BULK +) and GND.
2. Plug in DATA. Check 3.3 V on the 3V3 pad, then flash.
3. In the app, check the temperature, Identify (LED) and Test buzzer.
4. Plug in PWR with a 12 V PD supply, motor still off. The LED turns from yellow to green once 12 V is selected and confirmed.
5. Power off, connect the motor, start with `set_current` 200 and a slow jog.
6. Measure winding current before going higher, and watch the temperature: this board is smaller than the NEMA17 one.

Still unproven until hardware exists: USB-PD negotiation, current accuracy below 1 V VREF, temperatures, and motor direction.

## Reproduce

`index.circuit.tsx` (tscircuit 0.0.3379) is the source. `layout/` holds the placement and routes. `sh scripts/all.sh` rebuilds `index.circuit.json` and runs every check; `scripts/fabfiles.py` writes `fab/`.
