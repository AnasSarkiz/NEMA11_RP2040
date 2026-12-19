from enclosure import *
import trimesh,numpy as np
def M(w,tol=.03):
  sh=[w] if not isinstance(w,cq.Workplane) else w.vals(); o=[]
  for s in sh:
    v,t=s.tessellate(tol,.2); m=trimesh.Trimesh([[p.x,p.y,p.z] for p in v],t); m.merge_vertices(); o.append(m)
  return trimesh.util.concatenate(o)
J=trimesh.util.concatenate; import os
LS=J([M(lidscrew)]); G=dict(m2=LS,motor=M(mot4,.05),short=J([M(b) for b in front]+[M(b) for b in fsleeve]),base=M(base),lid=M(lid),long=J([M(b) for b in screw]),sleeves=J([M(b) for b in sleeve]),pcb=J([M(pcb)]+[M(p[0]) for p in parts.values()]+[M(u) for u in usb.values()]+[M(l) for l in legs]))
OFF=dict(short=36,base=6,pcb=40,sleeves=40,lid=54,m2=68,long=94)
os.makedirs('stl',exist_ok=True); out=lambda f,o:J([g.copy().apply_translation([0,0,o.get(n,0)]) for n,g in G.items()]).export('stl/'+f.replace('v2-','v2.4-'))
out('NEMA11-v2-full-assembled.stl',{}); out('NEMA11-v2-full-exploded.stl',OFF)
b=G['base'].copy(); b.apply_translation([0,0,2.5]); b.export('stl/NEMA11-v2.4-base.stl')
l=G['lid'].copy(); l.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[0,1,0])); l.apply_translation([0,0,13.2]); l.export('stl/NEMA11-v2.4-lid.stl')
G['motor'].export('stl/NEMA11-v2.4-motor-4-empty-holes.stl'); G['pcb'].export('stl/NEMA11-v2.4-pcb-with-parts.stl')
def one(w,x,y,f): m=M(w).copy(); m.apply_translation([-x,-y,-m.bounds[0][2]]); m.export('stl/'+f.replace('v2-','v2.4-')); print(f,np.round(m.extents,2),m.is_watertight)
one(bolt(-S,-S,STEP+WASH,2.25,1.5),-S,-S,'NEMA11-v2-bolt-long-x2.stl'); one(front[0],-S,S,'NEMA11-v2-bolt-short-x2.stl'); one(sleeve[0],-S,-S,'NEMA11-v2-sleeve-long-x2.stl'); one(fsleeve[0],-S,S,'NEMA11-v2-sleeve-short-x2.stl')
one(lidscrew,XS,YS,'NEMA11-v2-lid-screw-M2x12-x1.stl'); print('base/lid watertight',G['base'].is_watertight,G['lid'].is_watertight,np.round(b.bounds[0],2),np.round(l.bounds,2).tolist())
a=cq.Assembly()
for n,w,c in(('motor',mot4,(.4,.4,.43)),('base',base,(.23,.25,.29)),('pcb',pcb,(.08,.36,.2)),('lid',lid,(.93,.47,.16))): a.add(w,name=n,color=cq.Color(*c))
for k,L in dict(long_bolt=screw,short_bolt=front,long_sleeve=sleeve,short_sleeve=fsleeve,lid_screw=[lidscrew]).items():
  for i,w in enumerate(L): a.add(w,name=f'{k}_{i}')
a.save('stl/NEMA11-v2.4-assembly.step')
