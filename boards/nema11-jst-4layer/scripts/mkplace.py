import json
C=json.load(open('layout/comps.json')); N={c['name']:i for i,c in enumerate(C)}
TOPONLY='U_MCU U_DRV U_BUCK L_BUCK J_MOTOR C_BULK D_STATUS D_PWR C_BUCK_IN C_BOOTSTRAP Y_MCU C_XIN C_XOUT'.split()
BOTONLY=[n for n in N if n.startswith('TP_')]
JY=12.3+0.72-5.179
FIX={'J_DATA':(-6.425,JY,180,0),'J_PD':(6.425,JY,180,0),'U_ENCODER':(0,0,0,1)}
P=[ # cap/part pad -> pin, weight
('C_IO1.pin1','U_MCU.IOVDD1',3),('C_IO10.pin1','U_MCU.IOVDD10',3),('C_IO22.pin1','U_MCU.IOVDD22',3),('C_IO33.pin1','U_MCU.IOVDD33',3),('C_IO42.pin1','U_MCU.IOVDD42',3),('C_IO49.pin1','U_MCU.IOVDD49',3),
('C_DV23.pin1','U_MCU.DVDD23',3),('C_DV50.pin1','U_MCU.DVDD50',3),('C_VREG_OUT.pin1','U_MCU.VREG_OUT',5),('C_VREG_IN.pin1','U_MCU.VREG_IN',5),('C_USB.pin1','U_MCU.USB_VDD',3),('C_ADC.pin1','U_MCU.ADC_AVDD',3),
('C_FLASH.pin1','U_FLASH.VCC',4),('C_BUCK_IN.pin1','U_BUCK.VIN',8),('C_BUCK_IN.pin2','U_BUCK.GND',5),('L_BUCK.pin1','U_BUCK.SW',6),('C_BOOTSTRAP.pin1','U_BUCK.BST',4),('C_BOOTSTRAP.pin2','U_BUCK.SW',3),
('C_BUCK_OUT1.pin1','L_BUCK.pin2',4),('C_BUCK_OUT2.pin1','L_BUCK.pin2',4),('C_BUCK_OUT1.pin2','U_BUCK.GND',1),('C_VM.pin1','U_DRV.VBB1',5),('C_VM.pin2','U_DRV.EP',1),('C_VCP.pin1','U_DRV.VCP',4),('C_VCP.pin2','U_DRV.VBB1',1),('C_CP.pin1','U_DRV.CP1',4),('C_CP.pin2','U_DRV.CP2',4),
('C_VREG.pin1','U_DRV.VREG',4),('C_DRV_LOGIC.pin1','U_DRV.VDD',3),('R_SA.pin1','U_DRV.SENSE1',7),('R_SB.pin1','U_DRV.SENSE2',7),('R_SA.pin2','U_DRV.EP',1.5),('R_SB.pin2','U_DRV.EP',1.5),('C_REF.pin1','U_DRV.REF',4),('C_BULK.pin2','U_DRV.EP',.5),('C_BULK.pin1','U_DRV.VBB1',.5),
('C_ESD.pin1','U_ESD.VBUS',3),('D_TVS.pin2','J_PD.VBUS2',3),('C_PD.pin1','U_PD.VHV',4),('C_XIN.pin1','Y_MCU.pin1',3),('C_XOUT.pin1','Y_MCU.pin3',3),('D_BUZZER.cathode','BZ1.pin1',2),('D_BUZZER.anode','BZ1.pin2',2),('C_BUZZER.pin1','BZ1.pin1',2),
('C_ENCODER.pin1','U_ENCODER.VDD3V3',2),('C_ENCODER_BULK.pin1','U_ENCODER.VDD5V',1.5),('TH_NTC.pin2','U_DRV.EP',3),('C_IADC_A.pin1','U_MCU.GPIO26',3),('C_IADC_B.pin1','U_MCU.GPIO27',3),('C_VM_SENSE.pin1','U_MCU.GPIO28',3),
('TP_BOOT.pin1','TP_BOOT_GND.pin1',3),('R_BULK_G.pin1','Q_BULK.pin3',1),('D_BULK_CLAMP.cathode','Q_BULK.pin3',1),('R_FB_TOP.pin1','C_BUCK_OUT1.pin1',1),('R_DM.pin1','U_MCU.USB_DM',2),('R_DP.pin1','U_MCU.USB_DP',2),('R_XOUT.pin1','U_MCU.XOUT',2),('R_SLEEP.pin2','U_DRV.EP',.2),
('U_PD.CC1','J_PD.CC1',1),('U_PD.CC2','J_PD.CC2',1)]
W={'XIN':4,'XTAL_OUT':3,'XOUT':3,'USB_DM':2,'USB_DP':2,'PD_VBUS':1.6,'LOGIC_IN':2,'VBULK':1.6,'BUCK_FB':2.5,'VREF':1.5,'A_PLUS':1.5,'A_MINUS':1.5,'B_PLUS':1.5,'B_MINUS':1.5,'DATA_VBUS':1.5,'QSPI_SCLK':1.5,'V1V1':1.2}
def pin(s):
  a,b=s.split('.'); c=C[N[a]]
  for k,p in enumerate(c['pads']):
    if p['pin']==b: return N[a],k
  raise Exception(s)
BIG={'U_MCU':.5,'U_DRV':.42,'U_FLASH':.2,'U_PD':.22,'U_ESD':.2,'J_PD':.15,'J_DATA':.15,'J_MOTOR':.2}
L=[]
L.append(str(len(C)))
for i,c in enumerate(C):
  px=[p['x']-p['w']/2 for p in c['pads']]+[c['cy'][0]+.25];py=[p['y']-p['h']/2 for p in c['pads']]+[c['cy'][1]+.25]
  qx=[p['x']+p['w']/2 for p in c['pads']]+[c['cy'][2]-.25];qy=[p['y']+p['h']/2 for p in c['pads']]+[c['cy'][3]-.25]
  n=c['name']; e=[min(px),min(py),max(qx),max(qy)]
  if n.startswith('J_') and n!='J_MOTOR': e[1]=-6
  if n=='C_BULK': pass
  side=0 if n in TOPONLY else 1 if n in BOTONLY else 2
  fx=FIX.get(n)
  L.append(f"{n} {side} {1 if fx else 2 if n=='J_MOTOR' else 0} "+(' '.join(map(str,fx)) if fx else '0 0 0 0')+f" {BIG.get(n,.11)} "+' '.join('%.4f'%v for v in e)+f" {len(c['pads'])}")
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
    if p['tht']: x,y=cx-p['x'],cy-p['y']; obs.append((x-p['w']/2,y-p['h']/2,x+p['w']/2,y+p['h']/2))
  for x,y,dd in C[N[n]]['npth']: x,y=cx-x,cy-y; obs.append((x-.35,y-.35,x+.35,y+.35))
L.append(str(len(obs)))
for o in obs: L.append(' '.join('%.4f'%v for v in o))
open('/tmp/place.in','w').write('\n'.join(L)+'\n')
