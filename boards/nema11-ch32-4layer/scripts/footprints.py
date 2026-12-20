# footprints of the parts shared with the RP2040 board, in local coordinates -> src/footprints.json
import json,math
d=json.load(open('../nema11-jst-4layer/baseline/nema14-jst-0.1.28.circuit.json'))
S={e['source_component_id']:e for e in d if e['type']=='source_component'}; PC={e['pcb_component_id']:e for e in d if e['type']=='pcb_component'}
pp={e['pcb_port_id']:e for e in d if e['type']=='pcb_port'}; sp={e['source_port_id']:e for e in d if e['type']=='source_port'}
W='J_DATA C_BULK J_MOTOR D_TVS U_ESD D_STATUS D_PWR BZ1 Q_BUZZER D_BUZZER U_ENCODER D_DATA C_PD C_CP R_CC1 R_SA C_BUZZER TP_GND TH_NTC'.split()
out={}
for cid,c in PC.items():
  s=S[c['source_component_id']]; n=s['name']
  if n not in W: continue
  ox,oy=c['center']['x'],c['center']['y']; a=-math.radians(c['rotation']); co,si=round(math.cos(a)),round(math.sin(a)); turn=round(c['rotation']/90)%2; B=c['layer']=='bottom'
  def L(x,y):
    u,v=(x-ox)*co-(y-oy)*si,(x-ox)*si+(y-oy)*co
    return round(-u if B else u,5),round(v,5)
  els=[]
  for e in d:
    if e.get('pcb_component_id')!=cid: continue
    t=e['type']
    if t in('pcb_smtpad','pcb_plated_hole','pcb_hole'):
      q={k:v for k,v in e.items() if k in('type','shape','width','height','radius','outer_width','outer_height','hole_width','hole_height','outer_diameter','hole_diameter','ccw_rotation','hole_shape')}
      if 'points' in e: q['points']=[dict(zip('xy',L(p['x'],p['y']))) for p in e['points']]
      else: q['x'],q['y']=L(e['x'],e['y'])
      if turn:
        if 'ccw_rotation' in q: q['ccw_rotation']=(q['ccw_rotation']+90)%180
        for a_,b_ in(('width','height'),('outer_width','outer_height'),('hole_width','hole_height')):
          if a_ in q and 'ccw_rotation' not in q: q[a_],q[b_]=q[b_],q[a_]
      if t!='pcb_hole':
        p=sp.get(pp[e['pcb_port_id']]['source_port_id'],{}) if e.get('pcb_port_id') else {}
        q['port_hints']=[p.get('name') or e.get('port_hints',['?'])[0]]; q['pin_number']=p.get('pin_number')
      if t=='pcb_smtpad': q['layer']='top'
      els.append(q)
    elif t=='pcb_courtyard_outline': els.append(dict(type=t,layer='top',outline=[dict(zip('xy',L(p['x'],p['y']))) for p in e['outline']]))
    elif t=='pcb_silkscreen_path': els.append(dict(type=t,layer='top',stroke_width=e['stroke_width'],route=[dict(zip('xy',L(p['x'],p['y']))) for p in e['route']]))
  cad=next((e for e in d if e['type']=='cad_component' and e['pcb_component_id']==cid),None)
  if cad:
    u=L(cad['position']['x'],cad['position']['y']); cad={k:v for k,v in cad.items() if k.startswith('model_') or k in('anchor_alignment','size')}|dict(dx=u[0],dy=u[1],z=next(e for e in d if e['type']=='cad_component' and e['pcb_component_id']==cid)['position']['z'],rot=(next(e for e in d if e['type']=='cad_component' and e['pcb_component_id']==cid)['rotation']['z']-c['rotation'])%360)
  out[n]=dict(jlc=(s.get('supplier_part_numbers') or {}).get('jlcpcb',[None])[0],mpn=s.get('manufacturer_part_number'),elements=els,cad=cad)
json.dump(out,open('src/footprints.json','w'),indent=1)
for n,o in out.items(): print(n,o['jlc'],len(o['elements']),[(e['port_hints'],e['shape']) for e in o['elements'] if 'port_hints' in e][:5],o['cad'])
