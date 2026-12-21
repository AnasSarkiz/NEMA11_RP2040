# resistance of the power paths (mOhm): 1 oz outer, 0.5 oz inner copper, 0.3 mm plated vias. usage: power.py placement routes
import sys,math,json
import numpy as np
from collections import defaultdict
exec(open('scripts/mkroute.py').read().split("L=[str(len(nets))]")[0])
S=defaultdict(list);V=defaultdict(list)
for l in open(sys.argv[2]):
  q=l.split()
  if q[0]=='S': S[q[1]].append((int(q[2]),float(q[3]) if len(q[3])>1 else (.15,.3)[int(q[3])],*map(float,q[4:8])))
  else: V[q[1]].append((float(q[2]),float(q[3])))
def solve(net,pairs):
  ix={};E=[]; R4=lambda v:round(v/.05)
  def nd(k): return ix.setdefault(k,len(ix))
  pts=defaultdict(set)
  for l,w,*z in S[net]: pts[l]|={(R4(z[0]),R4(z[1])),(R4(z[2]),R4(z[3]))}
  for x,y in V[net]:
    for l in range(4): pts[l].add((R4(x),R4(y)))
    for l in range(3): E.append((nd((l,R4(x),R4(y))),nd((l+1,R4(x),R4(y))),.5))
  for l,w,x1,y1,x2,y2 in S[net]:
    a,b=(R4(x1),R4(y1)),(R4(x2),R4(y2)); m=max(abs(b[0]-a[0]),abs(b[1]-a[1]))
    if not m: continue
    on=[a]+[p for p in pts[l] if p not in(a,b) and (p[0]-a[0])*(b[1]-a[1])==(p[1]-a[1])*(b[0]-a[0]) and min(a[0],b[0])<=p[0]<=max(a[0],b[0]) and min(a[1],b[1])<=p[1]<=max(a[1],b[1])]+[b]
    on.sort(key=lambda p:abs(p[0]-a[0])+abs(p[1]-a[1])); r=.5 if l in(0,3) else 1.
    for p,q in zip(on,on[1:]): E.append((nd((l,*p)),nd((l,*q)),max(1e-3,math.hypot(p[0]-q[0],p[1]-q[1])*.05/w*r)))
  T={}
  for c in C:
    for k in c['pads']:
      if k['net']!=net: continue
      X,Y,r_,b=pl[c['name']]; x,y=tf(k['x'],k['y'],c['name']); w,h=(k['w'],k['h']) if r_%180==0 else (k['h'],k['w']); t=nd(('P',c['name'],k['pin'])); T[c['name']+'.'+k['pin']]=t
      for l in ((0,1,2,3) if k['tht'] else (3,) if b else (0,)):
        for p in pts[l]:
          if abs(p[0]*.05-x)<=w/2+1e-6 and abs(p[1]*.05-y)<=h/2+1e-6: E.append((nd((l,*p)),t,.05))
  n=len(ix); G=np.zeros((n,n))
  for a,b,r in E: g=1/r; G[a,a]+=g;G[b,b]+=g;G[a,b]-=g;G[b,a]-=g
  G+=np.eye(n)*1e-9; Z=np.linalg.inv(G); return {f'{a} > {b}':round(Z[T[a],T[a]]+Z[T[b],T[b]]-2*Z[T[a],T[b]],1) for a,b in pairs}
out={}
for net,P in (('PD_VBUS',[('J_PD.VBUS1','F_PWR.pin1')]),('VFUSED',[('F_PWR.pin2','D_BLOCK.anode')]),('VMOTOR',[('D_BLOCK.cathode','C_BULK.pin1'),('C_BULK.pin1','U_DRV.VMA'),('C_BULK.pin1','U_DRV.VMB'),('C_VMA.pin1','U_DRV.VMA'),('C_VMB.pin1','U_DRV.VMB'),('C_VM1.pin1','U_DRV.VMA'),('C_VM2.pin1','U_DRV.VMB')]),('ISEN_A',[('U_DRV.ISENA','R_ISEN_A.pin1')]),('ISEN_B',[('U_DRV.ISENB','R_ISEN_B.pin1')]),('A_PLUS',[('U_DRV.AOUT1','J_MOTOR.A_PLUS')]),('A_MINUS',[('U_DRV.AOUT2','J_MOTOR.A_MINUS')]),('B_PLUS',[('U_DRV.BOUT1','J_MOTOR.B_PLUS')]),('B_MINUS',[('U_DRV.BOUT2','J_MOTOR.B_MINUS')])): out.update(solve(net,P))
if len(sys.argv)>3: print('score %.1f'%(sum(out.values())+2*out['C_BULK.pin1 > U_DRV.VMA']+2*out['C_BULK.pin1 > U_DRV.VMB']),sys.argv[2],{k.split(' > ')[0].split('.')[0]+'>'+k.split('.')[-1]:v for k,v in out.items()})
else:
  for k,v in out.items(): print(f'{v:6.1f} mOhm  {k}')
