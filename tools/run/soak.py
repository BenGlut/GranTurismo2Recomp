#!/usr/bin/env python3
"""soak.py <minutes>: disc 1 at normal speed for <minutes>: one Arcade race after the other, the first car on the first course, driven by pilot.py.
Every 30 seconds: pictures a second, sound gaps, code run by the interpreter, unknown code, memory. Fails on a stop, a slow half minute, a gap or unknown code.
Speed counts only when nothing else runs, with a window (run.sh or player.sh open a hidden one).
QUIET=1: the volume is 0 in settings.toml (sound_job.sh): stops at the first sample that is not silent, and fails when the sound device drops any.
It then leaves memory() out: vmmap stops the game for a moment, and a real device runs dry meanwhile."""
import subprocess, threading
from steps import *
from scene import scene
import pilot
MIN = float(sys.argv[1]); bad = []; rows = []; stop = threading.Event()
pid = subprocess.check_output(['lsof', '-t', f'-iTCP:{PORT}', '-sTCP:LISTEN'], text=True).split()[0]
def sound(): a = call('audio_stats'); return a['underruns'] + a['out']['underruns'], a['out']['overflow_drops'], a['taps'][0]['audible']
def memory(name):
    """What macOS counts, by kind; it stops the game for a moment, so never inside the measure."""
    v = subprocess.run(['vmmap', '-summary', pid], capture_output=True, text=True).stdout; open(f'{W}/logs/memory-{name}.txt', 'w').write(v)
    print(f'memory, {name}:', *[' '.join(l.split()) for l in v.splitlines() if l.startswith(('Physical footprint', 'MALLOC_', 'IOKit', 'IOAccelerator', '__DATA ', 'TOTAL '))], sep='\n   ', flush=True)
def settle():
    """the memory at the start, with the sound gaps before it, during it and in the 10 seconds after it: reading it stops the game, so these are said and not counted"""
    a = sound()[0]; memory('start'); b = sound()[0]; time.sleep(10); print(f'sound gaps: {a} up to the title, {b - a} while the memory was read, {sound()[0] - b} in the 10 seconds after', flush=True)
QUIET = os.environ.get('QUIET') == '1'
def silent():
    if QUIET and call('audio_stats')['taps'][2]['nonzero']: print('FAILED: the sound is not silent', flush=True); os._exit(1)
def watch():
    t0 = last = time.time(); f0 = f1 = frame(); s1 = sound(); i1 = call('dirty_ram_stats').get('insns_run', 0)
    while not stop.wait(max(0.1, last + 30 - time.time())):
        now = time.time(); f, s, d, i = frame(), sound(), call('dispatch_stats'), call('dirty_ram_stats').get('insns_run', 0); v = (f - f1) / (now - last)
        rss = int(subprocess.check_output(['ps', '-o', 'rss=', '-p', pid], text=True)) // 1024; rows.append(v)
        print(f'{now - t0:6.0f} s  {v:5.2f} a second  gaps {s[0] - s1[0]}  dropped {s[1] - s1[1]}  heard {(s[2] - s1[2]) / 44100:4.1f} s  interpreter {i - i1}  unknown {d["miss_total"]}  {rss} MB  {scene()}', flush=True)
        if v < 49: bad.append(f'{v:.1f} pictures a second at {now - t0:.0f} s')
        if s[0] != s1[0]: bad.append(f'{s[0] - s1[0]} sound gaps before {now - t0:.0f} s')
        if s[2] == s1[2]: bad.append(f'silence before {now - t0:.0f} s')
        silent()
        if QUIET and s[1] != s1[1]: bad.append(f'{s[1] - s1[1]} samples dropped before {now - t0:.0f} s')
        if d['miss_total']: bad.append('unknown code')
        last, f1, s1, i1 = now, f, s, i
    print(f'{(time.time() - t0) / 60:.1f} minutes, {(frame() - f0) / (time.time() - t0):.2f} pictures a second, slowest half minute {min(rows):.2f}', flush=True)
print('video:', call('vblank_rate')); reach('title', lambda: scene() == 'title', keys='START CROSS'); silent(); th = threading.Thread(target=watch); QUIET or settle(); T0 = time.time(); th.start(); races = 0
try:
    reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS')
    while time.time() - T0 < MIN * 60:
        reach('race', lambda: scene() == 'race' and pilot.placed(), keys='CROSS', limit=300); first = pilot.cars()[0]; k = 0
        while max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pilot.cars()[0][1:], first[1:])) < 3:
            put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
            if k > 400: fail('the cars never started')
        left = MIN * 60 - (time.time() - T0)
        t = pilot.drive(lambda: pilot.laps()[0] >= 3 or time.time() - T0 > MIN * 60, limit=480); say('race', races + 1, 'laps', pilot.laps(), 'after', t); shot(f'race-{races + 1}'); races += t is not None and pilot.laps()[0] >= 3
        if time.time() - T0 < MIN * 60: frames(700); pilot.pages(1); frames(300)
finally: stop.set(); th.join(); QUIET or memory('end')
h = call('hd_textures'); print(races, 'races driven to their end; drawn in HD', h.get('applied_draws', 0), 'of', h.get('draw_queries', 0), 'shapes'); report()
sys.exit('FAILED: ' + '; '.join(bad[:10]) if bad else 0)
