import json,sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.path import Path; from matplotlib.patches import PathPatch,Rectangle,Circle
from matplotlib.collections import PatchCollection
from shapely.geometry import Point,LineString,Polygon,box
from shapely import affinity
def shp(e):
  if 'points' in e: return Polygon([(p['x'],p['y']) for p in e['points']])
  w=e.get('width') or e.get('outer_width') or 2*e['radius'];h=e.get('height') or e.get('outer_height') or 2*e['radius']
  if e['shape']=='rect': return box(e['x']-w/2,e['y']-h/2,e['x']+w/2,e['y']+h/2)
  r=min(w,h)/2; g=LineString([(-(w/2-r),-(h/2-r)),(w/2-r,h/2-r)]); g=(g if g.length else Point(0,0)).buffer(r)
  return affinity.translate(affinity.rotate(g,e.get('ccw_rotation') or 0,origin=(0,0)),e['x'],e['y'])
def pp(a,rings,**k):
  v=[];c=[]
  for r in rings:
    r=list(r); v+=r+[r[0]]; c+=[Path.MOVETO]+[Path.LINETO]*(len(r)-1)+[Path.CLOSEPOLY]
  a.add_patch(PathPatch(Path(v,c),**k))
COL={'top':'#c83232','inner1':'#b8860b','inner2':'#2e8b57','bottom':'#3264c8'}
def layer(a,d,L,title,H,lim,names=True,mirror=False):
  a.set_facecolor('white'); pp(a,[[(p['x'],p['y']) for p in next(e for e in d if e['type']=='pcb_board')['outline']]],fc='#0d2b1a',ec='k')
  sc={e['source_component_id']:e['name'] for e in d if e['type']=='source_component'}
  for e in d:
    if e['type']=='pcb_copper_pour' and e['layer']==L: b=e['brep_shape'];pp(a,[[(v['x'],v['y']) for v in r['vertices']] for r in [b['outer_ring']]+b['inner_rings']],fc=COL[L],alpha=.35,lw=0)
  for e in d:
    if e['type']=='pcb_trace':
      for p,q in zip(e['route'],e['route'][1:]):
        if p['layer']==L and q['layer']==L: pp(a,[LineString([(p['x'],p['y']),(q['x'],q['y'])]).buffer(p['width']/2,4).exterior.coords],fc=COL[L],lw=0)
  for e in d:
    if e['type']=='pcb_smtpad' and e['layer']==L or e['type']=='pcb_plated_hole': pp(a,[shp(e).exterior.coords],fc='#d8b04a',lw=0)
    if e['type']=='pcb_via': a.add_patch(Circle((e['x'],e['y']),e['outer_diameter']/2,fc='#bbb',lw=0));a.add_patch(Circle((e['x'],e['y']),e['hole_diameter']/2,fc='#222',lw=0))
    if e['type']=='pcb_hole': a.add_patch(Circle((e['x'],e['y']),e['hole_diameter']/2,fc='white',ec='k',lw=.5))
    if e['type']=='pcb_keepout' and L in e['layers']: a.add_patch(Circle((e['center']['x'],e['center']['y']),e['radius'],fc='none',ec='#ff5',ls='--',lw=1))
    if e['type']=='pcb_silkscreen_path' and e['layer']==L: a.plot([p['x'] for p in e['route']],[p['y'] for p in e['route']],c='white',lw=.5)
    if e['type']=='pcb_silkscreen_circle' and e['layer']==L: a.add_patch(Circle((e['center']['x'],e['center']['y']),e['radius'],fc='white',lw=0))
    if e['type']=='pcb_silkscreen_text' and e['layer']==L: a.text(e['anchor_position']['x'],e['anchor_position']['y'],e['text'],color='white',ha='center',va='center',fontsize=7,weight='bold')
    if names and e['type']=='pcb_component' and e['layer']==L:
      big=e['width']*e['height']>8; a.text(e['center']['x'],e['center']['y'],sc[e['source_component_id']],color='white' if not big else 'white',ha='center',va='center',fontsize=7 if big else 3.6,rotation=90 if e['height']>1.3*e['width'] else 0,bbox=dict(fc='k',alpha=.45,lw=0,pad=.4))
  a.set_xlim((lim,-lim) if mirror else (-lim,lim));a.set_ylim(-lim,lim+.6);a.set_aspect('equal');a.axis('off');a.set_title(title,fontsize=13)
if __name__=='__main__':
  d=json.load(open(sys.argv[1]))
  f,a=plt.subplots(2,2,figsize=(18,18.6))
  for x,(L,t) in zip(a.flat,(('top','Top'),('bottom','Bottom (viewed from below)'),('inner1','Inner 1: ground plane'),('inner2','Inner 2: signals + ground fill'))): layer(x,d,L,t,12.3,13.1,names=L in('top','bottom'),mirror=L=='bottom')
  f.tight_layout();f.savefig(sys.argv[2],dpi=100)
  if len(sys.argv)>3:
    b=json.load(open(sys.argv[3])); f,a=plt.subplots(1,3,figsize=(24,9))
    layer(a[0],b,'top','BEFORE: NEMA14 JST v0.1.22, top, 31.4 × 31.4 mm',15.7,16.6); layer(a[1],d,'top','AFTER: NEMA11, top, 24.6 × 24.6 mm (same scale)',12.3,16.6); layer(a[2],d,'bottom','AFTER: NEMA11, bottom, viewed from below',12.3,16.6,mirror=True)
    f.tight_layout();f.savefig(sys.argv[4],dpi=90)
