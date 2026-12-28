#!/usr/bin/env python3
"""compare.py: the same menus photographed at 4x, to put the pictures of the disc beside HD: run it once with GAME_HD=<pack> and once without, IR=4x both times.
DISC=1: the Arcade menu and the choice of the car. DISC=2: the menus of Gran Turismo Mode. English. Pictures: logs/shots/4x.
FILTERS=0,3: see photo()."""
from steps import *
from scene import scene
DISC = int(os.environ.get('DISC', 1))
def go(way):
    for k in way.split(): press(k, after=300 if k in ('CROSS', 'TRIANGLE') else 45)
FILTERS = os.environ.get('FILTERS')                      # as 0,3: the same screen once with each texture filter of the engine (0 nearest, 1 bilinear, 3 xBR)
def photo(name):
    frames(200)
    if not FILTERS: big(name)
    for f in (FILTERS or '').split(',') if FILTERS else []:
        call('texture_filter', mode=int(f)); frames(3); big(f'{name}-filter{f}')
    say('photo', name)
def brown():
    d = pixels(shot('look')); n = len(d) // 3
    return sum(abs(d[i] - 0x98) < 20 and abs(d[i + 1] - 0x68) < 20 and abs(d[i + 2] - 0x28) < 20 for i in range(0, 3 * n, 3)) > 0.12 * n
put(1); reach('title', lambda: scene() == 'title', keys='START CROSS')
if DISC == 1:
    end = time.time() + 120
    while not brown():
        if time.time() > end: fail('the language was never asked')
        frames(50)
    go('CROSS'); frames(150)
    reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS'); photo('arcade-menu')
    go('CROSS CROSS CROSS CROSS'); photo('choice-of-the-car')
else:
    go('CROSS'); frames(150); reach('gtmenu', lambda: scene() == 'gtmenu', keys='CROSS', limit=200); photo('home-map')
    for i, k in enumerate(('RIGHT CROSS', 'CROSS', 'TRIANGLE'), 1): go(k); photo(f'gt-menu-{i}')
report()
