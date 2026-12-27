#!/usr/bin/env python3
"""cost.py: disc 1, one Arcade race driven to its end by pilot.py: how much time of the processor the whole program takes for each picture of the game, to compare two builds.
Counts only when nothing else runs, and only between builds measured the same day, one after the other, each twice. The driver is a script: two races are close, never equal."""
import ctypes, subprocess
from steps import *
from scene import scene
import pilot
PID = int(subprocess.check_output(['lsof', '-t', f'-iTCP:{PORT}', '-sTCP:LISTEN'], text=True).split()[0]); LIB = ctypes.CDLL(None)
class Base(ctypes.Structure): _fields_ = [('n', ctypes.c_uint32), ('d', ctypes.c_uint32)]
B = Base(); LIB.mach_timebase_info(ctypes.byref(B))
def cpu():
    b = (ctypes.c_uint64 * 64)(); LIB.proc_pid_rusage(PID, 0, b); return (b[2] + b[3]) * B.n / B.d / 1e9        # seconds, user and system
reach('title', lambda: scene() == 'title', keys='START CROSS'); reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS')
reach('race', lambda: scene() == 'race' and pilot.placed(), keys='CROSS', limit=300); first = pilot.cars()[0]; k = 0
while max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pilot.cars()[0][1:], first[1:])) < 3:
    put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
    if k > 400: fail('the cars never started')
KEYS = 'draw_queries', 'matched_draws', 'applied_draws'; h0 = call('hd_textures'); rows = []; c0 = last = cpu(); f0 = at = frame(); t0 = time.time()
def see(t, d):
    global last, at
    c, f = cpu(), frame(); rows.append((c - last) / (f - at) * 1000); last, at = c, f
SEC = float(sys.argv[1]) if len(sys.argv) > 1 else 0      # cost.py <seconds>: only the first seconds of the race
t = pilot.drive(lambda: pilot.laps()[0] >= 3 or SEC and time.time() - t0 > SEC, limit=480, see=see, every=5); c, f, w = cpu() - c0, frame() - f0, time.time() - t0; rows.sort()
print(f'COST {c / f * 1000:.2f} ms of processor for a picture (middle {rows[len(rows) // 2]:.2f}, worst 5 seconds {rows[-1]:.2f}); {f} pictures, {f / w:.2f} a second; driven for {t} s', flush=True); b = (ctypes.c_uint64 * 64)(); LIB.proc_pid_rusage(PID, 0, b); print(f'memory {b[9] / 1e6:.0f} MB, sound gaps since the start {call("audio_stats")["underruns"]}', flush=True)
h = call('hd_textures'); print('HD shapes looked up, with a picture, drawn in HD:', *(h.get(k, 0) - h0.get(k, 0) for k in KEYS), flush=True); report()
if os.environ.get('GAME_HD') and h.get('applied_draws', 0) <= h0.get('applied_draws', 0): fail('a pack was asked for and nothing was drawn in HD')
