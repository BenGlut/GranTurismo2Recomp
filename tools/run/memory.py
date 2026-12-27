#!/usr/bin/env python3
"""memory.py [races] [minutes]: disc 1, one Arcade race after the other (10), as fast as the computer goes, and the memory at the end of each one.
Footprint = what macOS counts for the game. Written = what the game has written in its own fixed tables (__DATA) and in the memory it asked for (MALLOC);
asked for = the sum of what it holds from malloc: when only this one stays level, the game fills tables it already had, and it stops when they are full.
vmmap stops the game for a moment: no sound or speed measured here counts."""
import ctypes, re, subprocess
from steps import *
from scene import scene
import pilot
RACES = int(sys.argv[1]) if len(sys.argv) > 1 else 10; MIN = float(sys.argv[2]) if len(sys.argv) > 2 else 20
PID = int(subprocess.check_output(['lsof', '-t', f'-iTCP:{PORT}', '-sTCP:LISTEN'], text=True).split()[0]); rows = []
UNIT = dict(K=1 / 1024, M=1, G=1024)
def mb(s): return float(s[:-1]) * UNIT[s[-1]] if s[-1] in UNIT else float(s) / 1048576
def footprint():
    b = (ctypes.c_uint64 * 64)(); ctypes.CDLL(None).proc_pid_rusage(PID, 0, b); return b[9] / 1048576                 # rusage_info_v0: a uuid (two words), then ri_phys_footprint is the eighth
def memory(name):
    v = subprocess.run(['vmmap', '-summary', str(PID)], capture_output=True, text=True).stdout; open(f'{W}/logs/memory-{name}.txt', 'w').write(v); d = {}
    for l in v.splitlines():
        m = re.match(r'(__DATA|MALLOC_LARGE|MALLOC_SMALL|IOAccelerator \(graphics\)|owned unmapped \(graphics\)|shared memory|TOTAL) +([\d.]+[KMG]) +([\d.]+[KMG]) +([\d.]+[KMG]) +([\d.]+[KMG])', l)
        if m and m[1] not in d: d[m[1]] = mb(m[4]) + mb(m[5])                                                     # written, and pushed out to the disk or squeezed
        m = re.match(r'DefaultMallocZone\S* +\S+ +\S+ +\S+ +\S+ +(\d+) +([\d.]+[KMG])', l)
        if m: d['blocks'], d['asked for'] = int(m[1]), mb(m[2])
    rows.append((footprint(), d)); print(f'{name:8} footprint {rows[-1][0]:6.1f} MB ', *[f'{k} {x:.1f}' if k != 'blocks' else f'{k} {x}' for k, x in d.items()], sep='  ', flush=True)
reach('title', lambda: scene() == 'title', keys='START CROSS'); reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS'); memory('menu'); T0 = time.time(); f0 = frame(); n = 0
call('turbo', enabled=1)
while n < RACES and time.time() - T0 < MIN * 60:
    reach('race', lambda: scene() == 'race' and pilot.placed(), keys='CROSS', limit=300); first = pilot.cars()[0]; k = 0
    while max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pilot.cars()[0][1:], first[1:])) < 3:
        put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
        if k > 400: fail('the cars never started')
    t = pilot.drive(lambda: pilot.laps()[0] >= 3, limit=480); n += 1; say('race', n, 'laps', pilot.laps(), 'after', t, f'{(frame() - f0) / 50 / (time.time() - T0):.1f} times the normal speed')
    frames(700); memory(f'race{n}'); pilot.pages(1); frames(300)
steps = [b[0] - a[0] for a, b in zip(rows[1:], rows[2:])]; print('added by each race, MB:', *[f'{s:+.1f}' for s in steps]); report()
