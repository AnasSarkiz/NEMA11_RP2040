import json
C=json.load(open('layout/comps.json')); N={c['name']:i for i,c in enumerate(C)}
TOPONLY='U_DRV C_BULK'.split()
BOTONLY=[n for n in N if n.startswith('TP_')]+['BZ1']
JY=12.3+0.72-5.179
# same places as on the RP2040 board, so the enclosure still fits
import os
KEEP={l.split()[0]:(float(l.split()[1]),float(l.split()[2]),int(l.split()[3]),int(l.split()[4])) for l in open(os.environ['KEEP'])} if os.environ.get('KEEP') else {}   # parts that stay where they were
FREE=os.environ.get('FREE','').split()
FIX={'J_DATA':(-6.425,JY,180,0),'J_PD':(6.425,JY,180,0),'U_ENCODER':(0,0,0,1),'J_MOTOR':(-9.2,-5.2,270,0),'D_STATUS':(0,8.75,0,0),'D_PWR':(-10.55,1.35,90,0)}
P=[
('C_VDD1.pin1','U_MCU.VDD',8),('C_VDD1.pin2','U_MCU.GND',3),('C_VDD2.pin1','U_MCU.VDD',4),('C_RST.pin1','U_MCU.PC3',2),
('C_CP.pin1','U_DRV.CP1',6),('C_CP.pin2','U_DRV.CP2',6),('C_VCP.pin1','U_DRV.VCP',6),('C_VCP.pin2','U_DRV.VMA',3),('R_VCP.pin1','U_DRV.VCP',1),
('C_VMA.pin1','U_DRV.VMA',7),('C_VMA.pin2','U_DRV.EP',1),('C_VMB.pin1','U_DRV.VMB',7),('C_VMB.pin2','U_DRV.EP',1),('C_DRV_3V3.pin1','U_DRV.V3P3OUT',4),
('R_ISEN_A.pin1','U_DRV.ISENA',7),('R_ISEN_B.pin1','U_DRV.ISENB',7),('R_ISEN_A.pin2','U_DRV.EP',1),('R_ISEN_B.pin2','U_DRV.EP',1),
('C_VREF_A.pin1','U_DRV.AVREF',4),('C_VREF_B.pin1','U_DRV.BVREF',4),('R_VREF_A_G.pin1','C_VREF_A.pin1',1.5),('R_VREF_B_G.pin1','C_VREF_B.pin1',1.5),
('C_VM1.pin1','U_DRV.VMA',2),('C_VM2.pin1','U_DRV.VMB',2),('C_BULK.pin1','U_DRV.VMB',1),('D_BLOCK.cathode','C_BULK.pin1',2),('D_TVS.pin1','C_BULK.pin1',2),
('F_PWR.pin1','J_PD.VBUS1',2),('D_BLOCK.anode','F_PWR.pin2',3),('D_VM.anode','F_PWR.pin2',1.5),
('C_VSYS.pin1','U_LDO.VIN',4),('C_VSYS.pin2','U_LDO.GND',1),('C_3V3.pin1','U_LDO.VOUT',4),('C_3V3.pin2','U_LDO.GND',1),
('R_ADC_A.pin1','R_ISEN_A.pin1',2),('R_ADC_B.pin1','R_ISEN_B.pin1',2),('C_ADC_A.pin1','U_MCU.PA4',3),('C_ADC_B.pin1','U_MCU.PA5',3),('C_NTC.pin1','U_MCU.PA6',3),('C_VBUS_SENSE.pin1','U_MCU.PB0',3),
('D_BUZZER.pin2','BZ1.pin1',2),('D_BUZZER.pin1','BZ1.pin2',2),('C_BUZZER.pin1','R_BUZZER.pin1',2),('R_BOOT.pin2','SW_BOOT.A',2),('SW_BOOT.C','J_DATA.DP1',1),('R_DP_PD.pin1','SW_BOOT.C',1),
('C_ENCODER.pin1','U_ENCODER.VDD3V3',2),('C_ENCODER_BULK.pin1','U_ENCODER.VDD5V',1.5),('TH_NTC.pin2','U_DRV.EP',3)]
W={'USB_DM':2,'USB_DP':2,'PD_VBUS':1.6,'VFUSED':2,'VMOTOR':1.8,'VSYS':1.2,'VREF_A':2,'VREF_B':2,'A_PLUS':1.5,'A_MINUS':1.5,'B_PLUS':1.5,'B_MINUS':1.5,'DATA_VBUS':1.5,'ISEN_A':2,'ISEN_B':2,'PD_CC1':1.3,'PD_CC2':1.3}
def pin(s):
  a,b=s.split('.'); c=C[N[a]]
  for k,p in enumerate(c['pads']):
    if p['pin']==b: return N[a],k
  raise Exception(s)
