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
const T = ({ t, x, y, s = 0.3 }: any) => <schematictext text={t} schX={x} schY={y} fontSize={s} anchor="top_left" />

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
  <board width="24.6mm" height="24.6mm" layers={4} thickness="1.6mm" routingDisabled schAutoLayoutEnabled={false} minTraceWidth={0.15}>
    {["GND", "V3V3", "VSYS", "DATA_VBUS", "PD_VBUS", "VFUSED", "VMOTOR"].map((s) => <net key={s} name={s} isGroundNet={s === "GND"} isPowerNet={s !== "GND"} />)}
    <T t="NEMA11 USB-C STEPPER CONTROLLER  CH32X035 + SS8812T" x={-19} y={14.6} s={0.45} />
    <T t={"Motor 11HS12-0674S: 0.67 A per phase. Hardware ceiling 0.66 A peak = 3.3 V x 10k/(30k+10k) / (5 x 0.25 ohm). SS8812T needs VM of 8.2 V or more: use a 9, 12, 15 or 20 V USB-PD supply. Same circuit and parts as seveibar/nema17-usb-stepper v0.6.3 apart from the current limit, connectors, power LED, NTC part, a 47 uF bulk cap and a 5 mm buzzer with driver (no room for the 100 uF cap or 9 mm piezo)."} x={-19} y={13.9} s={0.22} />

    <T t="DATA USB-C" x={-19} y={12.9} />
    <chip name="J_DATA" {...part("J_DATA")} pinLabels={usbPins} noConnect={["SBU1", "SBU2"]} {...grid()} schX={-15.4} schY={10.4} schPinArrangement={usbSides(false)}
      connections={nets({ ...usbGnd, VBUS1: "DATA_VBUS", VBUS2: "DATA_VBUS", CC1: "DATA_CC1", CC2: "DATA_CC2", DP1: "USB_DP", DP2: "USB_DP", DM1: "USB_DM", DM2: "USB_DM" })} />
    <R name="R_CC1" {...r5k1} a="DATA_CC1" b="GND" x={-10} y={9.4} />
    <R name="R_CC2" {...r5k1} a="DATA_CC2" b="GND" x={-10} y={8.4} />
    <R name="R_DP_PD" {...r100k} a="USB_DP" b="GND" x={-6.2} y={9.4} />
    <R name="R_BOOT" {...r1k} a="V3V3" b="BOOT_SW" x={-6.2} y={8.4} />
    <pushbutton name="SW_BOOT" supplierPartNumbers={{ jlcpcb: ["C318884"] }} cadModel={lcscModel("C318884")} manufacturerPartNumber="TS-1187A-B-A-B" footprint="smdpushbutton4_px6mm_py3.7mm_pw1mm_ph0.75mm"
      pinLabels={{ pin1: ["A"], pin2: ["B"], pin3: ["C"], pin4: ["D"] } as any} internallyConnectedPins={[["A", "B"], ["C", "D"]]} {...grid()} schX={-3.4} schY={8.4} connections={nets({ A: "BOOT_SW", C: "USB_DP" })} />

    <T t="POWER USB-C (USB-PD by the MCU) AND MOTOR SUPPLY" x={-19} y={6.9} />
    <chip name="J_PD" {...part("J_DATA")} pinLabels={usbPins} noConnect={["SBU1", "SBU2", "DP1", "DP2", "DM1", "DM2"]} {...grid()} schX={-15.4} schY={4.4} schPinArrangement={usbSides(false)}
      connections={nets({ ...usbGnd, VBUS1: "PD_VBUS", VBUS2: "PD_VBUS", CC1: "PD_CC1", CC2: "PD_CC2" })} />
    <R name="R_PD_CC1" {...r5k1} a="PD_CC1" b="GND" x={-10} y={5.9} />
    <R name="R_PD_CC2" {...r5k1} a="PD_CC2" b="GND" x={-10} y={4.9} />
    <fuse name="F_PWR" currentRating="3A" voltageRating="72V" {...part("F_PWR")} {...grid()} schX={-10} schY={3.7} connections={nets({ pin1: "PD_VBUS", pin2: "VFUSED" })} />
    <diode name="D_BLOCK" schottky {...sevDiode("C2891718", "SS34", "diode_p4mm_pw2mm_ph1.8mm_rounded0_cyw6.5mm_cyh3.15mm_cathodepin1")} {...grid()} schX={-6.2} schY={3.7} connections={nets({ anode: "VFUSED", cathode: "VMOTOR" })} />
    <chip name="D_TVS" supplierPartNumbers={{ jlcpcb: ["C2842387"] }} cadModel={lcscModel("C2842387")} manufacturerPartNumber="SMAJ22CA" footprint="smdpads2_p4.3998mm_pw2mm_ph2mm_cyw6.8998mm_cyh3.1mm" pinLabels={{ pin1: "pin1", pin2: "pin2" } as any} {...grid()} schX={-10} schY={2.2} connections={nets({ pin1: "VMOTOR", pin2: "GND" })} />
    <C name="C_BULK" v="47uF" k="C_BULK" max={35} a="VMOTOR" x={-6.8} y={1.9} />
    <C name="C_VM1" {...c1u50} a="VMOTOR" x={-5.2} y={1.9} />
    <C name="C_VM2" {...c1u50} a="VMOTOR" x={-3.6} y={1.9} />
    <R name="R_VBUS_TOP" {...r100k} a="PD_VBUS" b="VBUS_SENSE" x={-6.2} y={5.9} />
    <R name="R_VBUS_BOT" {...r10k} a="VBUS_SENSE" b="GND" x={-6.2} y={4.9} />
    <C name="C_VBUS_SENSE" {...c100n} a="VBUS_SENSE" x={-3.2} y={5.4} />

    <T t="3.3 V LOGIC SUPPLY, FROM EITHER PORT (HT7533-1, 30 V IN)" x={-19} y={-0.1} />
    <diode name="D_VBUS" {...D1N4148W()} {...grid()} schX={-16.8} schY={-1.4} connections={nets({ anode: "DATA_VBUS", cathode: "VSYS" })} />
    <diode name="D_VM" {...D1N4148W()} {...grid()} schX={-16.8} schY={-2.6} connections={nets({ anode: "VFUSED", cathode: "VSYS" })} />
    <C name="C_VSYS" {...c1u50} a="VSYS" x={-13.6} y={-2} />
    <chip name="U_LDO" {...power(["VIN"], ["GND"])} {...part("U_LDO")} pinLabels={ldoPins} {...grid()} schX={-10.4} schY={-1.8}
      schPinArrangement={{ leftSide: { direction: "top-to-bottom", pins: ["VIN", "TAB"] }, rightSide: { direction: "top-to-bottom", pins: ["VOUT", "GND"] } }}
      connections={nets({ GND: "GND", VIN: "VSYS", TAB: "VSYS", VOUT: "V3V3" })} />
    <C name="C_3V3" v="10uF" k="C_PD" jlc="C33546003" mpn="HGC0603R5106K100NTHJ" a="V3V3" x={-7.2} y={-2} />
    <led name="D_PWR" color="red" {...part("D_PWR")} {...pol("D_PWR")} {...grid()} schX={-3.6} schY={-2.6} connections={nets({ pin1: "PWR_LED_A", pin2: "GND" })} />
    <R name="R_PWR_LED" v="330" jlc="C25104" mpn="0402WGF3300TCE" a="V3V3" b="PWR_LED_A" x={-3.6} y={-1.4} />

    <T t="MCU" x={-0.6} y={12.9} />
    <chip name="U_MCU" {...power(["VDD"], ["GND"])} {...part("U_MCU")} pinLabels={pins(mcu)} {...grid()} schX={4} schY={8.6}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["VDD", "GND", "PC3", "PC16", "PC17", "PC14", "PC15", "PC18", "PC19", "PA0", "PA1", "PA2", "PA7", "PB0"] },
        rightSide: { direction: "top-to-bottom", pins: ["PB10", "PA3", "PB9", "PB8", "PB7", "PB6", "PB1", "PB4", "PB3", "PB11", "PB12", "PA4", "PA5", "PA6"] },
      }}
      connections={nets({ VDD: "V3V3", GND: "GND", PC19: "SWCLK_SCL", PC18: "SWDIO_SDA", PC16: "USB_DM", PC17: "USB_DP", PC14: "PD_CC1", PC15: "PD_CC2", PC3: "RST",
        PA0: "LED_R", PA1: "LED_G", PA2: "LED_B", PA7: "BUZZER_PWM", PA3: "DRV_NFAULT", PB11: "VREF_A_PWM", PB12: "VREF_B_PWM", PB10: "DRV_NSLEEP", PB9: "DRV_APHASE", PB8: "DRV_ENBL", PB7: "DRV_BPHASE",
        PB6: "DRV_AI0", PB1: "DRV_AI1", PB4: "DRV_BI0", PB3: "DRV_BI1", PA4: "ISEN_A_ADC", PA5: "ISEN_B_ADC", PA6: "TEMP_SENSE", PB0: "VBUS_SENSE" })} />
    <C name="C_VDD1" {...c100n} a="V3V3" x={-0.2} y={5} />
    <C name="C_VDD2" {...c1u} a="V3V3" x={1.4} y={5} />
    <C name="C_RST" {...c100n} a="RST" x={3} y={5} />
    <R name="R_NTC_PU" {...r10k} a="V3V3" b="TEMP_SENSE" x={6.2} y={5.4} />
    <R name="TH_NTC" v="10k" k="TH_NTC" a="TEMP_SENSE" b="GND" x={6.2} y={4.5} />
    <C name="C_NTC" {...c100n} a="TEMP_SENSE" x={8.8} y={5} />

    <T t="MOTOR DRIVER" x={10.4} y={12.9} />
    <chip name="U_DRV" {...power(["VMA", "VMB"], ["GND14", "GND28", "EP"])} {...part("U_DRV")} pinLabels={pins(drv)} noConnect={["DECAY"]} {...grid()} schX={15} schY={8.4}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: ["nSLEEP", "nRESET", "nFAULT", "APHASE", "AENBL", "AI0", "AI1", "BPHASE", "BENBL", "BI0", "BI1", "AVREF", "BVREF", "DECAY", "V3P3OUT"] },
        rightSide: { direction: "top-to-bottom", pins: ["VMA", "VMB", "VCP", "CP1", "CP2", "AOUT1", "AOUT2", "ISENA", "BOUT1", "BOUT2", "ISENB", "GND14", "GND28", "EP"] },
      }}
      connections={nets({ CP1: "CP1", CP2: "CP2", VCP: "VCP", VMA: "VMOTOR", VMB: "VMOTOR", AOUT1: "A_PLUS", AOUT2: "A_MINUS", BOUT1: "B_PLUS", BOUT2: "B_MINUS", ISENA: "ISEN_A", ISENB: "ISEN_B",
        AVREF: "VREF_A", BVREF: "VREF_B", GND14: "GND", GND28: "GND", EP: "GND", V3P3OUT: "DRV_3V3", nRESET: "DRV_NSLEEP", nSLEEP: "DRV_NSLEEP", nFAULT: "DRV_NFAULT",
        APHASE: "DRV_APHASE", AENBL: "DRV_ENBL", BENBL: "DRV_ENBL", BPHASE: "DRV_BPHASE", AI0: "DRV_AI0", AI1: "DRV_AI1", BI0: "DRV_BI0", BI1: "DRV_BI1" })} />
    <C name="C_CP" {...c10n} max={50} a="CP1" b="CP2" x={11} y={3.6} />
    <C name="C_VCP" {...c100n50} a="VCP" b="VMOTOR" x={12.6} y={3.6} />
    <C name="C_VMA" {...c100n50} a="VMOTOR" x={14.2} y={3.6} />
    <C name="C_VMB" {...c100n50} a="VMOTOR" x={15.8} y={3.6} />
    <C name="C_DRV_3V3" {...c1u} a="DRV_3V3" x={17.4} y={3.6} />
    <R name="R_VCP" v="1M" jlc="C26083" mpn="0402WGF1004TCE" a="VCP" b="VMOTOR" x={12.4} y={1.9} />
    <chip name="J_MOTOR" {...part("J_MOTOR")} pinLabels={labels("J_MOTOR")} noConnect={["MOUNT1", "MOUNT2"]} {...grid()} schX={20.6} schY={9}
      schPinArrangement={{ leftSide: { direction: "top-to-bottom", pins: ["A_PLUS", "A_MINUS", "B_PLUS", "B_MINUS"] }, rightSide: { direction: "top-to-bottom", pins: ["MOUNT1", "MOUNT2"] } }}
      connections={nets({ A_PLUS: "A_PLUS", A_MINUS: "A_MINUS", B_PLUS: "B_PLUS", B_MINUS: "B_MINUS" })} />

    <T t="CURRENT LIMIT AND SENSE" x={-0.6} y={2.9} />
    {(["A", "B"] as const).map((p, i) => <React.Fragment key={p}>
      <R name={`R_VREF_${p}_S`} v="30k" jlc="C25776" mpn="0402WGF3002TCE" a={`VREF_${p}_PWM`} b={`VREF_${p}`} x={1} y={1.7 - 3.4 * i} />
      <R name={`R_VREF_${p}_G`} {...r10k} a={`VREF_${p}`} b="GND" x={1} y={0.7 - 3.4 * i} />
      <C name={`C_VREF_${p}`} {...c100n} a={`VREF_${p}`} x={3.8} y={1.2 - 3.4 * i} />
      <R name={`R_ISEN_${p}`} v="0.25" k="R_ISEN" a={`ISEN_${p}`} b="GND" x={6.6} y={1.7 - 3.4 * i} />
      <R name={`R_ADC_${p}`} {...r1k} a={`ISEN_${p}`} b={`ISEN_${p}_ADC`} x={6.6} y={0.7 - 3.4 * i} />
      <C name={`C_ADC_${p}`} {...c10n} a={`ISEN_${p}_ADC`} x={9.4} y={1.2 - 3.4 * i} />
    </React.Fragment>)}

    <T t="STATUS LED AND BUZZER" x={10.4} y={0.7} />
    <chip name="D_STATUS" supplierPartNumbers={{ jlcpcb: ["C52212029"] }} cadModel={lcscModel("C52212029")} manufacturerPartNumber="NH-B1515RGBA-GF" pinLabels={{ pin1: ["RED"], pin2: ["_POS"], pin3: ["BLUE"], pin4: ["GREEN"] } as any} {...grid()} schX={12.2} schY={-1}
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
    {(["R", "G", "B"] as const).map((c, i) => <R key={c} name={`R_LED_${c}`} v="330" jlc="C25104" mpn="0402WGF3300TCE" a={`LED_${c}_K`} b={`LED_${c}`} x={17} y={-0.2 - 0.9 * i} />)}
    <R name="R_BUZZER" v="100" k="C_PD" jlc="C22775" mpn="0603WAF1000T5E" a="V3V3" b="BUZZER_P" x={11.8} y={-3.6} />
    <C name="C_BUZZER" v="10uF" k="C_BUZZER" a="V3V3" x={14} y={-3.8} />
    <chip name="BZ1" {...part("BZ1")} pinLabels={{ pin1: "pin1", pin2: "pin2", pin3: "pin3" } as any} noConnect={["pin3"]} {...grid()} schX={18.6} schY={-3.6} connections={nets({ pin1: "BUZZER_P", pin2: "BUZZER_SINK" })} />
    <diode name="D_BUZZER" schottky {...part("D_BUZZER")} {...pol("D_BUZZER")} {...grid()} schX={11.8} schY={-5} connections={nets({ pin1: "BUZZER_SINK", pin2: "BUZZER_P" })} />
    <chip name="Q_BUZZER" {...part("Q_BUZZER")} pinLabels={{ pin1: "G", pin2: "D", pin3: "S" } as any} {...grid()} schX={17} schY={-5.2}
      schPinArrangement={{ leftSide: { direction: "top-to-bottom", pins: ["G"] }, rightSide: { direction: "top-to-bottom", pins: ["D", "S"] } }}
      connections={nets({ pin1: "BUZZER_GATE", pin2: "BUZZER_SINK", pin3: "GND" })} />
    <R name="R_BUZZER_GATE" v="100" jlc="C25076" mpn="0402WGF1000TCE" a="BUZZER_PWM" b="BUZZER_GATE" x={11.8} y={-6.2} />
    <R name="R_BUZZER_PD" {...r100k} a="BUZZER_GATE" b="GND" x={17} y={-6.8} />
    <T t="OPTIONAL SHAFT ENCODER (AS5600, NOT FITTED)" x={-19} y={-4.1} />
    <chip name="U_ENCODER" {...power(["VDD5V", "VDD3V3"], ["GND"])} doNotPlace {...part("U_ENCODER")} pinLabels={labels("U_ENCODER")} noConnect={["OUT", "PGO"]} {...grid()} schX={-15.6} schY={-6}
      schPinArrangement={{ leftSide: { direction: "top-to-bottom", pins: ["VDD5V", "VDD3V3", "DIR", "GND"] }, rightSide: { direction: "top-to-bottom", pins: ["SDA", "SCL", "OUT", "PGO"] } }}
      connections={nets({ VDD5V: "V3V3", VDD3V3: "V3V3", GND: "GND", DIR: "GND", SDA: "SWDIO_SDA", SCL: "SWCLK_SCL" })} />
    <C name="C_ENCODER" {...c100n} dnp a="V3V3" x={-11} y={-7.6} />
    <C name="C_ENCODER_BULK" {...c1u} dnp a="V3V3" x={-9.4} y={-7.6} />
    <R name="R_ENC_SDA" {...r5k1} a="SWDIO_SDA" b="V3V3" x={-5.8} y={-5.4} />
    <R name="R_ENC_SCL" {...r5k1} a="SWCLK_SCL" b="V3V3" x={-5.8} y={-6.5} />

    <T t="TEST PADS (BOTTOM)" x={-0.6} y={-4.1} />
    <TP name="TP_3V3" net="V3V3" x={0.6} y={-5.2} />
    <TP name="TP_SWDIO" net="SWDIO_SDA" x={0.6} y={-6.1} />
    <TP name="TP_SWCLK" net="SWCLK_SCL" x={0.6} y={-7} />
    <TP name="TP_RST" net="RST" x={4} y={-5.2} />
    <TP name="TP_GND" net="GND" x={4} y={-6.1} />
  </board>
)
