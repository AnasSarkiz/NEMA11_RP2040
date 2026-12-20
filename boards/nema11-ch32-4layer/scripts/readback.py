import warnings; warnings.simplefilter('ignore')  # LR180 is valid; the reader skips it
import sys,json,re,io
import numpy as np,cv2,cairosvg
from PIL import Image
from collections import defaultdict
from gerbonara import GerberFile
G,J=sys.argv[1:3]; PX=100; H=12.8; n=int(2*H*PX)
def rast(f):
  g=GerberFile.open(f'{G}/{f}'); s=str(g.to_svg(force_bounds=((-H,-H),(H,H)),fg='black',bg='white'))
  im=np.array(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode(),output_width=n,output_height=n,background_color='white'))).convert('L')); return (im<128).astype(np.uint8)
L=['F_Cu','In1_Cu','In2_Cu','B_Cu']; R={k:rast(k+'.gbr') for k in L}
for k in R: print(k,'copper mm2',round(R[k].sum()/PX**2,1),end='; ')
d=json.load(open(J)); P=lambda x,y:(int(round((H-y)*PX)),int(round((x+H)*PX)))
hits=[];slots=[];T=None;last=None
for l in open(f'{G}/drill-L1-L4.drl'):
  m=re.match(r'^(G85)?X([-\d.]+)Y([-\d.]+)',l)
  if m:
    p=(float(m[2]),float(m[3]))
    if m[1]: hits[-1]=((hits[-1][0]+p[0])/2,(hits[-1][1]+p[1])/2)
    else: hits.append(p)
print('\nplated hits',len(hits))
lab={};off=0;tot=0
for k in L: c,m=cv2.connectedComponents(R[k],connectivity=4); m=m.astype(np.int64); m[m>0]+=tot; lab[k]=m; tot+=c
par=list(range(tot+1))
def f(a):
  while par[a]!=a: par[a]=par[par[a]];a=par[a]
  return a
for x,y in hits:
  q=[lab[k][P(x,y)] for k in L]; q=[a for a in q if a]
  if len(q)<1: print('via without copper',x,y)
  for a in q[1:]: par[f(a)]=f(q[0])
kn={e['subcircuit_connectivity_map_key']:e['name'] for e in d if e['type']=='source_net'};sp={e['source_port_id']:e for e in d if e['type']=='source_port'}
pp={e['pcb_port_id']:e for e in d if e['type']=='pcb_port'}
net=defaultdict(set);own=defaultdict(set);miss=0
for e in d:
  if e['type'] in('pcb_smtpad','pcb_plated_hole'):
    s=sp[pp[e['pcb_port_id']]['source_port_id']] if e.get('pcb_port_id') else {}; nn=kn.get(s.get('subcircuit_connectivity_map_key')) or 'NC:'+(e.get('pcb_smtpad_id') or e.get('pcb_plated_hole_id'))
    x=e['x'] if 'x' in e else np.mean([p['x'] for p in e['points']]);y=e['y'] if 'y' in e else np.mean([p['y'] for p in e['points']])
    a=lab['B_Cu' if e.get('layer')=='bottom' else 'F_Cu'][P(x,y)]
    if not a: miss+=1;continue
    net[nn].add(f(a));own[f(a)].add(nn)
print('pads missing copper',miss,'| nets open:',{k for k,v in net.items() if len(v)>1 and not k.startswith('NC')},'| shorts:',[v for v in own.values() if len(v)>1],'| nets',sum(not k.startswith('NC') for k in net))
for s,m in(('F_SilkScreen','F_Mask'),('B_SilkScreen','B_Mask')):
  a,b=rast(s+'.gbr'),rast(m+'.gbr'); print(s,'over mask openings mm2',round((a&b).sum()/PX**2,4),'off board',int(a[:,:int(.5*PX)-2].sum()+a[:,-int(.5*PX)+2:].sum()+a[:int(.5*PX)-2].sum()+a[-int(.5*PX)+2:].sum()))
for s,m in(('F_Paste','F_Mask'),('B_Paste','B_Mask')):
  a,b=rast(s+'.gbr'),cv2.dilate(rast(m+'.gbr'),np.ones((5,5),np.uint8)); print(s,'outside mask openings mm2',round((a&(1-b)).sum()/PX**2,4),'of',round(a.sum()/PX**2,1))
def view(cu,mask,silk,flip):
  im=np.zeros((n,n,3),np.uint8)+255; b=slice(50,n-50); im[b,b]=(45,95,30); c=R[cu]>0; im[c]=(60,125,45); im[rast(mask+'.gbr')>0]=(90,200,235); im[rast(silk+'.gbr')>0]=(255,255,255); e=int(.5*PX)
  for x,y in hits: pass
  ed=rast('Edge_Cuts.gbr'); o=cv2.floodFill((1-ed).copy(),None,(0,0),2)[1]; im[o==2]=255
  return im[:,::-1] if flip else im
cv2.imwrite('artifacts/gerber-readback.png',cv2.resize(np.hstack([view('F_Cu','F_Mask','F_SilkScreen',False),view('B_Cu','B_Mask','B_SilkScreen',True)]),None,fx=.36,fy=.36,interpolation=cv2.INTER_AREA))
