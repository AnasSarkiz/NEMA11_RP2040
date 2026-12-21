# NEMA11 JST enclosure concept. z=0 is the motor's flat back; units mm.
import cadquery as cq, json, math
S=11.5; O=14.1; R=3.0; WI=12.55          # screw axis, outer half width, corner radius, inner half width
FL=1.5; ZB=4.5; ZT=ZB+1.6; IN=12.0; TOP=13.2; SEAT=-2.5; STEP=11.0   # floor, board bottom/top, lid inside/top, motor corner seat, screw-head step
sq=lambda h,z0,z1,r:cq.Workplane('XY').workplane(offset=z0).rect(2*h,2*h).extrude(z1-z0).edges('|Z').fillet(r)
cyl=lambda x,y,r,z0,z1:cq.Workplane('XY').workplane(offset=z0).center(x,y).circle(r).extrude(z1-z0)
bx=lambda x0,x1,y0,y1,z0,z1:cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
outer=lambda z0,z1:sq(O,z0,z1,R); inner=lambda z0,z1:sq(WI,z0,z1,.6)
MOT='../../../imports/motor/11HS12-0674S.step'
motor=cq.importers.importStep(MOT).translate((0,0,-31.5)).rotate((0,0,0),(0,0,1),-90)
motor_raw=cq.Workplane(obj=max(motor.solids().vals(),key=lambda s:s.Volume())); motor_body=None
# ---- base
OPEN=O-2.2; OR=1.5; RIB=.20; SL=.8; HZ=-.6   # enclosure corner radius, crush-rib squeeze, lid slide travel, front bolt seat
outer=lambda z0,z1:sq(O,z0,z1,OR); moto=lambda z0,z1:sq(O,z0,z1,R)
side=lambda sx,a,b:(a,b) if sx>0 else (-b,-a)
base=outer(0,ZT).cut(inner(FL,ZT+1)).cut(sq(OPEN,-1,FL+1,1.8))   # open frame: 2.2 mm rim and no floor, as on the NEMA14 v0.1.29 two-piece base
for sx in(-1,1):
  base=base.union(cyl(sx*S,-S,2.8,SEAT,0.2).intersect(moto(SEAT,1)))                # rear feet
  base=base.union(cyl(sx*S,S,2.8,SEAT,0.2).intersect(moto(SEAT,1)))                 # front feet, bolted down under the board
  base=base.union(cyl(sx*S,-S,2.75,0,ZB).intersect(outer(0,20)))
  base=base.union(cyl(sx*S,S,2.9,HZ-.2,FL+.1).intersect(outer(0,20)))
# board supports right under the USB connectors, and along the rear edge
base=base.union(bx(6.1,9.2,8.3,WI+.1,0,ZB)).union(bx(-9.2,-3.0,9.2,WI+.1,0,ZB)).union(bx(-1.2,4.1,11.6,WI+.1,0,ZB)).union(bx(-7.5,7.5,-WI-.1,-11.5,0,ZB))
# nubs that take the sideways and in/out play of the board
for sx in(-1,1): base=base.union(bx(*side(sx,12.35,WI+.1),1.2,2.8,FL,ZT))
base=base.union(bx(-1.2,1.2,12.35,WI+.1,FL,ZT)).union(bx(-5,5,-WI-.1,-12.35,FL,ZT))
for sx in(-1,1):
  base=base.cut(cyl(sx*S,-S,2.12,-5,20)).cut(cyl(sx*S,S,1.85,-5,HZ+.1)).cut(cyl(sx*S,S,2.12,HZ,ZT+1))
  base=base.cut(bx(*side(sx,WI-.1,13.4),3.1,7.2,3.1,ZT+1)).cut(bx(*side(sx,WI-.1,13.4),3.1,8.1,3.1,4.45))   # slide-lock slot, then the pocket behind it
