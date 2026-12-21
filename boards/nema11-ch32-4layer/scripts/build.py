# usage: build.py place.txt route.out out.circuit.json
import json,sys,math,copy
from collections import defaultdict
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0,'scripts')
from geom import load,maps
SRC='baseline/ch32.circuit.json'
LN=['top','inner1','inner2','bottom']; HB=12.3; S=11.5; KR=2.8; NR=2.5  # keepout and notch radius around each screw axis
a0=math.degrees(math.asin(.8/NR)); arc=lambda sx,a,b,n=24:[(sx*(S-NR*math.cos(math.radians(a+(b-a)*i/n))),-S+NR*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
LR=1.2; LY=11.65; LID=[(LR,HB)]+[(LR*math.cos(math.radians(-180*i/24)),LY+LR*math.sin(math.radians(-180*i/24))) for i in range(25)]+[(-LR,HB)]   # notch for the M2 lid screw between the USB ports
NOTCH=Polygon(LID[:-1]+[(-LR,HB+1),(LR,HB+1)])
OUTL=arc(-1,90+a0,-a0)+arc(1,-a0,90+a0)+[(HB,HB)]+LID+[(-HB,HB)]
d=load(SRC); src,pc,cid,sp,pp,net=maps(d)
pl={l.split()[0]:(float(l.split()[1]),float(l.split()[2]),int(l.split()[3]),int(l.split()[4])) for l in open(sys.argv[1])}
key={e['name']:e['subcircuit_connectivity_map_key'] for e in d if e['type']=='source_net'}
netid={e['name']:e['source_net_id'] for e in d if e['type']=='source_net'}
kn={v:k for k,v in key.items()}
SUB='subcircuit_source_group_0'
old={e['pcb_component_id']:(e['center']['x'],e['center']['y'],e['rotation'],e['layer']) for e in d if e['type']=='pcb_component'}
def T(c):
  ox,oy,orot,ol=old[c]; X,Y,r,b=pl[pc[c]]; a=-math.radians(orot); co,si=round(math.cos(a)),round(math.sin(a)); R=round(math.cos(math.radians(r))),round(math.sin(math.radians(r)))
  def f(x,y):
    dx,dy=x-ox,y-oy; u,v=dx*co-dy*si,dx*si+dy*co
    if ol=='bottom':u=-u
    if b:u=-u
    return round(X+u*R[0]-v*R[1],6),round(Y+u*R[1]+v*R[0],6)
  flip=(ol=='bottom')!=bool(b)
  def ang(t): # direction angle of local axis
    u=math.radians(t); p=f(ox,oy);q=f(ox+math.cos(u),oy+math.sin(u)); return round(math.degrees(math.atan2(q[1]-p[1],q[0]-p[0])),4)%360
  return f,ang,flip
L2=lambda b:'bottom' if b else 'top'
for e in d:
  pass
DROP={'pcb_placement_error','pcb_connector_not_in_accessible_orientation_warning','pcb_trace','pcb_via','pcb_copper_pour','pcb_keepout','pcb_component_outside_board_error'}
# attach orphan paste to nearest pad (USB shell legs)
pads=[e for e in d if e['type'] in('pcb_smtpad','pcb_plated_hole')]
out=[]; legs=set()
for e in d:
  if e['type'] in DROP: continue
  if e['type']=='pcb_solder_paste':
    if pc.get(e.get('pcb_component_id'),'').startswith('TP_'): continue   # bare probe pads
    if not e.get('pcb_component_id'):                                      # USB shell legs arrive twice
      q=(round(e['x'],3),round(e['y'],3),e['layer'])
      if q in legs: continue
      legs.add(q)
  e=copy.deepcopy(e); t=e['type']; c=e.get('pcb_component_id')
  if t=='pcb_hole' and not c: continue   # NEMA14 mounting holes
  if t=='pcb_silkscreen_text' and not c: continue
  if t=='pcb_solder_paste' and not c:
    c=min(pads,key=lambda p:(p.get('x',99)-e['x'])**2+(p.get('y',99)-e['y'])**2)['pcb_component_id']; e['pcb_component_id']=c
  if t=='pcb_board':
    e.update(width=2*HB,height=2*HB,outline=[dict(x=round(x,4),y=round(y,4)) for x,y in OUTL],min_trace_width=.15)
  if c and (t.startswith('pcb_') or t=='cad_component'):
    f,ang,flip=T(c); X,Y,r,b=pl[pc[c]]
    if t=='pcb_component':
      swap=(round((r-old[c][2])/90)%2)
      if swap: e['width'],e['height']=e['height'],e['width']
      e.update(center=dict(x=X,y=Y),rotation=r,layer=L2(b),display_offset_x=X,display_offset_y=Y)
      if 'cable_insertion_center' in e: 
        x,y=f(e['cable_insertion_center']['x'],e['cable_insertion_center']['y']); e['cable_insertion_center']=dict(x=x,y=y)
      e.pop('pin1_location',None)
    elif t=='cad_component':
      o=old[c]; p=e['position']; q=f(p['x'],p['y']); z0=(e['rotation']['z']-o[2])%360
      assert abs(e['rotation']['x'])<1e-6 and abs(e['rotation']['y']%360)<1e-6 and o[3]=='top',(pc[c],e['rotation'],o)
      e['position']=dict(x=q[0],y=q[1],z=-abs(p['z']) if b else p['z']); e['rotation']=dict(x=0,y=180 if b else 0,z=(z0-r)%360 if b else (z0+r)%360)
    else:
      if 'x' in e: 
        e['x'],e['y']=f(e['x'],e['y'])
      for k in('center','anchor_position'):
        if k in e: x,y=f(e[k]['x'],e[k]['y']); e[k]=dict(x=x,y=y)
      for k in('points','outline','route'):
        if k in e: e[k]=[{**q,**dict(zip('xy',f(q['x'],q['y'])))} for q in e[k]]
      if 'layer' in e: e['layer']=L2(b)
      if t=='pcb_port' and len(e['layers'])==1: e['layers']=[L2(b)]
      turn=round((r-old[c][2])/90)%2
      if t=='pcb_courtyard_rect' and turn: e['width'],e['height']=e['height'],e['width']   # courtyard rects from footprint strings turn with the part
      if t in('pcb_smtpad','pcb_solder_paste') and 'width' in e and turn:
        if e['shape'] in('rect','pill') : e['width'],e['height']=e['height'],e['width']
        else: e['ccw_rotation']=(e['ccw_rotation']+90)%180
      if t=='pcb_plated_hole': assert r==180
      if t in('pcb_fabrication_note_text','pcb_silkscreen_text') : 
        w=ang(e.get('ccw_rotation',0)); e['ccw_rotation']=0 if w%180<1 else 90
  out.append(e)
new={}
for e in out:
  if e['type']=='pcb_component': new[e['pcb_component_id']]=e
# ---- routes
segs=defaultdict(list);vias=defaultdict(list)
for l in open(sys.argv[2]):
  q=l.split()
  if q[0]=='S': segs[q[1]].append((int(q[2]),float(q[3]) if len(q[3])>1 else (.15,.3)[int(q[3])],*map(float,q[4:8])))
  else: vias[q[1]].append((float(q[2]),float(q[3])))
P2=[e for e in out if e['type'] in('pcb_smtpad','pcb_plated_hole')]
def pnet(e):
  p=ppn.get(e.get('pcb_port_id')); return kn.get(sp[p['source_port_id']].get('subcircuit_connectivity_map_key')) if p else None
ppn={e['pcb_port_id']:e for e in out if e['type']=='pcb_port'}
def pshape(e):
  if 'points' in e: return Polygon([(p['x'],p['y']) for p in e['points']])
  w=e.get('width') or e.get('outer_width') or 2*e['radius'];h=e.get('height') or e.get('outer_height') or 2*e['radius']
  if e['shape'] in('rect',): return box(e['x']-w/2,e['y']-h/2,e['x']+w/2,e['y']+h/2)
  if e['shape']=='circle': return Point(e['x'],e['y']).buffer(e['radius'],32)
  rr=min(w,h)/2; g=LineString([(0,-(h/2-rr)),(0,h/2-rr)]) if h>=w else LineString([(-(w/2-rr),0),(w/2-rr,0)])
  g=g.buffer(rr,32) if g.length else Point(0,0).buffer(rr,32)
  return affinity.translate(affinity.rotate(g,e.get('ccw_rotation',0),origin=(0,0)),e['x'],e['y'])
def player(e): return LN if e['type']=='pcb_plated_hole' else [e['layer']]
trn={}
for e in out:
  if e['type']=='source_trace':
    for n in e.get('connected_source_net_ids',[]): trn.setdefault(n,e['source_trace_id'])
  if e['type']=='source_trace': trn.setdefault(e.get('subcircuit_connectivity_map_key'),e['source_trace_id'])
R=lambda v:round(v,4)
tid=0
def rot_same(a,b): return a==b
json.dump(dict(),open('/dev/null','w'))
padinfo=[(e,pnet(e),pshape(e)) for e in P2]
for n in sorted(set(segs)|set(vias)):
  base=dict(source_net_id=netid[n],source_trace_id=trn.get(netid[n]) or trn.get(key[n]),subcircuit_connectivity_map_key=key[n],subcircuit_id=SUB)
  # pieces: merge segments into polylines per layer/width
  adj=defaultdict(list); E=[]
  for l,w,x1,y1,x2,y2 in set(segs[n]):
    a,b=(l,R(x1),R(y1)),(l,R(x2),R(y2))
    if a==b: continue
    E.append((a,b,w))
  # dedupe undirected
  seen={};
  for a,b,w in E:
    k=tuple(sorted((a,b))); seen[k]=max(w,seen.get(k,0))
  E=[(a,b,w) for (a,b),w in seen.items()]
  for i,(a,b,w) in enumerate(E): adj[a].append(i);adj[b].append(i)
  used=set(); lines=[]
  nodeset={ (l,R(x),R(y)) for x,y in vias[n] for l in range(4)}
  def ext(node,i,w):
    path=[]
    while True:
      if len(adj[node])!=2 or node in nodeset: break
      j=[k for k in adj[node] if k!=i]
      if len(j)!=1 or j[0] in used or E[j[0]][2]!=w: break
      i=j[0];used.add(i);a,b,_=E[i];node=b if a==node else a;path.append(node)
    return path
  for i,(a,b,w) in enumerate(E):
    if i in used: continue
    used.add(i); f=ext(b,i,w); g=ext(a,i,w); pts=g[::-1]+[a,b]+f
    s=[pts[0]]
    for k in range(1,len(pts)-1):
      p,q,r=s[-1],pts[k],pts[k+1]
      if abs((q[1]-p[1])*(r[2]-q[2])-(q[2]-p[2])*(r[1]-q[1]))>1e-7: s.append(q)
    s.append(pts[-1]); lines.append((w,s))
  # pad stubs: from a trace end/via inside own pad to the pad centre
  ends=defaultdict(int)
  nodes={(l,x,y) for a,b,_ in E for(l,x,y) in(a,b)}|nodeset
  for e,pn,g in padinfo:
    if pn!=n: continue
    if e['type']=='pcb_plated_hole': continue
    li=LN.index(e['layer']); gi=g.buffer(.001)
    hit=[q for q in nodes if q[0]==li and gi.contains(Point(q[1],q[2]))]
    if not hit: print('NO CONTACT',n,pc[e['pcb_component_id']],e.get('port_hints')); continue
    cx,cy=(g.centroid.x,g.centroid.y); q=min(hit,key=lambda q:math.hypot(q[1]-cx,q[2]-cy)); prt=ppn[e['pcb_port_id']]
    cx,cy=prt['x'],prt['y']
    if math.hypot(q[1]-cx,q[2]-cy)<1e-4: cx+=.02
    lines.append((.15,[(li,q[1],q[2]),(li,cx,cy)],e['pcb_port_id']))
  for L in lines:
    w,s=L[0],L[1]
    rt=[dict(route_type='wire',x=x,y=y,layer=LN[l],width=w) for l,x,y in s]
    tr=dict(type='pcb_trace',pcb_trace_id=f'nema11_trace_{tid}',route=rt,**base)
    if len(L)>2: rt[-1]['end_pcb_port_id']=L[2]; tr['pcb_port_ids']=[L[2]]
    tid+=1; out.append(tr)
  for x,y in sorted(set((R(a),R(b)) for a,b in vias[n])):
    out.append(dict(type='pcb_via',pcb_via_id=f'nema11_via_{tid}',x=x,y=y,outer_diameter=.45,hole_diameter=.3,layers=LN,topmost_drill_layer='top',bottommost_drill_layer='bottom',through_hole=True,tented_on_top=True,tented_on_bottom=True,**base)); tid+=1
# ---- keepouts around the two screw columns
for i,(x,y) in enumerate(((-S,-S),(S,-S))):
  out.append(dict(type='pcb_keepout',pcb_keepout_id=f'pcb_keepout_{i}',layers=['top','bottom'],shape='circle',allow_placements=True,radius=KR,center=dict(x=x,y=y),subcircuit_id=SUB,description='M2.5 motor screw column and head'))
# ---- port labels (bottom, knockout) and silkscreen kept off pads
sys.path.insert(0,'scripts')
import silkclip
out=[e for e in out if not(e['type']=='pcb_silkscreen_text' and e['text'] in set(pc.values())|{'U_ENCODER'}) and not(e['type'].startswith('pcb_silkscreen') and (not e.get('pcb_component_id') or pc.get(e['pcb_component_id'],'').startswith('TP_')))]
for i,(tx,x,y) in enumerate((('POWER',6.425,9.4),('DATA',-5.6,11.2))):
  out.append(dict(type='pcb_silkscreen_text',pcb_silkscreen_text_id=f'port_label_{i}',anchor_alignment='center',anchor_position=dict(x=x,y=y),font='tscircuit2024',font_size=.9,layer='bottom',text=tx,ccw_rotation=0,pcb_component_id=None,subcircuit_id=SUB,is_knockout=True,knockout_padding=dict(left=.2,right=.2,top=.2,bottom=.2)))
bx=silkclip.pad_boxes(out)
for e in out: # move pin-1 dots off pads instead of dropping them
  if e['type']=='pcb_silkscreen_circle':
    e['radius']=min(e['radius'],.15); c=e['center']; q=e['radius']+.05+.05
    if silkclip.inside(bx,e['layer'],c['x'],c['y'],q):
      best=None
      for k in range(1,40):
        for a in range(0,360,15):
          x=c['x']+k*.05*math.cos(math.radians(a));y=c['y']+k*.05*math.sin(math.radians(a))
          if not silkclip.inside(bx,e['layer'],x,y,q) and max(abs(x),abs(y))<12: best=(x,y);break
        if best: break
      print('dot moved',pc[e['pcb_component_id']],round(k*.05,2)); e['center']=dict(x=round(best[0],3),y=round(best[1],3))
placed=[]
silkseg=[(e['layer'],LineString([(p['x'],p['y']) for p in e['route']])) for e in out if e['type']=='pcb_silkscreen_path' and len(e['route'])>1]
silkseg+=[(e['layer'],Point(e['center']['x'],e['center']['y']).buffer(e['radius'])) for e in out if e['type']=='pcb_silkscreen_circle']
from shapely import STRtree
sb=[g for l,g in silkseg if l=='bottom']; stree=STRtree(sb)
def tw(t,s): return len(t)*s*.62/2+.08
for e in out:
  if e['type']=='pcb_silkscreen_text': p=e['anchor_position'];placed.append((e['layer'],p['x'],p['y'],tw(e['text'],e['font_size'])+.25,e['font_size']/2+.25))
for n_,tx in (('TP_RST','RST'),('TP_SWDIO','DIO'),('TP_SWCLK','CLK'),('TP_3V3','3V3'),('TP_GND','GND')):
  X,Y,_,_=pl[n_]; best=None
  for s in(.8,.7,.6):
    for a90 in(0,90):
      hw,hh=tw(tx,s),s/2+.05
      if a90: hw,hh=hh,hw
      for ix in range(-50,51):
        for iy in range(-50,51):
          x,y=X+ix*.05,Y+iy*.05; D=math.hypot(ix,iy)*.05
          if best and best[0]<=D+(.8-s)*6: continue
          if max(abs(x)+hw,abs(y)+hh)>12.0: continue
          if any(math.hypot(max(abs(x-u)-hw,0),max(abs(y-v)-hh,0))<2.9 for u in(-S,S) for v in(-S,)): continue
          if any(q[0]=='bottom' and abs(q[1]-x)<q[3]+hw+.08 and abs(q[2]-y)<q[4]+hh+.08 for q in bx+placed): continue
          if any(math.hypot(x-pl[m][0],y-pl[m][1])<D for m in pl if m.startswith('TP_') and m!=n_): continue
          if NOTCH.buffer(.2).intersects(box(x-hw,y-hh,x+hw,y+hh)): continue
          R_=box(x-hw-.12,y-hh-.12,x+hw+.12,y+hh+.12)
          if any(sb[k].intersects(R_) for k in stree.query(R_)): continue
          best=(D+(.8-s)*6,x,y,s,a90,hw,hh)
  if not best: print('no room for label',tx); continue
  _,x,y,s,a90,hw,hh=best; placed.append(('bottom',x,y,hw,hh)); print('label',tx,round(math.hypot(x-X,y-Y),2),'mm away, size',s,a90)
  out.append(dict(type='pcb_silkscreen_text',pcb_silkscreen_text_id='label_'+n_,anchor_alignment='center',anchor_position=dict(x=round(x,3),y=round(y,3)),font='tscircuit2024',font_size=s,layer='bottom',text=tx,ccw_rotation=a90,pcb_component_id=None,subcircuit_id=SUB))
out,nc,nd=silkclip.clip(out); print('silk clipped',nc,'dropped',nd,'pads touched',silkclip.count(out))
# ---- pours: GND on all layers where free
def copper(layer,other):
  G=[]
  for e,pn,g in padinfo:
    if layer in player(e) and (pn!='GND')==other: G.append(g)
  for e in out:
    if e['type']=='pcb_trace' and (e['source_net_id']!=netid['GND'])==other:
      for a,b in zip(e['route'],e['route'][1:]):
        if a['layer']==layer: G.append(LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(a['width']/2,16))
    if e['type']=='pcb_via' and (e['source_net_id']!=netid['GND'])==other: G.append(Point(e['x'],e['y']).buffer(.225,16))
  return G
holes=[Point(e['x'],e['y']).buffer(e['hole_diameter']/2+.25,24) for e in out if e['type']=='pcb_hole']
np=0
for layer in LN:
  clear=.2
  A=box(-HB+.3,-HB+.3,HB-.3,HB-.3)
  cut=[g.buffer(clear,8) for g in copper(layer,True)]+holes
  cut+=[Point(x*S,-S).buffer(KR+.02,48) for x in(-1,1)]+[NOTCH.buffer(.3,24)]
  A=A.difference(unary_union(cut)).buffer(-.1,8).buffer(.1,8).simplify(.004)
  if layer in('top','bottom'): # direct contact to pads is fine for vias; pads get solid connection only through existing traces: keep thermal gap
    g=[q.buffer(.2,8) for e,pn,q in padinfo if pn=='GND' and layer in player(e) and not(pc[e['pcb_component_id']].startswith('U_') and q.area>2)]
    A=A.difference(unary_union(g)).buffer(-.1,8).buffer(.1,8).simplify(.004)
  anch=[Point(e['x'],e['y']) for e in out if e['type']=='pcb_via' and e['source_net_id']==netid['GND']]
  anch+=[Point(e['x'],e['y']) for e,pn,q in padinfo if e['type']=='pcb_plated_hole' and pn=='GND' and layer.startswith('inner')]
  keep=[g for g in (A.geoms if hasattr(A,'geoms') else [A]) if g.area>.15 and any(g.contains(a) for a in anch)]
  print(layer,'pour pieces',len(keep),'area',round(sum(g.area for g in keep),1))
  for g in sorted(keep,key=lambda g:-g.area):
    ring=lambda r:dict(vertices=[dict(x=round(x,4),y=round(y,4)) for x,y in list(r.coords)[:-1]])
    out.append(dict(type='pcb_copper_pour',shape='brep',pcb_copper_pour_id=f'gnd_{layer}_{np}',layer=layer,covered_with_solder_mask=True,brep_shape=dict(outer_ring=ring(g.exterior),inner_rings=[ring(r) for r in g.interiors]),source_net_id=netid['GND'],source_trace_id=trn.get(netid['GND']),subcircuit_connectivity_map_key=key['GND'],subcircuit_id=SUB)); np+=1
import schfix; out,nfix=schfix.fix(out); print('schematic: A4 frames centred, long wires replaced by labels:',nfix)
json.dump(out,open(sys.argv[3],'w'))
