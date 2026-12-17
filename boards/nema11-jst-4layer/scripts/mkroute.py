import json,sys,math
C=json.load(open('layout/comps.json')); pl={}
for l in open(sys.argv[1]):
  n,x,y,r,b=l.split(); pl[n]=(float(x),float(y),int(r),int(b))
def tf(x,y,n):
  X,Y,r,b=pl[n]
  if b:x=-x
  for _ in range(r//90): x,y=-y,x
  return X+x,Y+y
WIDE={'PD_VBUS':2,'VBULK':2,'LOGIC_IN':2,'BUCK_SW':2,'DATA_VBUS':2,'A_PLUS':2,'A_MINUS':2,'B_PLUS':2,'B_MINUS':2,'SENSE1':2,'SENSE2':2,'V3V3':1,'PD_VHV':2,'GND':1,'V1V1':1,'VCP':1,'CP1':1,'CP2':1,'BUCK_BST':1}
nets=sorted({p['net'] for c in C for p in c['pads'] if p['net']}); NI={n:i for i,n in enumerate(nets)}
L=[str(len(nets))]+[f"{n} {WIDE.get(n,0)}" for n in nets]
pads=[];holes=[]
for c in C:
  n=c['name'];X,Y,r,b=pl[n]
  for p in c['pads']:
    x,y=tf(p['x'],p['y'],n); w,h=(p['w'],p['h']) if r%180==0 else (p['h'],p['w'])
    q=1 if p['shape']=='rect' else .85 if p['shape']=='polygon' else .6
    ep=1 if p['net']=='GND' and not p['tht'] and min(w,h)>1.3 and n.startswith('U_') else 0
    pads.append(f"{NI[p['net']] if p['net'] else -1} {2 if p['tht'] else b} {x:.4f} {y:.4f} {w:.4f} {h:.4f} {w*q:.4f} {h*q:.4f} {ep} {n}.{p['pin']}")
  for x,y,dd in c['npth']:
    x,y=tf(x,y,n); holes.append(f"{x:.4f} {y:.4f} {dd:.4f}")
L.append(str(len(pads)));L+=pads;L.append(str(len(holes)));L+=holes
ev=[]
for n,o in(('U_DRV',(-.95,0,.95)),('U_MCU',(-.75,0,.75))):
  for i in o:
    for j in o: ev.append((pl[n][0]+i,pl[n][1]+j))
L.append(str(len(ev)));L+=[f"{x:.3f} {y:.3f}" for x,y in ev]
open(sys.argv[2],'w').write('\n'.join(L)+'\n')
