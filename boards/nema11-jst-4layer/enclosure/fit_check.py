"""v2.4 mechanical checks: real part models against base and lid, tolerance stack, screw."""
from enclosure import *
import trimesh,numpy as np,sys,json,math
from real import load
tri=lambda w,t=.02:(lambda v:trimesh.Trimesh([[p.x,p.y,p.z] for p in v[0]],v[1]))(w.val().tessellate(t,.15))
E={'base':tri(base),'lid':tri(lid)}; print('watertight',{k:m.is_watertight for k,m in E.items()})
def pts(V,F,step=.06):
  m=trimesh.Trimesh(V,F,process=False); n=int(min(40000,max(400,m.area/step**2))); return np.vstack([V[np.unique(F)],trimesh.sample.sample_surface(m,n,seed=1)[0]])
pq={k:trimesh.proximity.ProximityQuery(m) for k,m in E.items()}
def gaps(P,show):
  o={}
  for k,m in E.items():
    b=m.bounds; hit=[]
    for n,p in P.items():
      p=p[(p>b[0]-.6).all(1)&(p<b[1]+.6).all(1)]
      if not len(p): continue
      d=-pq[k].signed_distance(p)   # positive = free gap
      hit.append((round(float(d.min()),2),n,np.round(p[d.argmin()],1).tolist(),int((d<-.02).sum())))
    hit.sort(); o[k]=hit; print(show,k,'smallest gaps mm:'); [print('   ',*h) for h in hit[:5]]
  return o
for bd,xtra in(('nema11-jst-4layer',None),('nema11-ch32-4layer','parts_b.json')):
  R,miss=load(bd); P={n:pts(V,F) for n,(V,F,_) in R.items()}
  if miss:
    bxs={e[0]:e for e in json.load(open(xtra))}; H=dict(U_LDO=1.6,U_MCU=1.75,U_DRV=1.2,R_ISEN_A=.7,R_ISEN_B=.7)
    for n in miss:
      _,l,x0,y0,x1,y1=bxs[n]; z=(ZT,ZT+H[n]) if l=='top' else (ZB-H[n],ZB); P[n]=np.array([[x,y,w] for x in np.linspace(x0,x1,20) for y in np.linspace(y0,y1,20) for w in z])
  ol=[(p['x'],p['y']) for p in next(e for e in json.load(open(f'../../{bd}/index.circuit.json')) if e['type']=='pcb_board')['outline']]
  bm=trimesh.creation.extrude_polygon(__import__('shapely').Polygon(ol),1.6); bm.apply_translation([0,0,ZB]); P['bare board']=pts(bm.vertices,bm.faces)
  print('=====',bd,len(P),'bodies, no model for',miss); gaps(P,bd[7:11])
  sc=cyl(XS,YS,1.0,ZB,HS).val(); tr=trimesh.proximity.ProximityQuery(tri(lidscrew)); q=sorted((round(float(-tr.signed_distance(p[(abs(p-[0,11,8])<6).all(1)]).max()),2),n) for n,p in P.items() if (abs(p-[0,11,8])<6).all(1).any()); print('  lid screw to nearest:',q[:5])
def spec(x): # USB-C cable overmold at the largest size the USB-C spec allows (12.35 x 6.5 mm)
  return cq.Workplane('XZ',origin=(x,13.45+18,ZT+1.63)).rect(12.35,6.5).extrude(18).edges('|Y').fillet(2.4)
V=lambda a,b:(lambda q:sum(x.Volume() for x in q.solids().vals()) if q.solids().size() else 0)(a.intersect(b))
p1,p2=spec(-6.425),spec(6.425); print('largest allowed plugs: hit lid',[round(V(lid,p),3) for p in(p1,p2)],'base',[round(V(base,p),3) for p in(p1,p2)],'screw',round(V(lidscrew,p1),3),'each other',round(V(p1,p2),3),'gap between plugs',round(12.85-12.35,2))
Le=ZB-max(TIP,0); 
for mat,ts in(('SLS/MJF nylon PA12',45),('tough resin',35),('FDM PLA/PETG, across layers',20)):
  tau=.577*ts; F=math.pi*1.8*Le*tau*.6; print(f'screw pull-out, {mat}: about {F:.0f} N (strength {ts} MPa, 60% thread contact, {Le:.1f} mm deep)')
