# finish.py place in.out out.out : widen power copper, add GND stitching vias (exact geometry)
import sys,json,math
from collections import defaultdict
from shapely.geometry import Point,LineString,box
from shapely import STRtree
exec(open('scripts/mkroute.py').read().split("L=[str(len(nets))]")[0].replace('sys.argv[1]','sys.argv[1]'))
MAXW={'PD_VBUS':.8,'VFUSED':.8,'VMOTOR':.8,'VSYS':.5,'DATA_VBUS':.5,'A_PLUS':.6,'A_MINUS':.6,'B_PLUS':.6,'B_MINUS':.6,'ISEN_A':.6,'ISEN_B':.6,'V3V3':.4,'GND':.5,'VCP':.25,'CP1':.25,'CP2':.25,'DRV_3V3':.25,'BUZZER_P':.3,'BUZZER_SINK':.3}
S=[];V=[]
for l in open(sys.argv[2]):
  q=l.split()
  if q[0]=='S': S.append([q[1],int(q[2]),(.15,.3)[int(q[3])],*map(float,q[4:])])
  else: V.append((q[1],float(q[2]),float(q[3])))
pads=[];np=[]
for c in C:
  n=c['name'];X,Y,r,b=pl[n]
  for p in c['pads']:
    x,y=tf(p['x'],p['y'],n);w,h=(p['w'],p['h']) if r%180==0 else (p['h'],p['w'])
    pads.append((box(x-w/2,y-h/2,x+w/2,y+h/2),(0,1,2,3) if p['tht'] else ((3,) if b else (0,)),p['net'] or 'NC',p['tht'],min(w,h),n))
  for x,y,dd in c['npth']: x,y=tf(x,y,n); np.append(Point(x,y).buffer(dd/2))
# merge collinear unit segments, then split to <=.4 mm for power nets
def merge(S):
  g=defaultdict(list)
  for n,l,w,x1,y1,x2,y2 in S:
    a,b=sorted(((round(x1*20),round(y1*20)),(round(x2*20),round(y2*20)))); g[(n,l,w)].append((a,b))
  out=[]
  for (n,l,w),E in g.items():
    E=set(E); 
    while E:
      a,b=E.pop(); m=max(abs(b[0]-a[0]),abs(b[1]-a[1])); s=((b[0]-a[0])//m,(b[1]-a[1])//m)
      go=1
      while go:
        go=0
        for e in((b,(b[0]+s[0],b[1]+s[1])),):
          if e in E: E.remove(e);b=e[1];go=1
        e=((a[0]-s[0],a[1]-s[1]),a)
        if e in E: E.remove(e);a=e[0];go=1
      L=m if 0 else max(abs(b[0]-a[0]),abs(b[1]-a[1])); k=1 if n not in MAXW else max(1,math.ceil(L/8))
      for i in range(k):
        u,v=L*i//k,L*(i+1)//k
        if u!=v: out.append([n,l,w,(a[0]+s[0]*u)/20,(a[1]+s[1]*u)/20,(a[0]+s[0]*v)/20,(a[1]+s[1]*v)/20])
  return out
S=merge(S)
line=lambda s:LineString([(s[3],s[4]),(s[5],s[6])])
heads=[Point(x,-11.5).buffer(2.8,64) for x in(-11.5,11.5)]+[Point(0,11.65).buffer(1.5,64).union(box(-1.5,11.65,1.5,13))]   # motor screws, and the lid-screw notch + 0.3 mm
G=[[(g,n) for g,ls,n,*_ in pads if l in ls]+[(Point(x,y).buffer(.225),n) for n,x,y in V] for l in range(4)]
prio=['VMOTOR','PD_VBUS','VFUSED','ISEN_A','ISEN_B','A_PLUS','A_MINUS','B_PLUS','B_MINUS','VSYS','DATA_VBUS','GND','V3V3','VCP','CP1','CP2','DRV_3V3','BUZZER_P','BUZZER_SINK']
for n in prio:
  for l in range(4):
    mine=[s for s in S if s[0]==n and s[1]==l]
    if not mine: continue
    O=[g for g,m in G[l] if m!=n]+[line(s).buffer(s[2]/2) for s in S if s[1]==l and s[0]!=n]; t=STRtree(O)
    for s in mine:
      L=line(s); d=min([L.distance(O[k]) for k in t.query(L.buffer(.6))]+[.6]); m=min([L.distance(h) for h in np])
      e=12.3-max(abs(v) for v in L.bounds); h=min([L.distance(k) for k in heads])
      w=min(2*(d-.155),2*(m-.205),2*(e-.3),2*h,MAXW[n]); w=math.floor(w*20+1e-6)/20
      if w>s[2]: s[2]=round(w,2)
# stitching
allo=[]
for g,ls,n,*_ in pads: allo.append((g,n))
for s in S: allo.append((line(s).buffer(s[2]/2),s[0]))
for n,x,y in V: allo.append((Point(x,y).buffer(.225),n))
oth=[g for g,n in allo if n!='GND']; t=STRtree(oth); pg=STRtree([p[0] for p in pads]); hol=[(x,y) for _,x,y in V]; add=0
tht=[p[0] for p in pads if p[3]]
gv=[(x,y) for n,x,y in V if n=='GND']
cand=[(i*.1,j*.1) for i in range(-118,119) for j in range(-118,119)]
import random; random.Random(3).shuffle(cand)
for sep in(2.2,1.5):
  for x,y in cand:
    p=Point(x,y)
    if max(abs(x),abs(y))>11.7 or any(p.distance(h)<.25 for h in heads): continue
    if any(math.hypot(x-a,y-b)<sep for a,b in gv) or any(math.hypot(x-a,y-b)<.6 for a,b in hol): continue
    if any(oth[k].distance(p)<.225+.21 for k in t.query(p.buffer(.5))) or any(pads[k][0].distance(p)<.3 for k in pg.query(p.buffer(.35))) or any(h.distance(p)<.5 for h in np): continue
    V.append(('GND',x,y));gv.append((x,y));hol.append((x,y));add+=1
with open(sys.argv[3],'w') as f:
  for s in S: f.write('S %s %d %.3f %.4f %.4f %.4f %.4f\n'%tuple(s))
  for v in V: f.write('V %s %.4f %.4f\n'%v)
print('stitching vias',add)
W=defaultdict(lambda:defaultdict(float))
for s in S: W[s[0]][s[2]]+=line(s).length
for n in prio: print(n,{k:round(v,1) for k,v in sorted(W[n].items())},'vias',sum(v[0]==n for v in V))
for n in('USB_DP','USB_DM','PD_CC1','PD_CC2','VREF_A','VREF_B','ISEN_A_ADC','ISEN_B_ADC'): print(n,round(sum(W[n].values()),1),'vias',sum(v[0]==n for v in V),end='; ')
