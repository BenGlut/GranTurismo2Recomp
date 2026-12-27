#!/usr/bin/env python3
"""hdab.py <take of film.py>: with GAME_HD=<pack> IR=4x: the buttons of that take played again from its save state, without pictures: how many shapes were looked up, how many had a picture
of the pack, and the time of the processor for each picture of the game. Two runs of it see the same shapes, so two settings can be compared."""
import json, sys
TAKE = sys.argv[1]; sys.argv = sys.argv[:1]
from steps import *
from scene import scene
import pilot, ctypes, subprocess
PID = int(subprocess.check_output(['lsof', '-t', f'-iTCP:{PORT}', '-sTCP:LISTEN'], text=True).split()[0]); LIB = ctypes.CDLL(None)
class Base(ctypes.Structure): _fields_ = [('n', ctypes.c_uint32), ('d', ctypes.c_uint32)]
B = Base(); LIB.mach_timebase_info(ctypes.byref(B))
def cpu():
    b = (ctypes.c_uint64 * 64)(); LIB.proc_pid_rusage(PID, 0, b); return (b[2] + b[3]) * B.n / B.d / 1e9
def step(n, keys):
    b = NONE
    for k in filter(None, keys.split('+')): b &= ~(1 << BIT[k])
    while n > 0:
        k = min(n, 250); n -= k
        if not call('step', frames=k, buttons=hex(b), wait=True).get('ok'): fail('no step')
def load():
    if not call('savestate', op='load', slot=1).get('ok'): fail('no load')
    step(2, '')
t = json.load(open(f'{TAKE}/inputs.json')); keys, before = t['keys'], t['before']
reach('title', lambda: scene() == 'title', keys='START CROSS'); frames(200); reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS'); frames(150)
reach('race', lambda: scene() == 'race', keys='CROSS', limit=200)
while not pilot.placed(): frames(5)
call('pause'); step(50, ''); load(); step(100, ''); load()                                # as film.py does
def play(i, end):
    while i < end:
        j = i
        while j < end and keys[j] == keys[i]: j += 1
        step(j - i, keys[i]); i = j
log = f'{W}/logs/game.log'; play(0, before); z = os.path.getsize(log); a = call('hd_textures'); c = cpu(); play(before, len(keys)); d = cpu() - c; b = call('hd_textures'); z2 = os.path.getsize(log); n = len(keys) - before
q, m, h = (b[k] - a[k] for k in ('draw_queries', 'matched_draws', 'applied_draws')); end = [[round(v, 3) for v in x] for x in pilot.cars()[0]]
print(f'HDAB {n} pictures, looked up {q}, in the pack {m}, {100 * m / max(q, 1):.2f} %, drawn in HD {h}, {100 * h / max(q, 1):.2f} %, {d / n * 1000:.2f} ms of processor for a picture; diagnostic {b.get("diagnostic")!r}; same end: {end == [[round(v, 3) for v in x] for x in t["end"]]}'); report()
open(f'{W}/logs/hdab.log', 'w').write(open(log, errors='replace').read()[z:z2])                # what the engine wrote during the race (the study build says why a shape found nothing)
print('config:', [l for l in open(log, errors='replace') if 'config.yaml' in l][:3])
