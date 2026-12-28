#!/usr/bin/env python3
"""gt1.py [steps]: disc 2, from an empty memory card: a used car is bought, licence test B-1, one race of the Sunday Cup, the game is saved.
steps = letters of BLRCS (buy, licence, first race of the Sunday Cup, the whole cup = its three races, save), BLRS by default; load = a second start, with the card that S wrote: the progress is compared
with the one that was saved, then the licence list and the cup page are photographed. The pointer of the menus jumps from button to button, and is back on Home each time the
map opens: every way starts there. PAD=<minutes>: when a step fails, the game stays on and obeys pad.py."""
import math, runpy, struct, sys
from steps import *
from scene import scene
import pilot
MONEY = 0x801D1598                                                                      # credits, one word; found with a car of 6,523 bought from 10,000
STATE = 0x801D0000, 0x8000                                                              # around it: the player's progress
def go(way):
    """'right down cross': one press after the other; a button that opens a page gets the time of a page."""
    for k in way.upper().split(): press(k, after=360 if k in ('CROSS', 'TRIANGLE') else 36)
def wait(name, there, limit=60):
    end = time.time() + limit
    while not there():
        if time.time() > end: fail(f'{name} never came')
        frames(5)
    say(name)
def keep(tag): open(f'{OUT}/state-{tag}.bin', 'wb').write(ram(*STATE))
def place(): c = pilot.cars()[0][0]; return c[0], c[1]

def buy():
    before = u32(MONEY); go('up up right right cross cross'); shot('dealer'); go('right cross cross'); go('down down down down down'); shot('used-cars')
    go('cross'); shot('car'); go('right cross'); shot('buy'); go('cross'); shot('bought'); go('cross'); say('credits', before, '->', u32(MONEY))
    if u32(MONEY) != before - 6523: fail('the car was not bought')
    go('triangle triangle triangle triangle triangle'); shot('map')

def licence():
    go('right cross cross cross'); wait('B-1 menu', lambda: scene() == 'race'); frames(200); test_b1(); leave()
def leave():
    go('down down down down cross'); shot('licence-list'); go('triangle triangle'); shot('map')
def test_b1(tries=3):
    """B-1: 1,000 m from a standing start, then stop on the painted area after the line. x falls from about 595; stopped at -406.8 was too short, -417.3 was on it.
    Its menu is in the same code part as the race: the places of the cars say when the test runs."""
    brake = -339.0; keep('licence-before')
    for n in range(tries):
        go('cross'); press('CROSS', after=10); wait('licence test', lambda: 550 < place()[0] < 650); put(1, 'CROSS'); x0 = place()[0]; f = frame()
        while abs(place()[0] - x0) < 0.3:
            time.sleep(0.005)
            if frame() - f > 3000: fail('the test never started')
        f1 = frame()
        while place()[0] > brake:
            if frame() - f1 > 3500: fail('the line never came')
            time.sleep(0.002)
        f2 = frame(); put(1, 'SQUARE'); old = 1e9
        while abs(place()[0] - old) > 0.02: old = place()[0]; frames(10)
        if old > -409.5:                                                                # short of the painted area: a little further
            put(1, 'CROSS')
            while place()[0] > -409.5: time.sleep(0.002)
            put(1, 'SQUARE'); frames(60); old = place()[0]
        put(1); say(f'try {n + 1}: from {x0:.1f}, braked at {brake:.1f} after {(f2 - f1) / 50:.2f} s, stopped at {old:.1f} after {(frame() - f1) / 50:.2f} s')
        for _ in range(8): frames(60); shot(f'licence-{n + 1}')
        keep(f'licence-{n + 1}'); go('cross'); press('START', after=60); go('down cross'); shot('record'); go('up right cross'); shot('licence-menu')
        if -420 < old < -409: break
        brake += -411 - old

SUNDAY = 'left cross right cross up left left cross up right right right right right'      # from the map to the Sunday Cup, on the first of its three races
def cup():
    for k in range(3): race(k)
