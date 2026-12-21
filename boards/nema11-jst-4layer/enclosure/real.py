"""Real supplier part models of a board, placed with their circuit-JSON transform. Returns {name:(verts,faces,face_rgb)} in enclosure coordinates."""
import json,re,math,numpy as np
from enclosure import ZB,ZT
import os; MD=os.environ['PART_MODELS']+'/'   # folder with the supplier OBJ files, named by JLCPCB number (model_obj_url in the circuit JSON)
def obj(p):
  V=[];F=[];K=[];M={};cur=None;mt=None
  for l in open(p):
    q=l.split()
    if not q: continue
    if q[0]=='v': V.append([float(v) for v in q[1:4]])
    elif q[0]=='newmtl': mt=q[1]
    elif q[0]=='Kd': M[mt]=[float(v) for v in q[1:4]]
    elif q[0]=='usemtl': cur=q[1]
    elif q[0]=='f':
      i=[int(t.split('/')[0]) for t in q[1:]]; i=[k-1 if k>0 else len(V)+k for k in i]
      for a in range(1,len(i)-1): F.append([i[0],i[a],i[a+1]]); K.append(cur)
  return np.array(V),np.array(F),np.array([M.get(k,(.6,.6,.6)) for k in K])
def rot(a,ax):
  c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def load(board,skip=()):
  d=json.load(open(f'../../{board}/index.circuit.json')); nm={e['source_component_id']:e for e in d if e['type']=='source_component'}; pc={e['pcb_component_id']:e for e in d if e['type']=='pcb_component'}; out={}; miss=[]
  for e in d:
    if e['type']!='cad_component': continue
    n=nm[e['source_component_id']]['name']
    if pc[e['pcb_component_id']].get('do_not_place') or n in skip: continue
    c=e['model_obj_url'].split('assets/')[1].split('.')[0]
    try: V,F,K=obj(MD+c+'.obj')
    except FileNotFoundError: miss.append(n); continue
    o=e['model_origin_position']; V=V-np.array([o['x'],o['y'],o['z']]); r=e['rotation']
    V=V@rot(r['x'],'x').T@rot(r['y'],'y').T@rot(r['z'],'z').T; p=e['position']; V=V+np.array([p['x'],p['y'],p['z']+ZB+.8]); 
    if n[:2]!='J_' : V[:,2]+=(ZB-V[:,2].max()) if pc[e['pcb_component_id']]['layer']=='bottom' else (ZT-V[:,2].min())   # sit on the board
    out[n]=(V,F,K)
  return out,miss
if __name__=='__main__':
  P,m=load('nema11-jst-4layer'); print(len(P),m)
  for n in('J_PD','J_MOTOR','C_BULK','U_MCU','U_DRV','L_BUCK','BZ1','D_STATUS','D_PWR','R_SA','C_IO1','U_PD'):
    if n in P: V=P[n][0]; print(n,np.round(V.min(0),2),np.round(V.max(0),2))
