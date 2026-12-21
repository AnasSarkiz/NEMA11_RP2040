#!/bin/sh
# Render each A4 schematic sheet of index.circuit.json to artifacts/schematic-sheet-N.png and a 2 x 4 overview (needs circuit-to-svg, cairosvg)
set -e; T=$(mktemp -d); TSC=${TSC:-/home/claude/tsclatest}
node $TSC/shts.mjs index.circuit.json $T
for f in $T/sheet-*.svg; do sed -i 's/stroke="rgb(245, 241, 237)" stroke-width="[^"]*" paint-order="stroke"//g' $f; done
python3 - "$T" <<'P'
import cairosvg,sys,glob
from PIL import Image
T=sys.argv[1]; ims=[]
for i in range(1,len(glob.glob(T+'/sheet-*.svg'))+1):
  cairosvg.svg2png(url=f'{T}/sheet-{i}.svg',write_to=f'{T}/s{i}.png',output_width=3000)
  im=Image.open(f'{T}/s{i}.png').convert('RGB').crop((480,0,2520,1500)); im.save(f'artifacts/schematic-sheet-{i}.png'); ims.append(im)
W,H=ims[0].size; w,h=W//2,H//2; m=Image.new('RGB',(w*2,h*((len(ims)+1)//2)),'white')
for k,im in enumerate(ims): m.paste(im.resize((w,h)),((k%2)*w,(k//2)*h))
m.save('artifacts/schematic.png')
P