BIG={'U_MCU':.35,'U_DRV':.38,'U_LDO':.15,'BZ1':.2,'C_BULK':.2,'SW_BOOT':.15,'J_PD':.15,'J_DATA':.15,'J_MOTOR':.2}
FIX={**{k:v for k,v in KEEP.items() if k in N and k not in FREE},**FIX}
L=[]
L.append(str(len(C)))
for i,c in enumerate(C):
  CY={'D_BLOCK':[-3.5,-1.83,3.5,1.83],'D_TVS':[-3.7,-1.8,3.7,1.8],'SW_BOOT':[-4,-2.73,4,2.73],'D_VBUS':[-2.79,-1.3,2.79,1.3],'D_VM':[-2.79,-1.3,2.79,1.3]}   # courtyard rects of footprint strings + 0.25 (the placer takes 0.25 off)
  if c['name'] in CY: c['cy']=CY[c['name']]
  if not c.get('cy'): c['cy']=[min(p['x']-p['w']/2 for p in c['pads'])-.25,min(p['y']-p['h']/2 for p in c['pads'])-.25,max(p['x']+p['w']/2 for p in c['pads'])+.25,max(p['y']+p['h']/2 for p in c['pads'])+.25]   # no courtyard: pads + 0.25 mm
  px=[p['x']-p['w']/2 for p in c['pads']]+[c['cy'][0]+.25];py=[p['y']-p['h']/2 for p in c['pads']]+[c['cy'][1]+.25]
  qx=[p['x']+p['w']/2 for p in c['pads']]+[c['cy'][2]-.25];qy=[p['y']+p['h']/2 for p in c['pads']]+[c['cy'][3]-.25]
  n=c['name']; e=[min(px),min(py),max(qx),max(qy)]
  if n.startswith('J_') and n!='J_MOTOR': e[1]=-6
  if n=='C_BULK': pass
  side=0 if n in TOPONLY else 1 if n in BOTONLY else 2
  fx=FIX.get(n)
  L.append(f"{n} {side} {1 if fx else 0} "+(' '.join(map(str,fx)) if fx else '0 0 0 0')+f" {BIG.get(n,.11)} "+' '.join('%.4f'%v for v in e)+f" {len(c['pads'])}")
  for p in c['pads']: L.append(f"{p['x']:.4f} {p['y']:.4f} {p['net'] or '-'}")
L.append(str(len(P)))
for a,b,w in P: i,k=pin(a);j,m=pin(b); L.append(f"{i} {k} {j} {m} {w}")
nets=sorted({p['net'] for c in C for p in c['pads'] if p['net'] and p['net'] not in('GND','V3V3')})
L.append(str(len(nets)))
for n in nets: L.append(f"{n} {W.get(n,1)}")
obs=[]
for n in('J_DATA','J_PD'):
  cx,cy,_,_=FIX[n]
  for p in C[N[n]]['pads']:
    if p['tht']: x,y=cx-p['x'],cy-p['y']; obs.append((x-p['w']/2-.1,y-p['h']/2-.1,x+p['w']/2+.1,y+p['h']/2+.1))
  for x,y,dd in C[N[n]]['npth']: x,y=cx-x,cy-y; obs.append((x-.35,y-.35,x+.35,y+.35))
obs+=[(6.1,8.3,9.2,12.3),(-9.2,9.2,-3,12.3),(-1.2,11.6,4.1,12.3),(-7.5,-12.3,7.5,-11.5)]  # the enclosure base holds the board here
L.append(str(len(obs)))
for o in obs: L.append(' '.join('%.4f'%v for v in o))
open('/tmp/place.in','w').write('\n'.join(L)+'\n')
