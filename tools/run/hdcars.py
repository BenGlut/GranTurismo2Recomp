#!/usr/bin/env python3
"""hdcars.py <colour> <day|night> [seconds]: with GAME_HD=<pack> IR=4x: the cars of one Arcade race seen in the running game: which of their skins are in the pack, pictures at 4x, memory.
colour = how many times DOWN is pressed on the page of the car (the colours are listed there); two more in a night race. night: the list of courses has only days at the start, so the test sets the night flag of Tahiti Road, in the memory of the
running game only (its entry of .crsinfo; bit 0 of the flags): the game then takes the cars' pictures and models of the night, on the same course. Names no file of the game, writes only checksums and pictures of the game."""
import ctypes, json, re, subprocess
from steps import *
from scene import scene
import pilot
TIMES = int(sys.argv[1]); NIGHT = sys.argv[2] == 'night'; LONG = float(sys.argv[3]) if len(sys.argv) > 3 else 40; PID = int(subprocess.check_output(['lsof', '-t', f'-iTCP:{PORT}', '-sTCP:LISTEN'], text=True).split()[0])
ROAD = bytes.fromhex('5e7ed86a00001b00')                         # its checksum, its flags, its sky
def memory(name):
    b = (ctypes.c_uint64 * 64)(); ctypes.CDLL(None).proc_pid_rusage(PID, 0, b); v = subprocess.run(['vmmap', '-summary', str(PID)], capture_output=True, text=True).stdout
    peak = re.search(r'Physical footprint \(peak\): +(\S+)', v); print(f'{name}: footprint {b[9] / 1048576:.1f} MB, highest so far {peak[1] if peak else "?"}', flush=True)
def skins():
    seen = {}
    for x in range(0, 1024, 16):
        for y in range(0, 512, 32):
            for u in call('hd_uploads', x=x, y=y).get('uploads', []):
                if (u['w'], u['h']) == (64, 224): seen[u['hash']] = bool(u.get('in_pack'))
    return seen
reach('title', lambda: scene() == 'title', keys='START CROSS'); reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS'); frames(200); memory('menu')
for k in range(7):
    press('CROSS', after=300); big(f'page-{k + 1}')
    if k == 3:
        for t in range(TIMES + 2 * NIGHT): press('DOWN', after=100); big(f'colour-{t + 1}')
if NIGHT:
    m = b''.join(ram(0x80000000 + a, 0x10000) for a in range(0, 0x200000, 0x10000)); at = [i.start() for i in re.finditer(re.escape(ROAD), m)]; print('entries of Tahiti Road in memory:', [hex(a) for a in at])
    if not at: fail('the table of the courses is not in memory')
    for a in at: print(call('write_ram', addr=hex(0x80000000 + a + 4), val='0x1'))
reach('race', lambda: scene() == 'race' and pilot.placed(), keys='CROSS', limit=300); print('skins on the grid', skins(), 'course of', len(pilot.outline()), 'metres'); big('grid'); first = pilot.cars()[0]; k = 0
while max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pilot.cars()[0][1:], first[1:])) < 3:
    put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
    if k > 400: fail('the cars never started')
h = call('hd_textures'); t0 = time.time(); last = [0]
def see(t, d):
    if time.time() - last[0] > 3: last[0] = time.time(); big(f'race-{int(time.time() - t0):03d}')
pilot.drive(lambda: time.time() - t0 > LONG, limit=LONG + 30, see=see); z = call('hd_textures'); q, m, n = (z[k] - h[k] for k in ('draw_queries', 'matched_draws', 'applied_draws'))
memory('race'); s = skins(); print('skins', json.dumps(s), sum(s.values()), 'of', len(s), 'in the pack'); print(f'shapes {q}, in the pack {m}, {100 * m / max(q, 1):.1f} %, drawn in HD {n}, {100 * n / max(q, 1):.1f} %'); print('hd_textures', {k: v for k, v in z.items() if isinstance(v, (int, float))}); report()