base=base.cut(bx(-15,15,13.4,15,4.4,ZT+1))
# built as relief boxes that stop short of the corner feet
for q in((-8.6,8.6,-15,15),(-15,15,-8.8,8.6)): base=base.cut(bx(*q,-.5,.15),clean=False)
for k in range(4): base=base.cut(bx(-15,-WI+.1,-8.4+k*1.7,-7.5+k*1.7,2.0,4.1))
# M2 x 12 lid screw between the USB ports: bites 4.3 mm into this boss
XS,YS,HS=0,11.65,TOP-1.0; TIP=HS-12
base=base.union(bx(-2.6,2.6,10.15,WI+.1,0,ZB)).cut(cyl(XS,YS,.8,-1,ZT+1))
for x in(-6.425,6.425): base=base.cut(bx(x-4.8,x+4.8,12.35,15,ZT-.2,ZT+1))   # 0.25 mm free under the USB shells
base=base.cut(bx(-11.8,-5.9,-9.0,-3.0,2.2,ZB+.05).intersect(cyl(-S,-S,2.9,0,ZB)),clean=False)   # room for the buzzer
# ---- lid
lid=outer(ZT,TOP).edges('>Z').fillet(.7).cut(inner(ZT-1,IN))
for sx in(-1,1):
  lid=lid.union(cyl(sx*S,-S,2.75,ZT,STEP).intersect(outer(0,20)))
  lid=lid.union(cyl(sx*S,-S,3.75,STEP-1.2,TOP-.01).intersect(outer(0,TOP)))
  pocket=cyl(sx*S,-S,2.75,STEP,20).union(bx(*side(sx,S,16),-S-5,-S+2.75,STEP,20)).union(bx(*side(sx,S-2.75,16),-16,-S,STEP,20))
  lid=lid.cut(pocket).cut(cyl(sx*S,-S,2.12,-5,20))
UT=ZT+3.25
for x in(-6.425,6.425):
  lid=lid.union(bx(x-3.6,x+3.6,6.2,WI+.05,UT+.05,IN+.1))                            # solid block over each USB shell
  for q in(-2.6,0,2.6): lid=lid.union(bx(x+q-.3,x+q+.3,6.6,12.4,UT-RIB,UT+.1))        # crush ribs, squeeze the shell onto the base
  lid=lid.cut(cq.Workplane('XZ',origin=(x,16,ZT+1.63)).rect(9.3,3.55).extrude(3.5).edges('|Y').fillet(1.7)).cut(bx(x-4.65,x+4.65,12.5,16,ZT-1,ZT+1.6))
lid=lid.union(bx(-8.4,.4,-WI-.05,-11.6,ZT,IN+.1))                                     # rear clamp on the board edge
lid=lid.cut(bx(-15,15,13.4,15,ZT-1,11.1))
lid=lid.cut(bx(-15,-WI+.1,-9.1,-1.3,ZT-1,ZT+3.7))
post=cyl(XS,YS,1.75,ZT+.05,IN+.1).union(bx(-1.75,1.75,YS,WI+.05,ZT+.05,IN+.1)).cut(bx(-3,3,5,11.0,ZT-1,ZT+1.0))
lid=lid.union(post).cut(cyl(XS,YS,1.15,ZT-2,20)).cut(cyl(XS,YS,2.1,HS,20)).cut(bx(-2.1,2.1,YS,16,HS,20))   # head pocket, open to the front
lid=lid.cut(cyl(-.15,8.4,.75,IN-1,20)).cut(cyl(-10.55,1.35,.75,IN-1,20))
for k in range(6): lid=lid.cut(bx(-6.6+k*1.6,-5.8+k*1.6,-10.4,-5.0,IN-1,20))
for sx in(-1,1): # rigid slide-lock tabs: drop in, slide 0.8 mm towards the ports, then the rear bolts stop it sliding back
  lid=lid.union(bx(*side(sx,12.70,13.25),4.0,6.9,3.2,ZT+.1)).union(bx(*side(sx,12.70,13.25),6.8,7.9,3.25,4.37)).union(bx(*side(sx,12.6,13.35),3.8,7.1,ZT,ZT+.6))
