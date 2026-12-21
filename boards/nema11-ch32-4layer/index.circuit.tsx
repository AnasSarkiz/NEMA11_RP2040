// NEMA11 stepper controller: WCH CH32X035 + Leadpower SS8812T.
// Circuit follows seveibar/nema17-usb-stepper v0.6.3; README.md lists every NEMA11 change.
import React from "react"
import footprints from "./src/footprints.json"

type Pt = { pcbX?: number; pcbY?: number }
const F = footprints as Record<string, any>
const n = (s: string) => `net.${s}`
const nets = (c: Record<string, string>) => Object.fromEntries(Object.entries(c).map(([k, v]) => [k, n(v)]))
const cad = (f: any) => f.cad && ({ objUrl: f.cad.model_obj_url, stepUrl: f.cad.model_step_url, pcbRotationOffset: f.cad.rot, modelOriginPosition: f.cad.model_origin_position })
const foot = (k: string) => F[k].elements
// <diode>/<led>: tscircuit numbers the pads in order, and pin1 must be the anode.
// Some supplier footprints list the cathode first, so sort. scripts/polarity.py checks the result.
const pol = (k: string) => ({
  footprint: <footprint>{[...foot(k)].sort((a: any, b: any) => Number(b.port_hints?.[0] === "anode") - Number(a.port_hints?.[0] === "anode")).map((e: any, i: number) => <React.Fragment key={i}>{
    e.type === "pcb_smtpad" ? <smtpad shape="rect" pcbX={e.x} pcbY={e.y} width={e.width} height={e.height} portHints={e.port_hints} />
    : e.type === "pcb_silkscreen_path" ? <silkscreenpath route={e.route} strokeWidth={e.stroke_width} />
    : <courtyardoutline outline={e.outline} />}</React.Fragment>)}</footprint>,
})
const power = (p: string[], g: string[]) => ({ pinAttributes: Object.fromEntries([...p.map((k) => [k, { requiresPower: true }]), ...g.map((k) => [k, { requiresGround: true }])]) as any })
const part = (k: string, jlc?: string, mpn?: string) => ({
  footprint: foot(k), cadModel: cad(F[k]),
  supplierPartNumbers: { jlcpcb: [jlc ?? F[k].jlc] }, manufacturerPartNumber: mpn ?? F[k].mpn,
})
let slot = 0
const grid = () => ({ pcbX: (slot % 9) * 12 - 48, pcbY: -30 - 10 * Math.floor(slot++ / 9) }) // layout/placement.txt holds the real positions

const R = ({ name, v, jlc, mpn, a, b, x, y, k = "R_CC1", rot = 0 }: any) =>
  <resistor name={name} resistance={v} tolerance="1%" {...part(k, jlc, mpn)} {...grid()} schX={x} schY={y} schRotation={rot} connections={nets({ pin1: a, pin2: b })} />
const C = ({ name, v, jlc, mpn, a, b = "GND", x, y, k = "C_CP", max, dnp }: any) =>
  <capacitor name={name} capacitance={v} maxVoltageRating={max} doNotPlace={dnp} {...part(k, jlc, mpn)} {...grid()} schX={x} schY={y} schRotation={-90} connections={nets({ pin1: a, pin2: b })} />
const c100n = { v: "100nF", jlc: "C1525", mpn: "CL05B104KO5NNNC" }, c100n50 = { v: "100nF", max: 50 }
const c1u = { v: "1uF", jlc: "C52923", mpn: "CL05A105KA5NQNC" }, c1u50 = { v: "1uF", k: "C_PD", max: 50, jlc: "C7472958", mpn: "HGC0603R5105K500NTHJ" }, c10n = { v: "10nF", jlc: "C15195", mpn: "CL05B103KB5NNNC" }
const r10k = { v: "10k", jlc: "C25744", mpn: "0402WGF1002TCE" }, r1k = { v: "1k", jlc: "C11702", mpn: "0402WGF1001TCE" }, r5k1 = { v: "5.1k" }, r100k = { v: "100k", jlc: "C25741", mpn: "0402WGF1003TCE" }
const TP = ({ name, net, x, y }: any) =>
  <testpoint doNotPlace name={name} footprintVariant="pad" padDiameter="1.1mm" footprint={foot("TP_GND")} {...grid()} schX={x} schY={y} connections={nets({ pin1: net })} />
