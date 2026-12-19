"""Re-route LED_G around the M2 lid-screw notch between the USB ports. usage: notch.py (in the board folder); edits layout/routes-raw.txt, all other nets stay as they are."""
import sys,math,heapq
from shapely.geometry import Point,LineString,box
from shapely.ops import unary_union
from shapely import STRtree,prepare,contains_xy
import numpy as np
sys.argv=['x','layout/placement.txt']
exec(open('scripts/mkroute.py').read().split("L=[str(len(nets))]")[0])
NET='LED_G'; NOTCH=Point(0,11.65).buffer(1.2,64).union(box(-1.2,11.65,1.2,13))
rows=[l.split() for l in open('layout/routes-raw.txt')]; W=(.15,.3)
for q in list(rows): # RP2040 board: two vias 0.05 mm left so the rerouted trace gets past them
  for n,x,y in(('STATUS_G_C',1,8.85),('STATUS_G_K',.85,9.45)):
    z=round(x-.05,2)
    if q[:2]==['V',n] and (float(q[2]),float(q[3]))==(x,y): q[2]=str(z)
    if q[:2]==['S',n] and {(float(q[4]),float(q[5])),(float(q[6]),float(q[7]))}=={(z,y),(x,y)}: rows.remove(q)
ob=[[] for _ in range(4)]; hol=[]; padg=[]; mine=[]; dels=0
for c in C:
  n=c['name'];r,b=pl[n][2:]
  for p in c['pads']:
    x,y=tf(p['x'],p['y'],n); w,h=(p['w'],p['h']) if r%180==0 else (p['h'],p['w']); g=box(x-w/2,y-h/2,x+w/2,y+h/2); padg.append(g); ls=range(4) if p['tht'] else ((3,) if b else (0,))
    if p['net']==NET: mine+= [(g,l) for l in ls]
    else:
      for l in ls: ob[l].append(g)
    if p['tht']: hol.append(g.buffer(-.2))
  for x,y,dd in c['npth']: x,y=tf(x,y,n); [o.append(Point(x,y).buffer(dd/2+.1)) for o in ob]; hol.append(Point(x,y).buffer(dd/2))
keep=[]; ls_=[]
for q in rows:
  if q[0]=='S':
    L=LineString([(float(q[4]),float(q[5])),(float(q[6]),float(q[7]))]); g=L.buffer(W[int(q[3])]/2); l=int(q[2])
    if q[1]==NET:
      if g.distance(NOTCH)<.3: dels+=1; continue
      ls_.append((l,L))
    else: ob[l].append(g)
  else:
    P=Point(float(q[2]),float(q[3]))
    if q[1]==NET:
      for l in range(4): ls_.append((l,LineString([P,(P.x+1e-6,P.y)])))
    else: [o.append(P.buffer(.225)) for o in ob]
    hol.append(P.buffer(.15))
  keep.append(q)
# connected pieces of what is left of the net
items=[(l,L.buffer(.01)) for l,L in ls_]+[(l,g) for g,l in mine]; par=list(range(len(items)))
def fd(a):
  while par[a]!=a: a=par[a]
  return a
for i in range(len(items)):
  for j in range(i):
    if (items[i][0]==items[j][0] and items[i][1].intersects(items[j][1])): par[fd(i)]=fd(j)
vias=[(float(q[2]),float(q[3])) for q in keep if q[0]=='V' and q[1]==NET]
for x,y in vias:
  k=[i for i,(l,g) in enumerate(items) if g.distance(Point(x,y))<.02]
  for i in k: par[fd(i)]=fd(k[0])
