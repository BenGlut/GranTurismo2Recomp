#!/usr/bin/env python3
"""cover.py <case>: disc 1, one way through the Arcade menus, for what race1.py never sees. One case for each start of the program, so that one failure hides no other.
  road:<n>    a race on the n-th course of the list (1 = Tahiti Road), driven to its end by pilot.py
  rally:<n>   the same under Rally, along the middle of the road: no opponent to follow there
  two:<n>     2 Player Battle to its end: both cars along the middle of the road, each by its own pad
  lang:<n>    the n-th language (1 = English): the menus up to the choice of the car, in pictures only
Ends with the usual three figures (code that nobody translated, interpreter, sound). Whether a picture is right is for the eyes: logs/shots."""
import math
from steps import *
from scene import scene
import pilot
KIND, NUMBER = sys.argv[1].split(':'); NUMBER = int(NUMBER)
def language():
    """The screen that asks for the language: a fifth of it is brown."""
    d = pixels(shot('look')); global_back(); n = len(d) // 3
    return sum(abs(d[i] - 0x98) < 20 and abs(d[i + 1] - 0x68) < 20 and abs(d[i + 2] - 0x28) < 20 for i in range(0, 3 * n, 3)) > 0.12 * n
def global_back():
    import steps; steps._n -= 1                                                         # one file for all the looks
def go(way, port=1):
    """One press after the other. A picture before each CROSS; a button that opens a page gets the time of a page."""
    for k in way.split():
        if k == 'CROSS': shot(f'{sys.argv[1].replace(":", "-")}-page')
        press(k, port, after=300 if k in ('CROSS', 'TRIANGLE') else 45)
def moved(a, b): return max(abs(a[0] - b[0]), abs(a[1] - b[1]))

for p in (1, 2): put(p)
reach('title', lambda: scene() == 'title', keys='START CROSS')
end = time.time() + 120
while not language():
    if time.time() > end: fail('the language was never asked')
    frames(50)
say('language screen'); go(' '.join(['DOWN'] * (NUMBER - 1 if KIND == 'lang' else 0) + ['CROSS'])); shot('title')
if KIND == 'lang':
    go('DOWN DOWN'); shot('title-options'); go('CROSS'); shot('options'); go('TRIANGLE UP UP')
reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS'); frames(200)
if KIND == 'lang':
    go('CROSS CROSS CROSS CROSS'); shot('car'); frames(200); shot('car-later'); report(); sys.exit()
if KIND == 'two': go('DOWN CROSS')
else: go('CROSS ' + ('DOWN ' if KIND == 'rally' else '') + 'CROSS')
RACE = lambda: scene() == 'race' and pilot.placed()
if KIND == 'two':
    for k in range(14):                                                                 # who chooses what is not known: both pads agree to everything
        if RACE(): break
        shot(f'two-page-{k + 1}'); press('CROSS', 1, after=60); shot(f'two-page-{k + 1}b'); press('CROSS', 2, after=300)
    if not RACE(): fail('the race of two never came')
else:
    go('CROSS CROSS CROSS CROSS CROSS')                                                 # level, class, car, transmission, settings
    go(' '.join(['RIGHT'] * (NUMBER - 1))) if NUMBER > 1 else None; frames(150); shot('course'); reach('race', RACE, keys='CROSS', limit=200)
first = pilot.cars()[0]; say('cars at', [tuple(round(v, 1) for v in c[:2]) for c in first]); k = 0
while max(moved(a, b) for a, b in zip(pilot.cars()[0], first)) < 3:
    for p in (1, 2)[:2 if KIND == 'two' else 1]: put(p, 'CROSS' if k % 4 < 2 else '')
    k += 1; frames(10)
    if k > 400: fail('the cars never started')
say('the cars run'); shot('started'); HD0 = call('hd_textures')
CARS = 2 if KIND == 'two' else 1
def see(t, d): shot(f'race-{int(t):03d}'); big(f'race-{int(t):03d}'); say('laps', pilot.laps(), 'at', round(t))
WAYS = None if KIND == 'road' else [pilot.outline(8.0 if KIND == 'two' else 3.5, side) for side in ((-2.5, 2.5) if KIND == 'two' else (0,))]
if WAYS: say('the road:', len(WAYS[0]), 'metres')
t = pilot.drive(lambda: min(pilot.laps()[:CARS]) >= 3, limit=540, see=see, every=20, ways=WAYS); say('laps', pilot.laps(), 'after', t)
HD1 = call('hd_textures'); q, m, a = (HD1.get(k, 0) - HD0.get(k, 0) for k in ('draw_queries', 'matched_draws', 'applied_draws'))
if q: print(f'HD in the race: {100 * a / q:.1f} % of {q} shapes, {100 * a / max(m, 1):.2f} % of those with a picture', flush=True)
for k in range(4): frames(200); shot('end')
if t is None: print('the race did not end in time'); report(); sys.exit(1)
if KIND == 'road': pilot.pages(3); frames(500); shot('after'); say('back in', scene())
else:                                                                                   # the pages after these two are not known yet: pictures of each
    for k in range(6): press('CROSS' if k != 1 else 'START', after=300); shot(f'after-{k + 1}')
    say('now in', scene())
report()