// Sheet frame and text, same layout as the NEMA14 JST schematic: 32 x 22 units per A4 sheet, header, two columns, notes, footer
const INK = "#17465b", RULE = "#85929b", SHEETS = 7
const T = ({ t, x, y, s = 0.21 }: any) => <schematictext text={t} schX={x} schY={y} fontSize={s} anchor="left" color={INK} />
const Frame = ({ i, title, sub }: any) => <>
  <T t="NEMA11 CH32" x={1.2} y={21.1} s={0.44} />
  <T t={title} x={12.3} y={21.1} s={0.4} />
  <T t={sub} x={1.2} y={20.35} s={0.24} />
  <schematicline x1={0.8} y1={19.8} x2={31.2} y2={19.8} strokeWidth={0.012} color={RULE} />
  <schematicline x1={0.8} y1={1.7} x2={31.2} y2={1.7} strokeWidth={0.012} color={RULE} />
  <T t="AnasSarkiz  /  CH32X035 + SS8812T motor controller" x={1.2} y={1.05} s={0.23} />
  <T t={`Sheet ${i} / ${SHEETS}   •   A4   •   NEMA11 CH32`} x={21} y={1.05} s={0.23} />
  <T t="24.6 x 24.6 mm four-layer PCB for a NEMA11 motor. Parts and connections follow seveibar/nema17-usb-stepper v0.6.3." x={1.2} y={0.65} s={0.2} />
</>
const Sec = ({ x, t, d, y = 19 }: any) => <><T t={t} x={x} y={y} s={0.31} /><T t={d} x={x} y={y - 0.55} /></>

const mcu = "PC19 PC16 PC17 PC14 PC15 VDD GND PC3 PA0 PA1 PA2 PA3 PA6 PB0 PA4 PA5 PA7 PB3 PB4 PB1 PB6 PB7 PB8 PB9 PB10 PB11 PB12 PC18".split(" ")
const drv = "CP1 CP2 VCP VMA AOUT1 ISENA AOUT2 BOUT2 ISENB BOUT1 VMB AVREF BVREF GND14 V3P3OUT nRESET nSLEEP nFAULT DECAY APHASE AENBL BENBL BPHASE AI0 AI1 BI0 BI1 GND28 EP".split(" ")
const pins = (l: string[]) => Object.fromEntries(l.map((s, i) => [`pin${i + 1}`, s])) as any
const usbGnd = { GND1: "GND", GND2: "GND", EH1: "GND", EH2: "GND", EH3: "GND", EH4: "GND" }
const usbPins = Object.fromEntries(F.J_DATA.elements.filter((e: any) => e.pin_number).map((e: any) => [`pin${e.pin_number}`, e.port_hints[0]])) as any
const labels = (k: string) => Object.fromEntries(F[k].elements.filter((e: any) => e.pin_number).map((e: any) => [`pin${e.pin_number}`, e.port_hints[0]])) as any
const usbSides = (right: boolean) => ({
  leftSide: { direction: "top-to-bottom" as const, pins: ["VBUS1", "VBUS2", "CC1", "CC2", "DP1", "DP2", "DM1", "DM2"] },
  rightSide: { direction: "top-to-bottom" as const, pins: ["SBU1", "SBU2", "GND1", "GND2", "EH1", "EH2", "EH3", "EH4"] },
})

