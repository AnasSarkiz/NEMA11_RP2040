import json,sys,math
sys.path.insert(0,'scripts')
from geom import load,maps
SRC='baseline/nema14-jst-0.1.28.circuit.json'
d=load(SRC); src,pc,cid,sp,pp,net=maps(d)
kn={e['subcircuit_connectivity_map_key']:e['name'] for e in d if e['type']=='source_net'}
C={e['pcb_component_id']:e for e in d if e['type']=='pcb_component'}
def loc(c,x,y):
  o=C[c]; a=-math.radians(o['rotation']); dx=x-o['center']['x'];dy=y-o['center']['y']
  u=dx*math.cos(a)-dy*math.sin(a); v=dx*math.sin(a)+dy*math.cos(a)
  if o['layer']=='bottom': u=-u
  return u,v
out={}
for c,o in C.items(): out[c]=dict(name=pc[c],pads=[],cy=None,npth=[])
for e in d:
  c=e.get('pcb_component_id')
  if c not in out: continue
  rot=C[c]['rotation']
  if e['type'] in('pcb_smtpad','pcb_plated_hole'):
    p=pp.get(e.get('pcb_port_id')); s=sp[p['source_port_id']] if p else None
    nn=kn.get(s.get('subcircuit_connectivity_map_key')) if s else None
    if 'points' in e:
      P=[loc(c,q['x'],q['y']) for q in e['points']]
      x0,x1=min(q[0] for q in P),max(q[0] for q in P);y0,y1=min(q[1] for q in P),max(q[1] for q in P); x,y,w,h=(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0
    else:
      x,y=loc(c,e['x'],e['y']); w=e.get('width') or e.get('outer_width') or 2*e['radius']; h=e.get('height') or e.get('outer_height') or 2*e['radius']
      r=(e.get('ccw_rotation') or 0)-rot
      if round(r/90)%2: w,h=h,w
    out[c]['pads'].append(dict(x=x,y=y,w=w,h=h,net=nn,pin=s['name'] if s else None,tht=e['type']=='pcb_plated_hole',shape=e['shape'],id=e.get('pcb_smtpad_id') or e.get('pcb_plated_hole_id')))
  if e['type']=='pcb_hole': x,y=loc(c,e['x'],e['y']); out[c]['npth'].append((x,y,e['hole_diameter']))
  if e['type']=='pcb_courtyard_outline':
    P=[loc(c,q['x'],q['y']) for q in e['outline']]; out[c]['cy']=[min(q[0] for q in P),min(q[1] for q in P),max(q[0] for q in P),max(q[1] for q in P)]
json.dump(list(out.values()),open('layout/comps.json','w'))
# checks on frames
from collections import Counter
print(Counter(p['shape'] for c in out.values() for p in c['pads']))
print(Counter(C[c]['rotation']%90 for c in C))
for c in out.values():
  if c['name'] in('J_MOTOR','J_PD','U_DRV','BZ1','C_BULK'): print(c['name'],c['cy'],[(p['pin'],round(p['x'],2),round(p['y'],2),round(p['w'],2),round(p['h'],2)) for p in c['pads']][:40])
