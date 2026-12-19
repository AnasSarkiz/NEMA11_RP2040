from enclosure import *
import trimesh,numpy as np,os
from trimesh.util import concatenate as J
def M(w,tol=.03):
  o=[]
  for s in w.vals():
    v,t=s.tessellate(tol,.2); m=trimesh.Trimesh([[p.x,p.y,p.z] for p in v],t); m.merge_vertices(); o.append(m)
  return J(o)
b=pcb
for x in(-6.425,6.425): b=b.union(bx(x-4.47,x+4.47,13.02-7.35,13.02,ZT,ZT+3.25).edges('|Y and >Z').fillet(1.3)).union(bx(x-4.4,x+4.4,5.8,12.2,ZT-.2,ZT+.2))   # USB-C
b=b.union(cyl(3.65,-8.4,2.5,ZT-.2,ZT+5.4))                       # tallest part
x0,y0,x1,y1=next((q[2],q[3],q[4],q[5]) for q in json.load(open('parts.json')) if q[0]=='J_MOTOR'); b=b.union(bx(x0,x1,y0,y1,ZT-.2,ZT+2.95))   # motor connector
def mot(zb):
  m=moto(zb,0)
  for sx in(-1,1):
    for sy in(-1,1): # stepped corners, 2.5 mm down
      ax,ay=sx*S,sy*S; m=m.cut(cyl(ax,ay,2.9,SEAT,1)).cut(bx(*side(sx,S,15),*side(sy,S-2.9,15),SEAT,1)).cut(bx(*side(sx,S-2.9,15),*side(sy,S,15),SEAT,1))
  for sx in(-1,1):
    for sy in(-1,1): m=m.cut(cyl(sx*S,sy*S,2.1,SEAT,1)).cut(cyl(sx*S,sy*S,1.4,zb-1,1))
  return m
full,short=mot(-31.5),mot(-12)
full,short=[m.cut(cyl(0,0,3.55,-3,1)) for m in(full,short)]   # rear recess, shaft end at its floor
vol=lambda a,c:(lambda q:sum(x.Volume() for x in q.solids().vals()) if q.solids().size() else 0)(a.intersect(c))
real=sum(p[0].val().Volume() for p in parts.values())
for zz in(-2.4,-1.2,-.6): q=bx(-15,15,-15,15,zz,zz+.02); print('corner shape vs real motor at',zz,'extra/missing mm2',round(vol(full.intersect(q).cut(motor_raw),q)/.02,2),round(vol(motor_raw.intersect(q).intersect(bx(-14.1,14.1,-14.1,14.1,-9,1)).cut(full),q)/.02,2))
print('board solids',b.solids().size(),b.val().isValid(),'hits base',round(vol(b,base),3),'hits lid (USB squeeze expected)',round(vol(b,lid),3),'bolts',round(sum(vol(b,s) for s in screw+front+[shank]),3))
for n,m in(('full',full),('short',short)):
  print('motor',n,'solids',m.solids().size(),m.val().isValid(),'bolts/base overlap',round(sum(vol(m,s) for s in screw+front),3),round(vol(m,base),3),'cm3',round(m.val().Volume()/1000,1),'open through',[m.intersect(cyl(sx*S,sy*S,1.3,-40,5)).solids().size()==0 for sx in(-1,1) for sy in(-1,1)])
os.makedirs('stl-simple',exist_ok=True)
def ex(m,f): m=m.copy(); m.apply_translation([0,0,-m.bounds[0][2]]); m.export('stl-simple/'+f); print(f,np.round(m.extents,2),'watertight',m.is_watertight,'triangles',len(m.faces))
ex(M(b),'NEMA11-v2.4-pcb-simple.stl'); ex(M(full),'NEMA11-v2.4-motor-simple.stl'); ex(M(short),'NEMA11-v2.4-motor-simple-short.stl')
G=dict(motor=M(full),base=M(base),pcb=M(b),lid=M(lid))
J(list(G.values())).export('stl-simple/NEMA11-v2.4-simple-assembled.stl')
J([g.copy().apply_translation([0,0,dict(motor=0,base=8,pcb=20,lid=32)[n]]) for n,g in G.items()]).export('stl-simple/NEMA11-v2.4-simple-exploded.stl')
B=[p[0].val().BoundingBox() for p in parts.values()]; print('overall with parts: height',round(max(q.zmax for q in B)-min(q.zmin for q in B),2),'x 24.6, y',round(13.02+12.3,2))