# ---- board
d=json.load(open('../index.circuit.json'))
ol=[(p['x'],p['y']) for p in next(e for e in d if e['type']=='pcb_board')['outline']]
pcb=cq.Workplane('XY').workplane(offset=ZB).polyline(ol).close().extrude(1.6)
H={'J_MOTOR':2.95,'C_BULK':5.4,'L_BUCK':1.8,'BZ1':2.0,'U_PD':1.75,'U_ENCODER':1.75,'U_MCU':.9,'U_DRV':.9,'U_BUCK':1.1,'U_ESD':1.45,'U_FLASH':.6,'Y_MCU':.9,'D_PD':1.1,'D_DATA':1.1,'D_TVS':1.1,'D_BUZZER':1.1,'C_BUCK_IN':1.8,'C_BUCK_OUT1':1.45,'C_BUCK_OUT2':1.45,'D_PWR':.8,'D_STATUS':.4}
parts={}
for n,l,x0,y0,x1,y1 in json.load(open('parts.json')):
  if n.startswith('TP_') or n in('J_PD','J_DATA','U_ENCODER'): continue
  h=H.get(n,.85 if (x1-x0)*(y1-y0)>1.1 else .6)
  b=bx(x0,x1,y0,y1,*((ZT,ZT+h) if l=='top' else (ZB-h,ZB)))
  if n=='C_BULK': b=bx(x0+.0,x1-.0,-10.95,-5.85,ZT,ZT+.8).union(cyl(3.65,-8.4,2.5,ZT,ZT+5.4))
  parts[n]=(b,l)
usb={}
for n,x in(('J_DATA',-6.425),('J_PD',6.425)):
  s=cq.Workplane('XZ',origin=(x,13.02,ZT+1.63)).rect(8.94,3.24).extrude(7.35).edges('|Y').fillet(1.4)
  usb[n]=s.faces('>Y').shell(-.3) if False else s.cut(cq.Workplane('XZ',origin=(x,13.1,ZT+1.63)).rect(8.34,2.6).extrude(6.3).edges('|Y').fillet(1.2)).union(bx(x-3.3,x+3.3,7,12.4,ZT+1.28,ZT+1.98))
legs=[bx(x-.3,x+.3,y-.6,y+.6,ZT-.85,ZT+.5) for c in(-6.425,6.425) for x in(c-4.325,c+4.325) for y in(6.01,10.19)]
lidscrew=cyl(XS,YS,1.0,TIP,HS).union(cyl(XS,YS,1.9,HS,HS+1.3)); shank=cyl(XS,YS,1.0,ZB,HS)
DEEP=-24.0
def bolt(x,y,seat,r,h): return cyl(x,y,1.25,DEEP,seat).union(cyl(x,y,r,seat,seat+h).cut(cq.Workplane('XY').workplane(offset=seat+h*.4).center(x,y).polygon(6,1.73).extrude(3)))
WASH=.5
screw=[bolt(sx*S,-S,STEP+WASH,2.25,1.5).union(cyl(sx*S,-S,2.5,STEP,STEP+WASH)) for sx in(-1,1)]; front=[bolt(sx*S,S,HZ,2.0,1.5) for sx in(-1,1)]
sleeve=[cyl(sx*S,-S,2.0,SEAT,STEP-.1).cut(cyl(sx*S,-S,1.32,-9,20)) for sx in(-1,1)]; fsleeve=[cyl(sx*S,S,1.75,SEAT,HZ-.1).cut(cyl(sx*S,S,1.32,-9,20)) for sx in(-1,1)]
mot4=motor_raw
for sx in(-1,1):
  for sy in(-1,1): mot4=mot4.cut(cyl(sx*S,sy*S,2.1,SEAT,1)).cut(cyl(sx*S,sy*S,1.4,DEEP-.5,SEAT+.1))
def plug(x):
  m=cq.Workplane('XZ',origin=(x,13.45+18,ZT+1.63)).rect(10.5,6.0).extrude(18).edges('|Y').fillet(2.4)
  return m.union(cq.Workplane('XZ',origin=(x,13.45,ZT+1.63)).rect(8.25,2.4).extrude(6.2).edges('|Y').fillet(1.15)), cq.Workplane('XZ',origin=(x,13.45+32,ZT+1.63)).circle(1.8).extrude(14)