def race(k=0):
    """The k-th race of the Sunday Cup: Tahiti Road, High-speed Link, Red Rock Valley. The car follows the middle of the road; on Red Rock Valley, where it stays stuck before the line
    that way, it follows an opponent."""
    tag = f'{k + 1}-'; go(SUNDAY + ' down' * k); shot(tag + 'sunday-cup'); press('CROSS', after=10)
    wait('race menu', lambda: scene() != 'gtmenu'); say('its code part:', scene()); frames(400); go('down down down down'); shot('race-menu'); go('cross'); press('CROSS', after=10)
    wait('race', lambda: scene() == 'race' and pilot.placed()); frames(50); first = pilot.cars()[0]; k = 0
    while max(math.dist(a[:2], b[:2]) for a, b in zip(pilot.cars()[0][1:], first[1:])) < 3:
        put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
        if k > 400: fail('the cars never started')
    a = call('hd_textures'), frame(), time.time()
    t = pilot.drive(lambda: pilot.laps()[0] >= 3, limit=540, ways=[pilot.outline(11.0)] if k < 2 else None, every=30, see=lambda t, d: picture(f'{OUT}/{tag}race-{int(t):04d}.png')); say('laps', pilot.laps(), 'after', t)
    b = call('hd_textures'); q = b.get('draw_queries', 0) - a[0].get('draw_queries', 0); m = b.get('applied_draws', 0) - a[0].get('applied_draws', 0); say(f'HD: {m} of {q} shapes, {100 * m / max(q, 1):.1f} %; {(frame() - a[1]) / (time.time() - a[2]):.2f} pictures a second')
    if t is None: fail('the race did not end')
    for _ in range(5): frames(100); shot(tag + 'end')
    before = u32(MONEY)
    for key, rest, name in (('CROSS', 700, 'replay'), ('START', 100, 'pause'), ('DOWN', 40, 'exit'), ('CROSS', 700, 'results'), ('CROSS', 900, 'bonus'), ('CROSS', 400, 'championship'),
                            ('DOWN', 40, 'down'), ('DOWN', 40, 'continue'), ('CROSS', 400, 'after')): press(key, after=rest); shot(tag + name)
    wait('after the race', lambda: scene() != 'race')
    if scene() != 'gtmenu': reach('gtmenu', lambda: scene() == 'gtmenu', keys='UP CROSS', limit=120)
    frames(300); say('credits', before, '->', u32(MONEY)); shot(tag + 'cup-page'); go('triangle triangle triangle'); shot(tag + 'map')

def save():
    open(f'{W}/logs/progress.bin', 'wb').write(ram(*STATE))
    go('right down down right cross'); wait('title', lambda: scene() == 'title'); frames(200); go('down down down'); shot('save-entry')
    go('cross cross left'); shot('save'); press('CROSS', after=1500); shot('saved'); go('cross'); shot('title'); say('saved with', u32(MONEY), 'credits'); open(f'{W}/logs/credits.txt', 'w').write(str(u32(MONEY)))
def load():
    """After a new start of the program: the saved credits must come back, then the car is looked at in the garage."""
    want = int(open(f'{W}/logs/credits.txt').read()); say('credits before', u32(MONEY), 'wanted', want)
    if u32(MONEY) != want: go('down down down down'); shot('load-entry'); go('cross'); shot('load'); reach('loaded', lambda: u32(MONEY) == want, keys='CROSS LEFT CROSS', limit=90); frames(300); shot('loaded'); go('cross'); shot('title')
def compare():
    """The progress in memory against the one that was saved."""
    was, now = open(f'{W}/logs/progress.bin', 'rb').read(), ram(*STATE); d = [STATE[0] + i for i in range(len(was)) if was[i] != now[i]]
    say('progress block:', len(d), 'bytes of', len(was), 'differ from the saved one', [hex(a) for a in d[:40]])

if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'BLRS'
    try:
        reach('title', lambda: scene() == 'title', keys='START CROSS')
        if what == 'load': frames(300); load()
        reach('gtmenu', lambda: scene() == 'gtmenu', keys='UP UP UP UP CROSS' if what == 'load' else 'CROSS'); frames(400); shot('map')
        if what == 'load':
            compare(); go('cross'); shot('home'); go('cross'); shot('garage'); go('triangle triangle'); shot('map-again')
            go('right cross cross'); shot('licences'); go('triangle triangle'); shot('map-licences'); go(SUNDAY); shot('cup-after-load')
        else:
            for k in what: say('step', k); {'B': buy, 'L': licence, 'R': race, '3': lambda: race(2), 'C': cup, 'S': save}[k]()
        report()
    except SystemExit as e:
        print(e, flush=True)
        if not os.environ.get('PAD'): raise
        sys.argv = ['pad.py', os.environ['PAD']]; runpy.run_path(f'{W}/tools/run/pad.py', run_name='__main__'); sys.exit(1)