G={}
for i,(l,g) in enumerate(items): G.setdefault(fd(i),[]).append((l,g))
print('removed unit segments',dels,'pieces',[(len(v),[round(t,2) for t in unary_union([g for _,g in v]).bounds]) for v in G.values()])
s=.05; N=2*246+1; ax=np.arange(N)*s-12.3; X,Y=np.meshgrid(ax,ax,indexing='ij')
bad=[]; vbad=np.zeros((N,N),bool)
edge=(np.maximum(abs(X),abs(Y))>12.3-.3)|contains_xy(NOTCH.buffer(.3+.075),X,Y)|contains_xy(unary_union([Point(t,-11.5).buffer(2.95) for t in(-11.5,11.5)]),X,Y)
for l in range(4):
  u=unary_union(ob[l]); bad.append(contains_xy(u.buffer(.15+.0749),X,Y)|edge); vbad|=contains_xy(u.buffer(.155+.225),X,Y)
bad[1][:]=True
vbad|=contains_xy(unary_union(padg).buffer(.3),X,Y)|contains_xy(unary_union(hol).buffer(.42),X,Y)|contains_xy(NOTCH.buffer(.55),X,Y)|(np.maximum(abs(X),abs(Y))>11.75)
while len(G)>1:
  ks=list(G); k0=min(ks,key=lambda k:len(G[k])); src=G.pop(k0); rest=[t for v in G.values() for t in v]
  def cells(T): 
    o=set()
    for l,g in T:
      if l==1: continue
      m=contains_xy(g.buffer(.012),X,Y); o|={(l,i,j) for i,j in zip(*np.nonzero(m))}
    return o
  A,B=cells(src),cells(rest); Q=[(0,a,None) for a in A]; heapq.heapify(Q); seen={}; end=None
  while Q:
    d,a,p=heapq.heappop(Q)
    if a in seen: continue
    seen[a]=p
    if a in B: end=a;break
    l,i,j=a
    for di in(-1,0,1):
      for dj in(-1,0,1):
        if not(di or dj): continue
        b=(l,i+di,j+dj)
        if b in seen or not(0<=b[1]<N and 0<=b[2]<N): continue
        if bad[l][b[1],b[2]] and b not in B and b not in A: continue
        heapq.heappush(Q,(d+math.hypot(di,dj)*s,b,a))
    if not vbad[i,j]:
      for m in(0,2,3):
        if m!=l and (m,i,j) not in seen: heapq.heappush(Q,(d+1.2,(m,i,j),a))
  assert end,'no path'
  path=[end]
  while seen[path[-1]] is not None: path.append(seen[path[-1]])
  xy=lambda a:(round(ax[a[1]],4),round(ax[a[2]],4)); nv=0
  for a,b in zip(path,path[1:]):
    if a[0]==b[0]: keep.append(['S',NET,str(a[0]),'0',*('%.4g'%v for v in(*xy(a),*xy(b)))]); src.append((a[0],LineString([xy(a),xy(b)]).buffer(.01)))
    else: keep.append(['V',NET,*('%.4g'%v for v in xy(a))]); nv+=1
  print('new path mm',round(d,2),'vias',nv,'layers',sorted({a[0] for a in path}),xy(path[0]),xy(path[-1]))
  t=next(iter(G)); G[t]+=src
while True: # drop the dead ends left at the notch
  from collections import Counter
  kk=lambda q:((q[2],round(float(q[4])*20),round(float(q[5])*20)),(q[2],round(float(q[6])*20),round(float(q[7])*20)))
  D=Counter(e for q in keep if q[0]=='S' and q[1]==NET for e in kk(q)); vs={(round(float(q[2])*20),round(float(q[3])*20)) for q in keep if q[0]=='V' and q[1]==NET}
  dead=lambda e:D[e]==1 and e[1:] not in vs and not any(l==int(e[0]) and g.buffer(.02).contains(Point(e[1]/20,e[2]/20)) for g,l in mine)
  k2=[q for q in keep if not(q[0]=='S' and q[1]==NET and any(map(dead,kk(q))))]
  if len(k2)==len(keep): break
  keep=k2
open('layout/routes-raw.txt','w').write('\n'.join(' '.join(q) for q in keep)+'\n')
