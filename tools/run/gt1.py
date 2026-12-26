#!/usr/bin/env python3
"""gt1.py [steps]: disc 2, from an empty memory card: a used car is bought, licence test B-1, one race of the Sunday Cup, the game is saved.
steps = letters of BLRS (buy, licence, race, save), all by default. The pointer of the menus jumps from button to button, and is back on Home each time the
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

def licence(tries=3):
    """B-1: 1,000 m from a standing start, then stop just after the line. x falls from about 600 to the line at about -395."""
    go('right cross cross cross'); wait('B-1 menu', lambda: scene() == 'carprep'); frames(200); brake = -334.0; keep('licence-before')
    for n in range(tries):
        go('cross'); press('CROSS', after=10); wait('licence test', lambda: scene() == 'race'); put(1, 'CROSS'); f = frame()
        while abs(place()[0]) < 1: frames(2)
        x0 = place()[0]
        while abs(place()[0] - x0) < 0.5:
            frames(1)
            if frame() - f > 3000: fail('the test never started')
        f1 = frame()
        while place()[0] > brake:
            if frame() - f1 > 3500: fail('the line never came')
            time.sleep(0.002)
        f2 = frame(); put(1, 'SQUARE'); old = 1e9
        while abs(place()[0] - old) > 0.02: old = place()[0]; frames(10)
        put(1); say(f'try {n + 1}: from {x0:.1f}, braked at {brake} after {(f2 - f1) / 50:.2f} s, stopped at {old:.1f} after {(frame() - f1) / 50:.2f} s')
        for _ in range(5): frames(60); shot(f'licence-{n + 1}')
        keep(f'licence-{n + 1}'); reach('after the test', lambda: scene() != 'race', keys='START DOWN CROSS', limit=120); frames(250); shot('record')
        go('up right cross'); shot('licence-menu'); keep(f'licence-{n + 1}-menu'); brake += 0 if -418 < old < -398 else (-408 - old)
        if -418 < old < -398 and n: break
    go('down down down down cross'); shot('licence-list'); go('triangle triangle'); shot('map')

def race():
    go('left cross right cross up left left cross up right right right right right'); shot('sunday-cup'); press('CROSS', after=10)
    wait('race menu', lambda: scene() == 'carprep'); frames(300); go('down down down down'); shot('race-menu'); go('cross'); press('CROSS', after=10)
    wait('race', lambda: scene() == 'race'); wait('cars', lambda: abs(place()[0]) > 1); first = pilot.cars()[0]; k = 0
    while max(math.dist(a[:2], b[:2]) for a, b in zip(pilot.cars()[0][1:], first[1:])) < 3:
        put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
        if k > 400: fail('the cars never started')
    t = pilot.drive(lambda: pilot.laps()[0] >= 3, limit=420, see=lambda t, d: picture(f'{OUT}/race-{int(t):04d}.png')); say('laps', pilot.laps(), 'after', t)
    if t is None: fail('the race did not end')
    for _ in range(5): frames(100); shot('end')
    before = u32(MONEY); reach('after the race', lambda: scene() != 'race', keys='START DOWN CROSS', limit=120); frames(300); shot('after')
    if scene() != 'gtmenu': reach('gtmenu', lambda: scene() == 'gtmenu', keys='UP CROSS', limit=120)
    frames(300); say('credits', before, '->', u32(MONEY)); shot('cup-page'); go('triangle triangle triangle'); shot('map')

def save():
    go('right down down right cross'); wait('title', lambda: scene() == 'title'); frames(200); go('down down down'); shot('save-entry')
    go('cross cross left'); shot('save'); press('CROSS', after=1500); shot('saved'); go('cross'); shot('title'); say('saved with', u32(MONEY), 'credits')

if __name__ == '__main__':
    try:
        reach('title', lambda: scene() == 'title', keys='START CROSS'); reach('gtmenu', lambda: scene() == 'gtmenu', keys='CROSS'); frames(400); shot('map')
        for k in (sys.argv[1] if len(sys.argv) > 1 else 'BLRS'): say('step', k); dict(B=buy, L=licence, R=race, S=save)[k]()
        report()
    except SystemExit as e:
        print(e, flush=True)
        if not os.environ.get('PAD'): raise
        sys.argv = ['pad.py', os.environ['PAD']]; runpy.run_path(f'{W}/tools/run/pad.py', run_name='__main__'); sys.exit(1)
