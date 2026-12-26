#!/usr/bin/env python3
"""race1.py [seconds]: disc 1, from the start to the end of one Arcade race (Single Player, Road Race, Easy, first car, first course)."""
import sys
from steps import *
from scene import scene
import pilot
os.makedirs(f'{W}/logs/race', exist_ok=True)
reach('title', lambda: scene() == 'title', keys='START CROSS')
reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS')
reach('race', lambda: scene() == 'race', keys='CROSS', limit=200)
first = pilot.cars()[0]
def moving(): return math_dist(pilot.cars()[0])
def math_dist(c): return max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(c[1:], first[1:])) > 3
k = 0
while not moving():
    put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
    if k > 400: fail('the cars never started')
say('the cars run')
def see(t, d):
    open(f'{W}/logs/race/snap-{int(t):04d}.bin', 'wb').write(ram(0x800A8000, 0x10000) + ram(0x801C8000, 0x10000)); picture(f'{OUT}/race-{int(t):04d}.png'); big(f'race-{int(t):04d}')
t = pilot.drive(lambda: pilot.laps()[0] >= 3, limit=float(sys.argv[1] if len(sys.argv) > 1 else 420), see=see)
say('laps', pilot.laps(), 'after', t)
if t is None: fail('the race did not end')
for k in range(7): frames(100); shot('end')
pilot.pages(3); reach('menu again', lambda: scene() != 'race', keys='CROSS', limit=30)
shot('after'); report()
