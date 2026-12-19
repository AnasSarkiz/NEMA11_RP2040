# BOM, CPL and Gerber zip. CPL bottom rotation = angle seen from below (JLCPCB convention).
import json,csv,zipfile,glob,os
d=json.load(open('index.circuit.json')); S={e['source_component_id']:e for e in d if e['type']=='source_component'}
C=[e for e in d if e['type']=='pcb_component' and not e.get('do_not_place')]
N='fab/NEMA11-CH32-4Layer'
with open(N+'-BOM.csv','w',newline='') as f:
  w=csv.writer(f,quoting=csv.QUOTE_ALL); w.writerow(['Designator','Comment','Value','Footprint','JLCPCB Part #'])
  for c in C:
    s=S[c['source_component_id']]; j=s['supplier_part_numbers']['jlcpcb'][0]; w.writerow([s['name'],s['manufacturer_part_number'],s.get('display_resistance') or s.get('display_capacitance') or j,j,j])
with open(N+'-CPL.csv','w',newline='') as f:
  w=csv.writer(f); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
  for c in C:
    b=c['layer']=='bottom'; r=(360-c['rotation'])%360 if b else c['rotation']
    w.writerow([S[c['source_component_id']]['name'],'%.3f'%c['center']['x'],'%.3f'%c['center']['y'],c['layer'],r])
z=zipfile.ZipFile(N+'-Gerbers.zip','w',zipfile.ZIP_DEFLATED)
for g in sorted(glob.glob('/tmp/gbr/*')): z.write(g,os.path.basename(g))
z.close(); print(len(C),'placed, top',sum(c['layer']=='top' for c in C),'bottom',sum(c['layer']=='bottom' for c in C))
