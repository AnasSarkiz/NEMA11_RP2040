# Schematic clean-up applied to the built circuit JSON (same idea as the NEMA14 JST sheets):
#  * every A4 sheet frames the 32 x 22 drawing area (centre 16, 11)
#  * a schematic wire longer than MAXLEN that runs across a sheet is replaced by net labels at both pins
import math
MAXLEN = 6.0
POWER = {'V3V3', 'VSYS', 'DATA_VBUS', 'PD_VBUS', 'VFUSED', 'VMOTOR'}
SIDE = {'left': (-1, 0), 'right': (1, 0), 'up': (0, 1), 'down': (0, -1)}
OPP = {'left': 'right', 'right': 'left', 'up': 'bottom', 'down': 'top'}

def fix(d):
    for e in d:
        if e['type'] == 'schematic_sheet': e['center'] = dict(x=16, y=11)
    nets = {e['subcircuit_connectivity_map_key']: e for e in d if e['type'] == 'source_net' and e.get('subcircuit_connectivity_map_key')}
    ports = [e for e in d if e['type'] == 'schematic_port']
    n_label = sum(e['type'] == 'schematic_net_label' for e in d)
    out, removed, gone = [], 0, []
    for t in d:
        if t['type'] != 'schematic_trace' or t.get('subcircuit_connectivity_map_key') not in nets:
            out.append(t); continue
        length = sum(math.hypot(g['to']['x'] - g['from']['x'], g['to']['y'] - g['from']['y']) for g in t['edges'])
        if length <= MAXLEN:
            out.append(t); continue
        net = nets[t['subcircuit_connectivity_map_key']]
        deg = {}
        for g in t['edges']:
            for k in ('from', 'to'):
                p = (round(g[k]['x'], 4), round(g[k]['y'], 4)); deg[p] = deg.get(p, 0) + 1
        ends = [p for p, v in deg.items() if v == 1]
        hits = []
        for x, y in ends:
            q = min(ports, key=lambda q: math.hypot(q['center']['x'] - x, q['center']['y'] - y))
            if math.hypot(q['center']['x'] - x, q['center']['y'] - y) < 0.02 and q.get('schematic_sheet_id') == t.get('schematic_sheet_id'): hits.append(q)
        if len(hits) != len(ends) or len(hits) < 2:
            out.append(t); continue   # not a plain pin-to-pin wire: keep it
        removed += 1; gone += [(t.get('schematic_sheet_id'), g) for g in t['edges']]
        for q in hits:
            x, y, f = q['center']['x'], q['center']['y'], q.get('facing_direction', 'right')
            lab = dict(type='schematic_net_label', schematic_net_label_id=f'schematic_net_label_fix_{n_label}', text=net['name'],
                       source_net_id=net['source_net_id'], anchor_position=dict(x=x, y=y), schematic_sheet_id=q.get('schematic_sheet_id'))
            n_label += 1
            if net['name'] == 'GND':
                lab.update(center=dict(x=x, y=y - .09), anchor_side='top', symbol_name='rail_down')
            elif net['name'] in POWER:
                lab.update(center=dict(x=x, y=y + .09), anchor_side='bottom', symbol_name='rail_up')
            else:
                dx, dy = SIDE.get(f, (1, 0)); w = .07 * len(net['name']) + .1
                lab.update(center=dict(x=x + dx * w, y=y + dy * w), anchor_side=OPP.get(f, 'left'))
            out.append(lab)
    def on(l):   # a label tscircuit put on a wire that is now gone
        x, y = l['anchor_position']['x'], l['anchor_position']['y']
        for sh, g in gone:
            if sh != l.get('schematic_sheet_id'): continue
            ax, ay, bx, by = g['from']['x'], g['from']['y'], g['to']['x'], g['to']['y']
            L = (bx - ax) ** 2 + (by - ay) ** 2; u = 0 if L == 0 else max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L))
            if math.hypot(ax + u * (bx - ax) - x, ay + u * (by - ay) - y) < .01: return True
        return False
    out = [e for e in out if not (e['type'] == 'schematic_net_label' and '_fix_' not in e['schematic_net_label_id'] and on(e))]
    # a power or ground wire with no label anywhere on it (two pins of one chip tied together) gets its rail symbol
    labs = [e for e in out if e['type'] == 'schematic_net_label']
    for t in [e for e in out if e['type'] == 'schematic_trace']:
        net = nets.get(t.get('subcircuit_connectivity_map_key'))
        if not net or (net['name'] not in POWER and net['name'] != 'GND'): continue
        pts = {(round(g[k]['x'], 3), round(g[k]['y'], 3)) for g in t['edges'] for k in ('from', 'to')}
        comps = {q['schematic_component_id'] for q in ports for x, y in pts if abs(q['center']['x'] - x) < .02 and abs(q['center']['y'] - y) < .02}
        if len(comps) != 1: continue   # only a wire between pins of one chip, which has no label of its own
        if any(l['text'] == net['name'] and l.get('schematic_sheet_id') == t.get('schematic_sheet_id') and
               any(math.hypot(l['anchor_position']['x'] - x, l['anchor_position']['y'] - y) < 1.0 for x, y in pts) for l in labs): continue
        x, y = (max if net['name'] != 'GND' else min)(pts, key=lambda p: p[1])
        up = net['name'] != 'GND'
        lab = dict(type='schematic_net_label', schematic_net_label_id=f'schematic_net_label_fix_{n_label}', text=net['name'], source_net_id=net['source_net_id'],
                   anchor_position=dict(x=x, y=y), center=dict(x=x, y=y + (.09 if up else -.09)), anchor_side='bottom' if up else 'top',
                   symbol_name='rail_up' if up else 'rail_down', schematic_sheet_id=t.get('schematic_sheet_id'))
        n_label += 1; out.append(lab); labs.append(lab)
    return out, removed

if __name__ == '__main__':
    import json, sys
    d = json.load(open(sys.argv[1])); d, n = fix(d); json.dump(d, open(sys.argv[2], 'w')); print('long schematic wires replaced by labels', n)
