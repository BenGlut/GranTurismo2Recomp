#!/usr/bin/env python3
"""hdscenes.py <language 1-5> [course]: with GAME_HD=<pack>: for each scene, the shapes the engine looked up, those drawn in HD (applied_draws) and those that only have a picture in the pack (matched_draws), and every picture then in the video memory
that is not in the pack, by its CRC-32: tools/assets/gt2_survey.py says in which file it is. Start, title, options, menus, choice of the car; with a course number, also its race. DISC=2: start, title and
the first menu. Writes logs/hdscenes-<disc>-<language>-<course>.json: counts, sizes and checksums only."""
import json
from steps import *
from scene import scene
LANG = int(sys.argv[1]); COURSE = int(sys.argv[2]) if len(sys.argv) > 2 else 0; DISC = int(os.environ.get('DISC', 1)); rows = {}; KEYS = 'applied_draws', 'draw_queries', 'matched_draws'; old = [0, 0, 0]
def count(name):
    """Closes the scene: counts since the last call. The counters of the engine never go back to zero by themselves; a scene's figure is a difference."""
    global old
    h = call('hd_textures'); now = [h[k] for k in KEYS]; d = [a - b for a, b in zip(now, old)]; old = now; miss = {}; have = 0
    if min(d) < 0: d = now                                                                # the pack was read again
    for x in range(0, 1024, 16):
        for y in range(0, 512, 32):
            for u in call('hd_uploads', x=x, y=y).get('uploads', []):
                if u.get('in_pack'): have += 1
                else: miss[u['hash']] = [*u['rect'][:2], u['w'], u['h']]
    rows[name] = dict(count=d[:2], matched=d[2], not_in_pack=miss); shot('hd-' + name.replace(' ', '-')); say(name, d[:2], f'{100 * d[0] / max(d[1], 1):.1f} % in HD, a picture for {d[2]}, drawn in HD {100 * d[0] / max(d[2], 1):.2f} % of them;', len(miss), 'pictures not in the pack'); h = call('hd_textures'); old = [h[k] for k in KEYS]
def go(way):
    for k in way.split(): press(k, after=300 if k in ('CROSS', 'TRIANGLE') else 45)
def save():
    json.dump(rows, open(f'{W}/logs/hdscenes-{DISC}-{LANG}-{COURSE}.json', 'w'), indent=1); print('written', list(rows))
def brown():
    global_n(); d = pixels(shot('look')); global_n(); n = len(d) // 3
    return sum(abs(d[i] - 0x98) < 20 and abs(d[i + 1] - 0x68) < 20 and abs(d[i + 2] - 0x28) < 20 for i in range(0, 3 * n, 3)) > 0.12 * n
def global_n():
    import steps; steps._n = max(steps._n - 1, 0)
put(1); reach('title', lambda: scene() == 'title', keys='START CROSS'); count('start and intro')
if DISC == 1:
    end = time.time() + 120
    while not brown():
        if time.time() > end: fail('the language was never asked')
        frames(50)
    go(' '.join(['DOWN'] * (LANG - 1) + ['CROSS'])); frames(150); count('title')
    go('DOWN DOWN CROSS'); frames(150); count('options'); go('TRIANGLE UP UP')
    reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS'); frames(200); count('arcade menu')
    go('CROSS CROSS CROSS CROSS'); frames(200); count('choice of the car')
    if COURSE:
        import pilot
        go('CROSS CROSS CROSS'); go(' '.join(['RIGHT'] * (COURSE - 1))) if COURSE > 1 else None; frames(150); count('choice of the course')
        reach('race', lambda: scene() == 'race' and pilot.placed(), keys='CROSS', limit=200); count('loading'); first = pilot.cars()[0]; k = 0
        while max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pilot.cars()[0][1:], first[1:])) < 3:
            put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
            if k > 400: fail('the cars never started')
        count(f'course {COURSE} grid'); t0 = time.time(); pilot.drive(lambda: time.time() - t0 > 40, limit=60); count(f'course {COURSE} race')
else:
    go(' '.join(['DOWN'] * (LANG - 1) + ['CROSS'])); frames(150); count('title')
    reach('gtmenu', lambda: scene() == 'gtmenu', keys='CROSS', limit=200); frames(300); count('home menu')
    for k in ('RIGHT CROSS', 'CROSS', 'TRIANGLE'): go(k); frames(100); count('menu after ' + k)
save(); report()