encoder=bx(-2.45,2.45,-3,3,ZB-1.7,ZB); magnet=lambda t:cyl(0,0,3.0,-2.9,-2.9+t)
if __name__=='__main__':
  vol=lambda a,b:(lambda q:sum(x.Volume() for x in q.solids().vals()) if q.solids().size() else 0)(a.intersect(b))
  board=dict({'pcb':pcb},**{k:p[0] for k,p in parts.items()},**{f'leg{i}':g for i,g in enumerate(legs)}); allb=screw+front+sleeve+fsleeve
  for n,e in(('base',base),('lid',lid)):
    print(n,'solids',e.solids().size(),'valid',e.val().isValid(),[round(v,2) for v in(e.val().BoundingBox().zmin,e.val().BoundingBox().zmax)])
    print('  board hits',{k:round(vol(e,p),3) for k,p in board.items() if vol(e,p)>1e-3},'usb squeeze',[round(vol(e,u),3) for u in usb.values()],'motor',round(vol(e,mot4),3),'bolts',round(sum(vol(e,x) for x in allb),3),'plugs',[round(vol(e,plug(x)[0]),3) for x in(-6.425,6.425)])
  print('base/lid',round(vol(base,lid),3),'front bolts/board',round(sum(vol(f,p) for f in front for p in board.values()),3),'bolts/motor',round(sum(vol(b,mot4) for b in allb),3))
  # assembly path: lid 0.8 mm back, lowered, must be free; then slide
  free=dict(board); free.update({'base':base})
  for dz in(6,3,1.5,.5,0.02):
    L=lid.translate((0,-SL,dz)); print('  lowering lid, height',dz,{k:round(vol(L,p),3) for k,p in free.items() if vol(L,p)>1e-3})
  for dy in(-.6,-.4,-.2): L=lid.translate((0,dy,0.0)); print('  sliding',dy,{k:round(vol(L,p),3) for k,p in free.items() if vol(L,p)>1e-3})
  up=lid.translate((0,0,.35)); print('  lid lifted 0.35 mm when locked: hits the base catch',round(vol(up,base),3),'mm3')
  origs=[cyl(sx*S,-S,2.02,SEAT,.1) for sx in(-1,1)]; print('rear original heads pass the base',[round(vol(base,cyl(sx*S,-S,2.02,SEAT,ZT+1)),3) for sx in(-1,1)])
  d=lambda a,b:round(a.val().distance(b.val()),3)
  print('gaps: feet/motor sides',[round(min(f.distance(mot4.val()) for f in base.intersect(bx(*((8,15) if sx>0 else (-15,-8)),*((8,15) if sy>0 else (-15,-8)),-2.4,-.3)).vals()),3) for sx in(-1,1) for sy in(-1,1)],'sleeve/base',d(sleeve[0],base),'front head/base wall',d(front[0].intersect(bx(-15,15,0,15,-.5,2)),base),'usb/lid opening sides ~0.2')
  import numpy as np, trimesh
  for n,e in(('base',base),('lid',lid)):
    v,t=e.val().tessellate(.03,.2); m=trimesh.Trimesh([[p.x,p.y,p.z] for p in v],t)
    p,f=trimesh.sample.sample_surface(m,6000,seed=1); N=m.face_normals[f]; h,ri,_=m.ray.intersects_location(p-N*1e-3,-N,multiple_hits=False); w=np.linalg.norm(h-p[ri],axis=1)
    print(n,'wall thickness: thinnest 1% of surface',round(float(np.percentile(w,1)),2),'area under 0.5 mm',f'{(w<.5).mean():.1%}',np.round(p[ri][np.argsort(w)[:4]],1).tolist())
  print('encoder/base overlap',round(vol(encoder,base),3),'magnet/base',round(vol(magnet(4),base),3),'magnet/motor',round(vol(magnet(4),mot4),3),'magnet/encoder',round(vol(magnet(4),encoder),3))
  for t in(2.5,3,4): print('  magnet',t,'mm thick: gap to chip',round(ZB-1.7-(-2.9+t),2))
  q=base.intersect(bx(-15,15,-15,15,.6,.7)); a=vol(q,q)/.1; print('open area inside the outline',round(28.2**2-a),'mm2 =',f'{1-a/28.2**2:.0%}','encoder edge to nearest base plastic',d(encoder,base))
  print('middle 16 x 16 mm, motor to board: plastic',round(vol(base,bx(-8,8,-8,8,-3,ZB)),4),'mm3')
  low=min((p[0].val().BoundingBox().zmin,k) for k,p in parts.items() if p[1]!='top'); print('lowest part under the board',low,'clear of motor by',round(low[0],2))
