#!/usr/bin/env python3
"""memory_tour.py <races> <minutes>: disc 1, Arcade races on several courses in ONE session, memory after each one and the highest value macOS saw at any moment."""
import ctypes, re, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
from scene import scene
import pilot
RACES, MIN = int(sys.argv[1]), float(sys.argv[2]); PID = int(subprocess.check_output(['lsof', '-t', f'-iTCP:{PORT}', '-sTCP:LISTEN'], text=True).split()[0]); rows = []; seen = []
def footprint(): b = (ctypes.c_uint64 * 64)(); ctypes.CDLL(None).proc_pid_rusage(PID, 0, b); return b[9] / 1048576
def memory(name):
    v = subprocess.run(['vmmap', '-summary', str(PID)], capture_output=True, text=True).stdout; open(f'{W}/logs/memory-{name}.txt', 'w').write(v)
    peak = re.search(r'Physical footprint \(peak\): +(\S+)', v); rows.append(footprint()); print(f'{name:8} footprint {rows[-1]:6.1f} MB, highest so far {peak[1] if peak else "?"}', flush=True)
def go(way):
    for k in way: press(k, 1, after=300 if k == 'CROSS' else 45)
reach('title', lambda: scene() == 'title', keys='START CROSS'); reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS'); frames(200); memory('menu'); T1 = time.time(); right = 0; n = 0
while n < RACES and time.time() - T1 < MIN * 60:
    go(['CROSS'] * 7 + ['RIGHT'] * right); frames(150); shot(f'course-{n + 1}'); reach('race', lambda: scene() == 'race' and pilot.placed(), keys='CROSS', limit=300)
    length = len(pilot.outline()); again = length in seen; seen.append(length); say('course of', length, 'metres,', 'seen before' if again else 'new'); right = 2 if again and n < 3 else 1
    first = pilot.cars()[0]; k = 0
    while max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pilot.cars()[0][1:], first[1:])) < 3:
        put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
        if k > 400: fail('the cars never started')
    shot(f'race-{n + 1}'); t = pilot.drive(lambda: pilot.laps()[0] >= 3, limit=540); n += 1; say('race', n, 'laps', pilot.laps(), 'after', t); frames(700); memory(f'race{n}')
    if n < RACES: pilot.pages(3); frames(500); say('back in', scene()); reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS'); frames(200)
print(len(set(seen)), 'different courses in', n, 'races; added by each race, MB:', *[f'{b - a:+.1f}' for a, b in zip(rows[1:], rows[2:])]); report()
