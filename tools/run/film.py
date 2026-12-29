#!/usr/bin/env python3
"""film.py <folder> [pictures] [view]: disc 1, the start of the Arcade race of race1.py: every guest picture at native size (f0000.png and up), the game's own
sound of the same moment (sound.wav), stills, take.txt. Start it through run.sh with PSX_X_DEBUG_PAUSE=1. The game is held on the grid, then goes on picture
by picture with pilot.py at the wheel; its buttons are noted and played again from the same save state, at a stretch, for the sound.
view = how many times R1 is pressed right after the start (another camera).
The buttons are kept in inputs.json. With IR=4x in front of run.sh, film.py <folder> of=<take>: the same buttons from the save state that take left (same program,
same saves-test folder), the same numbers, at 4x; it fails when the cars do not end at the same places.
NOSOUND=1: no sound.wav, for a player's build, which cannot record it."""
import json, math, struct, wave
from concurrent.futures import ThreadPoolExecutor
from steps import *
from scene import scene
import pilot
OUT = os.path.abspath(sys.argv[1]); OF = next((a[3:] for a in sys.argv[2:] if a.startswith('of=')), ''); COUNT = int(sys.argv[2]) if len(sys.argv) > 2 and not OF else 1500; VIEW = int(sys.argv[3]) if len(sys.argv) > 3 else 0
STILLS = f'{OUT}/stills'; os.makedirs(STILLS, exist_ok=True); held = ''; log = []; film = None
def ok(r):
    if not r.get('ok'): fail(r)
    return r
def bits(keys):
    b = NONE
    for k in filter(None, keys.split('+')): b &= ~(1 << BIT[k])
    return hex(b)
def step(n, keys):
    while n > 0: k = min(n, 250); ok(call('step', frames=k, buttons=bits(keys), wait=True)); n -= k
POOL = ThreadPoolExecutor(3); JOBS = []
def native(path):
    ok(call('screenshot_file' if IR == 'native' else 'screenshot_hires', path=path))
    if IR != 'native':
        JOBS.append(POOL.submit(small, path))
        if len(JOBS) > 12: JOBS.pop(0).result()
def one():
    """One picture of the game with the buttons held now."""
    step(1, held); log.append(held)
    if film is not None: native(f'{OUT}/f{len(film):04d}.png'); film.append(held)
def hold(port, keys=''):
    global held; held = keys
def advance(to):
    while (f := frame()) < to: one()
    return f
def slot(op):
    ok(call('savestate', op=op, slot=1)); step(2, ''); print(op, call('savestate_status'), flush=True)
def tap(): return ok(call('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1))['tap_total']
def places(): return [tuple(round(v, 3) for v in c) for c in pilot.cars()[0]]

reach('title', lambda: scene() == 'title', keys='START CROSS'); frames(200); native(f'{STILLS}/title.png')
reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS'); frames(150); native(f'{STILLS}/menu.png')
for k in range(12):
    if scene() != 'arcademenu': break
    press('CROSS', after=150)
    if scene() == 'arcademenu': native(f'{STILLS}/menu-{k + 1}.png')
reach('race', lambda: scene() == 'race', keys='CROSS', limit=200)
while not pilot.placed(): frames(5)
if OF:
    t = json.load(open(f'{OF}/inputs.json')); keys, before = t['keys'], t['before']; ok(call('pause')); step(50, '')
    slot('load'); step(100, ''); slot('load')                                             # the first load of a run does not always play the same
    def hd():                                              # the engine's own count of textured draws, and of those that took an HD picture
        r = call('hd_textures'); return {k: r.get(k, 0) for k in ('draw_queries', 'matched_draws', 'applied_draws')}
    h0 = hd()
    for i, k in enumerate(keys):
        step(1, k)
        if i == before - 1: native(f'{STILLS}/grid.png')
        if i >= before: native(f'{OUT}/f{i - before:04d}.png')
    [j.result() for j in JOBS]; end = [list(c) for c in places()]; say(len(keys) - before, 'pictures at', IR, '; end', end[0], 'wanted', t['end'][0]); say('HD draws in these pictures:', {k: v - h0[k] for k, v in hd().items()}); report()
    if end != t['end']: fail('not the same play')
    print('the same play'); sys.exit(0)
ok(call('pause')); step(50, ''); pilot.put, pilot.advance = hold, advance
slot('save'); f0 = frame(); first = pilot.cars()[0]                                       # when do the cars start? found once, then the game goes back
while max(math.dist(a[:2], b[:2]) for a, b in zip(pilot.cars()[0][1:], first[1:])) < 0.3:
    step(5, 'CROSS')
    if frame() - f0 > 3000: fail('the cars never started')
go = frame() - f0; say('the cars start', go, 'pictures after the save state'); slot('load'); base = frame()
before = max(go - 75, 1); held = ''
for _ in range(before): one()
native(f'{STILLS}/grid.png'); film = []
while len(film) < 82 + 20 * VIEW: j = len(film) - 82; held = 'CROSS+R1' if j >= 0 and j % 20 < 6 else 'CROSS'; one()      # the game takes no button before the start
pilot.drive(lambda: len(film) >= COUNT, limit=COUNT); n = len(film); keys = list(log); end = places(); f1 = frame(); film = None
say(n, 'pictures, guest frames', base + before + 1, 'to', f1, 'laps', pilot.laps())
if f1 - base != len(keys): fail('pictures and guest frames differ')
slot('load')
def again(i, end):
    while i < end:
        j = i
        while j < end and keys[j] == keys[i]: j += 1
        step(j - i, keys[i]); i = j
if os.environ.get('NOSOUND'):
    again(0, len(keys)); same = places() == end; say('played again:', 'the same' if same else 'NOT THE SAME')
    json.dump(dict(before=before, keys=keys, end=[list(c) for c in end]), open(f'{OUT}/inputs.json', 'w')); report(); sys.exit(0 if same else 1)
again(0, before); a = tap(); again(before, len(keys))
b = tap(); same = places() == end; say('played again:', 'the same' if same else 'NOT THE SAME'); r = ok(call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a), count=str(b - a)))
w = wave.open(f'{OUT}/sound.wav'); d = struct.unpack(f'<{w.getnframes() * 2}h', w.readframes(w.getnframes())); sec = w.getnframes() / w.getframerate()
peaks = [max(map(abs, d[k:k + 176400])) for k in range(0, len(d) - 1000, 176400)]
json.dump(dict(before=before, keys=keys, end=[list(c) for c in end]), open(f'{OUT}/inputs.json', 'w'))
print(f'sound {sec:.3f} s for {n / 50:.3f} s of pictures at 50, so {n / sec:.2f} pictures a second; loudest value every 2 s: {peaks}', flush=True)
open(f'{OUT}/take.txt', 'w').write(f'''game: Gran Turismo 2, disc 1 (Arcade Mode), Tahiti Road, Corvette Coupe '96, Easy; start of the race
options: the game's own, original textures, 4:3, native resolution; camera: R1 pressed {VIEW} times from picture 82
pictures: {n}, one per guest frame, f0000.png to f{n - 1:04d}.png, {n / sec:.2f} a second
sound: sound.wav, {w.getnframes()} samples at {w.getframerate()}, {sec:.3f} s, samples {a} to {b} of the game's own output, {"the same buttons played again at a stretch from the same save state" if same else "NOT THE SAME PLAY AS THE PICTURES"}
heard and seen: the cars start at picture {go - before}
loudest value every 2 s: {peaks}
''')
report()
if not same: fail('the second play differs: the sound does not belong to the pictures')
