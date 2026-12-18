# independent of the router: exact shapes from the circuit JSON only
import json,sys
from collections import defaultdict
from shapely.geometry import Point,LineString,Polygon,box
from shapely import affinity,STRtree
d=json.load(open(sys.argv[1])); LN=['top','inner1','inner2','bottom']
sc={e['source_component_id']:e['name'] for e in d if e['type']=='source_component'}; pc={e['pcb_component_id']:sc[e['source_component_id']] for e in d if e['type']=='pcb_component'}
sp={e['source_port_id']:e for e in d if e['type']=='source_port'};pp={e['pcb_port_id']:e for e in d if e['type']=='pcb_port'}
kn={e['subcircuit_connectivity_map_key']:e['name'] for e in d if e['type']=='source_net'}
I=[] # shape,layers,net,label,kind
def shp(e):
  if 'points' in e: return Polygon([(p['x'],p['y']) for p in e['points']])
  w=e.get('width') or e.get('outer_width') or 2*e['radius'];h=e.get('height') or e.get('outer_height') or 2*e['radius']
  if e['shape']=='rect': return box(e['x']-w/2,e['y']-h/2,e['x']+w/2,e['y']+h/2)
  r=min(w,h)/2; g=LineString([(-(w/2-r),-(h/2-r)),(w/2-r,h/2-r)]); g=(g if g.length else Point(0,0)).buffer(r,32)
  return affinity.translate(affinity.rotate(g,e.get('ccw_rotation') or 0,origin=(0,0)),e['x'],e['y'])
for e in d:
  t=e['type']
  if t in('pcb_smtpad','pcb_plated_hole'):
    s=sp[pp[e['pcb_port_id']]['source_port_id']] if e.get('pcb_port_id') else {}
    n=kn.get(s.get('subcircuit_connectivity_map_key')); I.append((shp(e),LN if t=='pcb_plated_hole' else [e['layer']],n or 'NC:'+str(e.get('pcb_smtpad_id') or e.get('pcb_plated_hole_id')),pc[e['pcb_component_id']]+'.'+str(s.get('name')),'pad'))
  elif t=='pcb_via': I.append((Point(e['x'],e['y']).buffer(e['outer_diameter']/2,32),LN,kn[e['subcircuit_connectivity_map_key']],e['pcb_via_id'],'via'))
  elif t=='pcb_trace':
    for a,b in zip(e['route'],e['route'][1:]): I.append((LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(a['width']/2,16),[a['layer']],kn[e['subcircuit_connectivity_map_key']],e['pcb_trace_id'],'trace'))
  elif t=='pcb_copper_pour':
    b=e['brep_shape'];V=lambda r:[(v['x'],v['y']) for v in r['vertices']]; I.append((Polygon(V(b['outer_ring']),[V(r) for r in b['inner_rings']]).buffer(0),[e['layer']],kn[e['subcircuit_connectivity_map_key']],e['pcb_copper_pour_id'],'pour'))
G=[i[0] for i in I]; tree=STRtree(G); par=list(range(len(I)))
def f(a):
  while par[a]!=a: par[a]=par[par[a]];a=par[a]
  return a
bad=[];mn=9;shorts=0
for a,i in enumerate(I):
  for b in tree.query(i[0].buffer(.151)):
    if b<=a: continue
    j=I[b]
    if not set(i[1])&set(j[1]): continue
    q=i[0].distance(j[0])
    if i[2]==j[2]:
      if q<=1e-6: par[f(a)]=f(b)
    else:
      if i[4]==j[4]=='pad' and i[3].split('.')[0]==j[3].split('.')[0]: continue
      mn=min(mn,q); shorts+=q<=0
      if q<.15-1e-4: bad.append((round(q,4),i[2],i[3],j[2],j[3],i[1] if len(i[1])==1 else j[1]))
nets=defaultdict(set);pn=defaultdict(int)
for a,i in enumerate(I):
  if i[4]=='pad' and not i[2].startswith('NC'): nets[i[2]].add(f(a));pn[i[2]]+=1
split={n:len(s) for n,s in nets.items() if len(s)>1}
print('nets',len(nets),'split',split); print('clearance violations',len(bad),'shorts',shorts,'min',round(mn,4)); [print(' ',b) for b in sorted(bad)[:25]]
# paste: every opening must sit on copper of its own part and be centred on that pad or leg
pst=[];np_=0
for e in d:
  if e['type']=='pcb_solder_paste':
    np_+=1; own=[i[0] for i in I if i[4]=='pad' and e['layer'] in i[1] and i[3].split('.')[0]==pc.get(e.get('pcb_component_id'))]
    g=shp(e).buffer(0); c=g.centroid
    q=min(own,key=lambda o:o.centroid.distance(c),default=None); off=q.centroid.distance(c) if q else 9; over=g.difference(q.buffer(.005)).area if q else 9
    if over>.02: pst.append((pc.get(e.get('pcb_component_id')),round(off,3),round(over,3)))
print('paste openings',np_,'off their pads',pst)
w=[a['width'] for e in d if e['type']=='pcb_trace' for a in e['route']];print('min trace',min(w))
V=[(e['x'],e['y'],e['hole_diameter']) for e in d if e['type']=='pcb_via']
H=[Point(x,y).buffer(h/2) for x,y,h in V]+[LineString([(e['x'],e['y']-(e['hole_height']-e['hole_width'])/2),(e['x'],e['y']+(e['hole_height']-e['hole_width'])/2)]).buffer(e['hole_width']/2) for e in d if e['type']=='pcb_plated_hole']+[Point(e['x'],e['y']).buffer(e['hole_diameter']/2) for e in d if e['type']=='pcb_hole']
hh=min((H[a].distance(H[b]),a,b) for a in range(len(H)) for b in range(a)); print('min hole-hole',round(hh[0],3),'vias',len(V))
np=[H[-k-1] for k in range(sum(e['type']=='pcb_hole' for e in d))]; print('min NPTH-copper',round(min(n.distance(g) for n in np for g in G),3))
B=Polygon([(p['x'],p['y']) for p in next(e for e in d if e['type']=='pcb_board')['outline']]); print('outline valid',B.is_valid,'area',round(B.area,1),'copper inside',all(B.contains(g) for g in G),'min copper-edge',round(min(B.exterior.distance(g) for g in G),3))
vip=[(i[3],j[3]) for a,i in enumerate(I) if i[4]=='via' for b in tree.query(i[0]) for j in[I[b]] if j[4]=='pad' and i[0].intersects(j[0])]; print('vias touching pads',len(vip),sorted({j for _,j in vip}))
ko=[Point(x,-11.5).buffer(2.79) for x in(-11.5,11.5)]; print('copper in screw keepouts, any layer',sorted({i[3] for i in I for k in ko if i[0].intersection(k).area>1e-4}))
print('trace length',round(sum(((a['x']-b['x'])**2+(a['y']-b['y'])**2)**.5 for e in d if e['type']=='pcb_trace' for a,b in zip(e['route'],e['route'][1:]))))