// Parts as on seveibar/nema17-usb-stepper v0.6.3 (JLCPCB numbers and land patterns from its imports/)
// supplier 3D model from the tscircuit model server, by LCSC number (the same models tscircuit.com shows for these parts)
const lcscModel = (c: string) => ({ objUrl: `https://modelcdn.tscircuit.com/easyeda_models/assets/${c}.obj?cachebust_origin=`, stepUrl: `https://modelcdn.tscircuit.com/easyeda_models/assets/${c}.step?cachebust_origin=` })
const sevDiode = (jlc: string, mpn: string, footprint: string) => ({ cadModel: lcscModel(jlc), pinLabels: { pin1: ["cathode", "neg"], pin2: ["anode", "pos"] } as any, supplierPartNumbers: { jlcpcb: [jlc] }, manufacturerPartNumber: mpn, footprint })
const D1N4148W = () => sevDiode("C81598", "1N4148W", "diode_p3.4699mm_pw1.1mm_ph1mm_rounded0_cyw5.0699mm_cyh2.1mm_cathodepin1")
const ldoPins = { pin1: "GND", pin2: "VIN", pin3: "VOUT", pin4: "TAB" } as any
export default () => (
  <board width="24.6mm" height="24.6mm" layers={4} thickness="1.6mm" routingDisabled schAutoLayoutEnabled={false} schTraceAutoLabelEnabled schMaxTraceDistance={3} minTraceWidth={0.15}>
    {["GND", "V3V3", "VSYS", "DATA_VBUS", "PD_VBUS", "VFUSED", "VMOTOR"].map((s) => <net key={s} name={s} isGroundNet={s === "GND"} isPowerNet={s !== "GND"} />)}

    <schematicsheet name="01 Power & USB-PD" displayName="Power & USB-PD" sheetIndex={0} sheetSize="A4">
      <Frame i={1} title="Power & USB-PD" sub="Motor supply from the PD port, reverse blocking, surge clamp and 3.3 V from either port" />
      <Sec x={0.6} t="USB-C motor power" d="The MCU asks the charger for 9, 12, 15 or 20 V on CC1/CC2; data and SBU contacts unused" />
      <chip name="J_PD" {...part("J_DATA")} pinLabels={usbPins} noConnect={["SBU1", "SBU2", "DP1", "DP2", "DM1", "DM2"]} {...grid()} schX={3.6} schY={14.6} schPinArrangement={usbSides(false)}
      connections={nets({ ...usbGnd, VBUS1: "PD_VBUS", VBUS2: "PD_VBUS", CC1: "PD_CC1", CC2: "PD_CC2" })} />
      <R name="R_PD_CC1" {...r5k1} a="PD_CC1" b="GND" x={8.4} y={16.2} />
      <R name="R_PD_CC2" {...r5k1} a="PD_CC2" b="GND" x={8.4} y={15.2} />
      <fuse name="F_PWR" currentRating="3A" voltageRating="72V" {...part("F_PWR")} cadModel={lcscModel("C52988551")} {...grid()} schX={4.2} schY={11} connections={nets({ pin1: "PD_VBUS", pin2: "VFUSED" })} />
      <diode name="D_BLOCK" schottky {...sevDiode("C2891718", "SS34", "diode_p4mm_pw2mm_ph1.8mm_rounded0_cyw6.5mm_cyh3.15mm_cathodepin1")} {...grid()} schX={7.4} schY={11} connections={nets({ anode: "VFUSED", cathode: "VMOTOR" })} />
      <C name="C_BULK" v="47uF" k="C_BULK" max={35} a="VMOTOR" x={9.8} y={9.6} />
      <C name="C_VM1" {...c1u50} a="VMOTOR" x={11.2} y={9.6} />
      <C name="C_VM2" {...c1u50} a="VMOTOR" x={12.6} y={9.6} />
      <chip name="D_TVS" supplierPartNumbers={{ jlcpcb: ["C2842387"] }} cadModel={lcscModel("C2842387")} manufacturerPartNumber="SMAJ22CA" footprint="smdpads2_p4.3998mm_pw2mm_ph2mm_cyw6.8998mm_cyh3.1mm" pinLabels={{ pin1: "pin1", pin2: "pin2" } as any} {...grid()} schX={14.2} schY={9.6} schRotation={-90} connections={nets({ pin1: "VMOTOR", pin2: "GND" })} />
      <R name="R_VBUS_TOP" {...r100k} a="PD_VBUS" b="VBUS_SENSE" x={3.4} y={7.4} rot={270} />
      <R name="R_VBUS_BOT" {...r10k} a="VBUS_SENSE" b="GND" x={3.4} y={5.6} rot={270} />
      <C name="C_VBUS_SENSE" {...c100n} a="VBUS_SENSE" x={5.4} y={5.6} />
      <T t="VBUS_SENSE: 100k / 10k, 21 V reads 1.91 V on PB0." x={6.6} y={6.6} />
      <T t="F_PWR 3 A fuse. D_BLOCK SS34 (3 A, 40 V). D_TVS SMAJ22CA: 22 V stand-off, so 20 V + 5 % does not clamp." x={0.6} y={3.4} />
      <T t="C_BULK 47 uF / 35 V (Seve: 100 uF, too big here). C_VM1/2 1 uF / 50 V." x={0.6} y={2.9} />
      <Sec x={17} t="3.3 V logic supply" d="HT7533-1 linear regulator (30 V in), fed from either USB-C port through 1N4148W diodes" />
      <diode name="D_VBUS" {...D1N4148W()} {...grid()} schX={19.2} schY={16} connections={nets({ anode: "DATA_VBUS", cathode: "VSYS" })} />
      <diode name="D_VM" {...D1N4148W()} {...grid()} schX={19.2} schY={14.4} connections={nets({ anode: "VFUSED", cathode: "VSYS" })} />
      <C name="C_VSYS" {...c1u50} a="VSYS" x={21.6} y={13.6} />
      <chip name="U_LDO" {...power(["VIN"], ["GND"])} {...part("U_LDO")} pinLabels={ldoPins} {...grid()} schX={24.6} schY={14.6}
      schPinArrangement={{ leftSide: { direction: "top-to-bottom", pins: ["VIN", "TAB"] }, rightSide: { direction: "top-to-bottom", pins: ["VOUT", "GND"] } }}
      connections={nets({ GND: "GND", VIN: "VSYS", TAB: "VSYS", VOUT: "V3V3" })} />
      <C name="C_3V3" v="10uF" k="C_PD" jlc="C33546003" mpn="HGC0603R5106K100NTHJ" a="V3V3" x={27.6} y={13.6} />
      <R name="R_PWR_LED" v="330" jlc="C25104" mpn="0402WGF3300TCE" a="V3V3" b="PWR_LED_A" x={29.8} y={14.8} rot={270} />
      <led name="D_PWR" color="red" {...part("D_PWR")} {...pol("D_PWR")} {...grid()} schX={29.8} schY={12.4} schRotation={-90} connections={nets({ pin1: "PWR_LED_A", pin2: "GND" })} />
      <T t="VSYS = higher of DATA_VBUS and VFUSED, minus one diode drop." x={17} y={9.4} />
      <T t="At 20 V the regulator drops about 17 V: about 0.25 W at 15 mA, more while the buzzer sounds." x={17} y={8.9} />
      <T t="12 or 15 V runs cooler. Check U_LDO temperature on the first boards." x={17} y={8.4} />
      <T t="PD_VBUS = motor port before the fuse    VMOTOR = driver supply    DATA_VBUS = programming USB 5 V" x={0.6} y={2.4} />
    </schematicsheet>

    <schematicsheet name="02 Programming & USB" displayName="Programming & USB" sheetIndex={1} sheetSize="A4">
      <Frame i={2} title="Programming & USB" sub="Data port to the CH32X035 USB, bootloader button and test pads" />
      <Sec x={0.6} t="USB-C data" d="USB 2.0 full speed straight to the MCU (no ESD chip, as on Seve's board); 5.1 k CC pull-downs" />
      <chip name="J_DATA" {...part("J_DATA")} pinLabels={usbPins} noConnect={["SBU1", "SBU2"]} {...grid()} schX={3.6} schY={14.6} schPinArrangement={usbSides(false)}
      connections={nets({ ...usbGnd, VBUS1: "DATA_VBUS", VBUS2: "DATA_VBUS", CC1: "DATA_CC1", CC2: "DATA_CC2", DP1: "USB_DP", DP2: "USB_DP", DM1: "USB_DM", DM2: "USB_DM" })} />
      <R name="R_CC1" {...r5k1} a="DATA_CC1" b="GND" x={8.4} y={16.2} />
      <R name="R_CC2" {...r5k1} a="DATA_CC2" b="GND" x={8.4} y={15.2} />
      <R name="R_DP_PD" {...r100k} a="USB_DP" b="GND" x={26.6} y={13.6} rot={270} />
      <T t="R_DP_PD 100 k keeps D+ low while nothing drives it." x={17} y={11.6} />
      <Sec x={17} t="Boot button" d="Hold SW_BOOT while plugging in DATA: D+ is pulled to 3.3 V through 1 k and the ROM bootloader starts" />
      <R name="R_BOOT" {...r1k} a="V3V3" b="BOOT_SW" x={19.4} y={15.4} />
      <pushbutton name="SW_BOOT" supplierPartNumbers={{ jlcpcb: ["C318884"] }} cadModel={lcscModel("C318884")} manufacturerPartNumber="TS-1187A-B-A-B" footprint="smdpushbutton4_px6mm_py3.7mm_pw1mm_ph0.75mm"
      pinLabels={{ pin1: ["A"], pin2: ["B"], pin3: ["C"], pin4: ["D"] } as any} internallyConnectedPins={[["A", "B"], ["C", "D"]]} {...grid()} schX={23.4} schY={15.4} connections={nets({ A: "BOOT_SW", C: "USB_DP" })} />
      <Sec x={17} y={9.6} t="Test pads (bottom side)" d="SWD/I2C, reset and power for bring-up and programming" />
      <TP name="TP_3V3" net="V3V3" x={18.4} y={7.6} />
      <TP name="TP_GND" net="GND" x={18.4} y={6.2} />
      <TP name="TP_SWDIO" net="SWDIO_SDA" x={23} y={7.6} />
      <TP name="TP_SWCLK" net="SWCLK_SCL" x={23} y={6.2} />
      <TP name="TP_RST" net="RST" x={23} y={4.8} />
    </schematicsheet>

    <schematicsheet name="03 Controller" displayName="Controller" sheetIndex={2} sheetSize="A4">
      <Frame i={3} title="Controller" sub="WCH CH32X035G8R6: USB, USB-PD CC lines, driver control, ADC and status outputs" />
      <Sec x={0.6} t="MCU" d="Pin map as on Seve's NEMA17 v0.6.3; PA7 drives the buzzer transistor" />
      <chip name="U_MCU" {...power(["VDD"], ["GND"])} {...part("U_MCU")} pinLabels={pins(mcu)} {...grid()} schX={8} schY={11}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VDD", "GND", "PC3", "PC16", "PC17", "PC14", "PC15", "PC18", "PC19", "PA0", "PA1", "PA2", "PA7", "PB0"] },
        rightSide: { direction: "top-to-bottom", pins: ["PB10", "PA3", "PB9", "PB8", "PB7", "PB6", "PB1", "PB4", "PB3", "PB11", "PB12", "PA4", "PA5", "PA6"] },
      }}
      connections={nets({ VDD: "V3V3", GND: "GND", PC19: "SWCLK_SCL", PC18: "SWDIO_SDA", PC16: "USB_DM", PC17: "USB_DP", PC14: "PD_CC1", PC15: "PD_CC2", PC3: "RST",
        PA0: "LED_R", PA1: "LED_G", PA2: "LED_B", PA7: "BUZZER_PWM", PA3: "DRV_NFAULT", PB11: "VREF_A_PWM", PB12: "VREF_B_PWM", PB10: "DRV_NSLEEP", PB9: "DRV_APHASE", PB8: "DRV_ENBL", PB7: "DRV_BPHASE",
        PB6: "DRV_AI0", PB1: "DRV_AI1", PB4: "DRV_BI0", PB3: "DRV_BI1", PA4: "ISEN_A_ADC", PA5: "ISEN_B_ADC", PA6: "TEMP_SENSE", PB0: "VBUS_SENSE" })} />
      <Sec x={17} t="Decoupling and reset" d="100 nF + 1 uF on VDD; 100 nF on PC3 (RST)" />
      <C name="C_VDD1" {...c100n} a="V3V3" x={19} y={15.6} />
      <C name="C_VDD2" {...c1u} a="V3V3" x={20.6} y={15.6} />
      <C name="C_RST" {...c100n} a="RST" x={22.6} y={15.6} />
      <Sec x={17} y={11.6} t="Board temperature" d="10 k NTC next to the driver; firmware stops the motor at 75 C" />
      <R name="R_NTC_PU" {...r10k} a="V3V3" b="TEMP_SENSE" x={19.4} y={9.4} rot={270} />
      <R name="TH_NTC" v="10k" k="TH_NTC" a="TEMP_SENSE" b="GND" x={19.4} y={7.4} rot={270} />
      <C name="C_NTC" {...c100n} a="TEMP_SENSE" x={21.6} y={7.4} />
      <T t="TH_NTC: NCP15XH103F03RC (Seve's C95939 is no longer at LCSC)." x={17} y={4.4} />
    </schematicsheet>

    <schematicsheet name="04 Stepper motor driver" displayName="Stepper motor driver" sheetIndex={3} sheetSize="A4">
      <Frame i={4} title="Stepper motor driver" sub="Leadpower SS8812T dual H-bridge, up to 1/4 step, 38 V rated" />
      <Sec x={0.6} t="Driver" d="PHASE/ENBL control; AI0/AI1 and BI0/BI1 set the current steps; DECAY open" />
      <chip name="U_DRV" {...power(["VMA", "VMB"], ["GND14", "GND28", "EP"])} {...part("U_DRV")} pinLabels={pins(drv)} noConnect={["DECAY"]} {...grid()} schX={8} schY={11}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["nSLEEP", "nRESET", "nFAULT", "APHASE", "AENBL", "AI0", "AI1", "BPHASE", "BENBL", "BI0", "BI1", "AVREF", "BVREF", "DECAY", "V3P3OUT"] },
        rightSide: { direction: "top-to-bottom", pins: ["VMA", "VMB", "VCP", "CP1", "CP2", "AOUT1", "AOUT2", "ISENA", "BOUT1", "BOUT2", "ISENB", "GND14", "GND28", "EP"] },
      }}
      connections={nets({ CP1: "CP1", CP2: "CP2", VCP: "VCP", VMA: "VMOTOR", VMB: "VMOTOR", AOUT1: "A_PLUS", AOUT2: "A_MINUS", BOUT1: "B_PLUS", BOUT2: "B_MINUS", ISENA: "ISEN_A", ISENB: "ISEN_B",
        AVREF: "VREF_A", BVREF: "VREF_B", GND14: "GND", GND28: "GND", EP: "GND", V3P3OUT: "DRV_3V3", nRESET: "DRV_NSLEEP", nSLEEP: "DRV_NSLEEP", nFAULT: "DRV_NFAULT",
        APHASE: "DRV_APHASE", AENBL: "DRV_ENBL", BENBL: "DRV_ENBL", BPHASE: "DRV_BPHASE", AI0: "DRV_AI0", AI1: "DRV_AI1", BI0: "DRV_BI0", BI1: "DRV_BI1" })} />
      <Sec x={17} t="Charge pump and motor supply" d="Values as on Seve's board; motor capacitors rated 50 V" />
      <C name="C_CP" {...c10n} max={50} a="CP1" b="CP2" x={18.6} y={15.6} />
      <C name="C_VCP" {...c100n50} a="VCP" b="VMOTOR" x={20.2} y={15.6} />
      <C name="C_VMA" {...c100n50} a="VMOTOR" x={21.8} y={15.6} />
      <C name="C_VMB" {...c100n50} a="VMOTOR" x={23.4} y={15.6} />
      <C name="C_DRV_3V3" {...c1u} a="DRV_3V3" x={25} y={15.6} />
      <R name="R_VCP" v="1M" jlc="C26083" mpn="0402WGF1004TCE" a="VCP" b="VMOTOR" x={19.4} y={12.6} />
      <Sec x={17} y={10.6} t="Motor connector" d="JST SH 4-pin (kept so the enclosure fits)" />
      <chip name="J_MOTOR" {...part("J_MOTOR")} pinLabels={labels("J_MOTOR")} noConnect={["MOUNT1", "MOUNT2"]} {...grid()} schX={20.6} schY={7.6}
      schPinArrangement={{ leftSide: { direction: "top-to-bottom", pins: ["A_PLUS", "A_MINUS", "B_PLUS", "B_MINUS"] }, rightSide: { direction: "top-to-bottom", pins: ["MOUNT1", "MOUNT2"] } }}
      connections={nets({ A_PLUS: "A_PLUS", A_MINUS: "A_MINUS", B_PLUS: "B_PLUS", B_MINUS: "B_MINUS" })} />
    </schematicsheet>

    <schematicsheet name="05 Current limit & sense" displayName="Current limit & sense" sheetIndex={4} sheetSize="A4">
      <Frame i={5} title="Current limit & sense" sub="PWM-set VREF per phase and 0.25 ohm sense resistors read by the ADC" />
      {(["A", "B"] as const).map((p, i) => <React.Fragment key={p}>
        <Sec x={0.6 + 16.4 * i} t={`Phase ${p}`} d={`VREF_${p}: PWM through 30 k / 10 k, filtered by 100 nF. I = VREF / (5 x 0.25 ohm)`} />
        <R name={`R_VREF_${p}_S`} v="30k" jlc="C25776" mpn="0402WGF3002TCE" a={`VREF_${p}_PWM`} b={`VREF_${p}`} x={3.2 + 16.4 * i} y={15.6} />
        <R name={`R_VREF_${p}_G`} {...r10k} a={`VREF_${p}`} b="GND" x={5.6 + 16.4 * i} y={13.8} rot={270} />
        <C name={`C_VREF_${p}`} {...c100n} a={`VREF_${p}`} x={7.4 + 16.4 * i} y={13.8} />
        <R name={`R_ISEN_${p}`} v="0.25" k="R_ISEN" a={`ISEN_${p}`} b="GND" x={3.2 + 16.4 * i} y={8.4} rot={270} />
        <R name={`R_ADC_${p}`} {...r1k} a={`ISEN_${p}`} b={`ISEN_${p}_ADC`} x={5.8 + 16.4 * i} y={9.6} />
        <C name={`C_ADC_${p}`} {...c10n} a={`ISEN_${p}_ADC`} x={8.2 + 16.4 * i} y={8.4} />
      </React.Fragment>)}
      <T t="Full PWM gives VREF = 3.3 V x 10k / 40k = 0.825 V: hardware ceiling 0.66 A peak (NEMA17: 10 k / 10 k, 1.32 A)." x={0.6} y={4.4} />
      <T t="Motor 11HS12-0674S is rated 0.67 A per phase. Firmware default 0.50 A, 0.25 A holding." x={0.6} y={3.9} />
    </schematicsheet>

    <schematicsheet name="06 Status LED & buzzer" displayName="Status LED & buzzer" sheetIndex={5} sheetSize="A4">
      <Frame i={6} title="Status LED & buzzer" sub="RGB status LED and a 4 kHz buzzer, both driven by the MCU" />
      <Sec x={0.6} t="Status LED" d="NH-B1515RGBA-GF, common anode on 3.3 V, 330 ohm per colour (as on Seve's board)" />
      <chip name="D_STATUS" supplierPartNumbers={{ jlcpcb: ["C52212029"] }} cadModel={lcscModel("C52212029")} manufacturerPartNumber="NH-B1515RGBA-GF" pinLabels={{ pin1: ["RED"], pin2: ["_POS"], pin3: ["BLUE"], pin4: ["GREEN"] } as any} {...grid()} schX={4.2} schY={14.2}
      schPinArrangement={{ leftSide: { direction: "top-to-bottom", pins: ["_POS"] }, rightSide: { direction: "top-to-bottom", pins: ["RED", "GREEN", "BLUE"] } }}
      footprint={<footprint>
        <smtpad portHints={["pin1"]} pcbX="0.8001mm" pcbY="-0.399923mm" width="0.8mm" height="0.4mm" shape="rect" />
        <smtpad portHints={["pin4"]} pcbX="0.8001mm" pcbY="0.399923mm" width="0.8mm" height="0.4mm" shape="rect" />
        <smtpad portHints={["pin3"]} pcbX="-0.8001mm" pcbY="0.399923mm" width="0.8mm" height="0.4mm" shape="rect" />
        <smtpad portHints={["pin2"]} pcbX="-0.8001mm" pcbY="-0.399923mm" width="0.8mm" height="0.4mm" shape="rect" />
        <silkscreenpath route={[{ x: -0.762, y: -0.8026 }, { x: 0.762, y: -0.8026 }]} />
        <silkscreenpath route={[{ x: 0.762, y: 0.8027 }, { x: -0.762, y: 0.8027 }]} />
        <courtyardoutline outline={[{ x: -1.45, y: 1 }, { x: 1.45, y: 1 }, { x: 1.45, y: -1 }, { x: -1.45, y: -1 }, { x: -1.45, y: 1 }]} />
      </footprint>}
      connections={nets({ _POS: "V3V3", RED: "LED_R_K", GREEN: "LED_G_K", BLUE: "LED_B_K" })} />
      {(["R", "G", "B"] as const).map((c, i) => <R key={c} name={`R_LED_${c}`} v="330" jlc="C25104" mpn="0402WGF3300TCE" a={`LED_${c}_K`} b={`LED_${c}`} x={8.8} y={15.2 - 1 * i} />)}
      <Sec x={17} t="Buzzer" d="MLT-5020 5 mm magnetic buzzer, switched by an N-MOSFET from PA7 (Seve's 9 mm piezo does not fit)" />
      <R name="R_BUZZER" v="100" k="C_PD" jlc="C22775" mpn="0603WAF1000T5E" a="V3V3" b="BUZZER_P" x={19} y={15.4} rot={270} />
      <C name="C_BUZZER" v="10uF" k="C_BUZZER" a="V3V3" x={17.8} y={15.4} />
      <chip name="BZ1" {...part("BZ1")} pinLabels={{ pin1: "pin1", pin2: "pin2", pin3: "pin3" } as any} noConnect={["pin3"]} {...grid()} schX={23.4} schY={13.6} connections={nets({ pin1: "BUZZER_P", pin2: "BUZZER_SINK" })} />
      <diode name="D_BUZZER" schottky {...part("D_BUZZER")} {...pol("D_BUZZER")} {...grid()} schX={20.8} schY={12.2} schRotation={90} connections={nets({ pin1: "BUZZER_SINK", pin2: "BUZZER_P" })} />
      <chip name="Q_BUZZER" {...part("Q_BUZZER")} pinLabels={{ pin1: "G", pin2: "D", pin3: "S" } as any} {...grid()} schX={25.6} schY={10.4}
      schPinArrangement={{ leftSide: { direction: "top-to-bottom", pins: ["G"] }, rightSide: { direction: "top-to-bottom", pins: ["D", "S"] } }}
      connections={nets({ pin1: "BUZZER_GATE", pin2: "BUZZER_SINK", pin3: "GND" })} />
      <R name="R_BUZZER_GATE" v="100" jlc="C25076" mpn="0402WGF1000TCE" a="BUZZER_PWM" b="BUZZER_GATE" x={20.8} y={9.2} />
      <R name="R_BUZZER_PD" {...r100k} a="BUZZER_GATE" b="GND" x={23} y={7.6} rot={270} />
      <T t="R_BUZZER 100 ohm limits the coil current to about 28 mA peak, to keep the 3.3 V regulator cool." x={17} y={4.4} />
    </schematicsheet>

    <schematicsheet name="07 Shaft encoder" displayName="Shaft encoder" sheetIndex={6} sheetSize="A4">
      <Frame i={7} title="Shaft encoder" sub="AS5600 magnetic angle sensor on the motor axis, bottom side. Fitted (the board is assembled on both sides anyway)" />
      <Sec x={0.6} t="Shaft encoder" d="I2C on the SWD pins (PC18 SDA, PC19 SCL), address 0x36; 3.3 V supply, VDD5V tied to VDD3V3 as the datasheet allows" />
      <chip name="U_ENCODER" {...power(["VDD5V", "VDD3V3"], ["GND"])} {...part("U_ENCODER", "C499458", "AS5600-ASOT")} cadModel={lcscModel("C499458")} pinLabels={labels("U_ENCODER")} noConnect={["OUT", "PGO"]} {...grid()} schX={5} schY={13.4}
      schPinArrangement={{ leftSide: { direction: "top-to-bottom", pins: ["VDD5V", "VDD3V3", "DIR", "GND"] }, rightSide: { direction: "top-to-bottom", pins: ["SDA", "SCL", "OUT", "PGO"] } }}
      connections={nets({ VDD5V: "V3V3", VDD3V3: "V3V3", GND: "GND", DIR: "GND", SDA: "SWDIO_SDA", SCL: "SWCLK_SCL" })} />
      <C name="C_ENCODER" {...c100n} a="V3V3" x={10} y={12.6} />
      <C name="C_ENCODER_BULK" {...c1u} a="V3V3" x={11.6} y={12.6} />
      <R name="R_ENC_SDA" {...r5k1} a="SWDIO_SDA" b="V3V3" x={15} y={14.2} />
      <R name="R_ENC_SCL" {...r5k1} a="SWCLK_SCL" b="V3V3" x={15} y={13.2} />
      <T t="R_ENC_SDA / R_ENC_SCL 5.1 k I2C pull-ups also hold the SWD lines in a known state. Needs a diametric magnet on the motor shaft end." x={0.6} y={8.4} />
    </schematicsheet>
  </board>
)
