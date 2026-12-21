# every polarised part: the net on its physical anode/cathode (or +/-) pad, from the final board file
import json,math,sys
d=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'index.circuit.json')); F=json.load(open('src/footprints.json'))
S={e['source_component_id']:e['name'] for e in d if e['type']=='source_component'}; kn={e['subcircuit_connectivity_map_key']:e['name'] for e in d if e['type']=='source_net'}
sp={e['source_port_id']:e for e in d if e['type']=='source_port'}; pp={e['pcb_port_id']:e for e in d if e['type']=='pcb_port'}
W={ # part: (footprint, {pad name in the supplier footprint: expected net})
 'D_VBUS':('SOD123_D',dict(anode='DATA_VBUS',cathode='VSYS')),'D_VM':('SOD123_D',dict(anode='VFUSED',cathode='VSYS')),'D_BLOCK':('SMA_D',dict(anode='VFUSED',cathode='VMOTOR')),
 'D_BUZZER':('D_BUZZER',dict(anode='BUZZER_SINK',cathode='BUZZER_P')),'D_PWR':('D_PWR',dict(anode='PWR_LED_A',cathode='GND')),'D_TVS':('SMA_TVS',dict(pin1='VMOTOR',pin2='GND')),
 'C_BULK':('C_BULK',dict(pin1='VMOTOR',pin2='GND')),'D_STATUS':('RGB1515',dict(_POS='V3V3',RED='LED_R_K',GREEN='LED_G_K',BLUE='LED_B_K')),
 'BZ1':('BZ1',dict(pin1='BUZZER_P',pin2='BUZZER_SINK')),'Q_BUZZER':('Q_BUZZER',dict(pin1='BUZZER_GATE',pin2='BUZZER_SINK',pin3='GND'))}
# parts drawn from footprint strings or Seve's land patterns: pad positions from their datasheets (cathode band = pin 1 side)
def ref(*a): return {'elements':[dict(type='pcb_smtpad',x=x,y=y,port_hints=[h]) for h,x,y in a]}
F['SMA_D']=ref(('cathode',-2,0),('anode',2,0))            # SS34, SMA: band on the -x pad
F['SOD123_D']=ref(('cathode',-1.735,0),('anode',1.735,0)) # 1N4148W, SOD-123
F['SMA_TVS']=ref(('pin1',-2.2,0),('pin2',2.2,0))          # SMAJ22CA, two-way TVS
F['RGB1515']=ref(('RED',.8,-.4),('_POS',-.8,-.4),('BLUE',-.8,.4),('GREEN',.8,.4))  # NH-B1515RGBA-GF, common anode
bad=0
# chips: pin number (by pad position) -> net, typed from the CH32X035 and SS8812T datasheets and Seve's v0.6.3
CH='SWCLK_SCL USB_DM USB_DP PD_CC1 PD_CC2 V3V3 GND RST LED_R LED_G LED_B DRV_NFAULT TEMP_SENSE VBUS_SENSE ISEN_A_ADC ISEN_B_ADC BUZZER_PWM DRV_BI1 DRV_BI0 DRV_AI1 DRV_AI0 DRV_BPHASE DRV_ENBL DRV_APHASE DRV_NSLEEP VREF_A_PWM VREF_B_PWM SWDIO_SDA'.split()
DR='CP1 CP2 VCP VMOTOR A_PLUS ISEN_A A_MINUS B_MINUS ISEN_B B_PLUS VMOTOR VREF_A VREF_B GND DRV_3V3 DRV_NSLEEP DRV_NSLEEP DRV_NFAULT None DRV_APHASE DRV_ENBL DRV_ENBL DRV_BPHASE DRV_AI0 DRV_AI1 DRV_BI0 DRV_BI1 GND GND'.split()
W['U_MCU']=('U_MCU',{f'pin{i+1}':v for i,v in enumerate(CH)}); W['U_DRV']=('U_DRV',{f'pin{i+1}':v for i,v in enumerate(DR)})
W['U_LDO']=('U_LDO',dict(GND='GND',VIN='VSYS',VOUT='V3V3',TAB='VSYS'))
W['J_MOTOR']=('J_MOTOR',{k:k for k in('A_PLUS','A_MINUS','B_PLUS','B_MINUS')})
for n,v,c in(('J_DATA','DATA_VBUS','DATA'),('J_PD','PD_VBUS','PD')): W[n]=('J_DATA',dict(VBUS1=v,VBUS2=v,CC1=c+'_CC1',CC2=c+'_CC2',GND1='GND',GND2='GND',**({k:'USB_'+k[:2] for k in('DP1','DP2','DM1','DM2')} if c=='DATA' else {})))
W['U_ENCODER']=('U_ENCODER',dict(VDD5V='V3V3',VDD3V3='V3V3',GND='GND',DIR='GND',SDA='SWDIO_SDA',SCL='SWCLK_SCL'))
for e in d:
  if e['type']!='pcb_component' or S[e['source_component_id']] not in W: continue
  n=S[e['source_component_id']]; k,want=W[n]; a=math.radians(e['rotation']); c,s=math.cos(a),math.sin(a)
  pads=[p for p in d if p['type']=='pcb_smtpad' and 'x' in p and p['pcb_component_id']==e['pcb_component_id']]
  for q in F[k]['elements']:
    if 'port_hints' not in q or q['type']!='pcb_smtpad' or q['port_hints'][0] not in want: continue
    if 'x' not in q: continue
    u,v=(-q['x'] if e['layer']=='bottom' else q['x']),q['y']; x,y=e['center']['x']+u*c-v*s,e['center']['y']+u*s+v*c
    p=min(pads,key=lambda p:math.hypot(p['x']-x,p['y']-y)); assert math.hypot(p['x']-x,p['y']-y)<.05,(n,q['port_hints'])
    net=kn.get(sp[pp[p['pcb_port_id']]['source_port_id']].get('subcircuit_connectivity_map_key')); ok=str(net)==want[q['port_hints'][0]]; N=globals().get('N',0)+1; bad+=not ok
    if not ok or n[0]!='U' and n[0]!='J': print('ok ' if ok else 'BAD',n,q['port_hints'][0],'=',net,'' if ok else 'expected '+want[q['port_hints'][0]])
print('pads checked',N,'polarity or pin errors',bad); sys.exit(bad>0)
