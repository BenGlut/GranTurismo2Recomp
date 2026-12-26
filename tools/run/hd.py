#!/usr/bin/env python3
"""hd.py [metres...]: disc 1 with GAME_HD=<pack> IR=4x: an Arcade race on Tahiti Road, the same place with the pack and without it (logs/shots/4x), and the engine's own count of
the shapes drawn with a picture of the pack."""
import json
from steps import *
from scene import scene
import pilot
def hd(**k): return {a: b for a, b in call('hd_textures', **k).items() if a in ('active', 'replacements', 'replacement_count', 'draw_queries', 'matched_draws', 'applied_draws', 'diagnostic', 'error')}
reach('title', lambda: scene() == 'title', keys='START CROSS'); reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS')
reach('race', lambda: scene() == 'race' and pilot.placed(), keys='CROSS', limit=300); print('at the start of the race', hd())
PLACES = [int(v) for v in sys.argv[1:]] or [420]; first = pilot.cars()[0]; k = 0          # metres after the line; the car stops at each, and the last one is also taken without the pack
def metres(): d = pilot.cars()[1]; return d[0x7BB] * 256 + d[0x7BA]                       # about 3300 on the grid
seen = {}
for x in range(640, 708, 16):
    for y in range(0, 256, 16):
        for u in call('hd_uploads', x=x, y=y).get('uploads', []): seen[json.dumps(u, sort_keys=True)] = 1
print('uploads in the zone x 640-706, y 0-256:', len(seen)); print('\n'.join(sorted(seen)[:60]))
while max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pilot.cars()[0][1:], first[1:])) < 3: put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
for m in PLACES:
    pilot.drive(lambda: m < metres() < m + 1000, limit=90); put(1, 'SQUARE'); frames(250); put(1); frames(20); say('stopped at', metres())
    a = hd(); frames(50); b = hd(); print(m, 'in a second:', {k: b[k] - a[k] for k in ('draw_queries', 'matched_draws', 'applied_draws')}, flush=True); shot(f'{m}-hd')
hd(replacements=0); frames(3); shot(f'{m}-disc')                                            # off once only: the engine then forgets which pictures the game sent
report()
