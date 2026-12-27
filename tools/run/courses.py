#!/usr/bin/env python3
"""courses.py <part|name,...> [seconds]: disc 1, with GAME_HD=<pack> IR=4x: a race on every course of the game, one after the other, from one saved state, in one session. part = 1/2, 2/2, 1/1.
For each course: pictures a second (50 is full speed), sound gaps, shapes in the pack, memory. A new player's list has three courses: the test writes the entry of another course over that of Tahiti Road,
in the memory of the running game only (.crsinfo: 24 bytes each: name, checksum, flags, sky). The courses in reverse and for two players use the same pictures and are left out.
Speed counts only on a computer that does nothing else (shared alone.sh). Names no file of the game. Writes logs/courses-<part>.json."""
import ctypes, json, re, subprocess
from steps import *
from scene import scene
import pilot
LONG = float(sys.argv[2]) if len(sys.argv) > 2 else 15; PID = int(subprocess.check_output(['lsof', '-t', '-iTCP:4376', '-sTCP:LISTEN'], text=True).split()[0]); ROAD = bytes.fromhex('5e7ed86a00001b00'); rows = {}; bad = []
# checksum of each course -> a name of ours
ALL = {}
for l in """5e7ed86a Tahiti Road|a13b8b71 Midfield Raceway|5282b835 High Speed Ring|c66bd7b6 Autumn Ring|e9abba01 Autumn Ring Mini|fe7093b3 Grand Valley Speedway|f40ca774 Grand Valley East|538fa7a8 Special Stage Route 5
555bd933 Clubman Stage Route 5|bbe5d7af Trial Mountain|1f828435 Deep Forest|9fcab57e Apricot Hill|7e04ab73 Red Rock Valley|ec70c634 Super Speedway|fc6ba362 Laguna Seca|3860beea Grindelwald|a10bcf01 Rome Full Course
9c449b4c Rome Night|1cc79751 Rome Short Course|ae62d7a2 Seattle Full Course|7c5fd7a2 Seattle Short Course|a469c674 Test Course|f42c9201 Motor Sports Land|35d2ed4f Tahiti Dirt Route 3|b5250660 Tahiti Maze
fb153f6b Smokey Mountain South|9c39c6a8 Smokey Mountain North|fc153f6b Green Forest Roadway|b3c9aa71 Pikes Peak Hill Climb|790daa9c Pikes Peak Downhill""".replace('\n', '|').split('|'): ALL[l[:8]] = l[9:]
WHICH = sys.argv[1]; todo = list(ALL)
if '/' in WHICH: a, b = map(int, WHICH.split('/')); todo = [c for i, c in enumerate(ALL) if i % b == a - 1]
else: todo = [c for c in ALL if ALL[c] in WHICH.split(',')]
def footprint(): b = (ctypes.c_uint64 * 64)(); ctypes.CDLL(None).proc_pid_rusage(PID, 0, b); return b[9] / 1048576
def now():
    h, a = call('hd_textures'), call('audio_stats'); return dict(t=time.time(), f=frame(), q=h.get('draw_queries', 0), m=h.get('matched_draws', 0), gaps=a['underruns'] + a['out']['underruns'], host=a['taps'][2]['frames'], heard=a['taps'][0]['audible'])
def state(op):
    r = call('savestate', op=op, slot=1)
    if not r.get('ok'): fail(f'state {op}: {r}')
    frames(60)
reach('title', lambda: scene() == 'title', keys='START CROSS'); reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS'); frames(200)
for _ in range(7): press('CROSS', after=300)
shot('course-page'); m = b''.join(ram(0x80000000 + a, 0x10000) for a in range(0, 0x200000, 0x10000)); at = [i.start() for i in re.finditer(re.escape(ROAD), m)]; print('entries of Tahiti Road in memory:', [hex(a) for a in at])
if len(at) != 1: fail('the table of the courses is not there once')
table = {}
for k in range(-126, 127):
    e = m[at[0] + 24 * k:at[0] + 24 * k + 20]; table.setdefault(e[:4].hex(), e)
state('save')
for c in todo:
    if c not in table: bad.append(ALL[c] + ' is not in the table'); continue
    state('load')
    for i, v in enumerate(table[c]): call('write_ram', addr=hex(0x80000000 + at[0] + i), val=hex(v))
    reach('race', lambda: scene() == 'race' and pilot.placed(), keys='CROSS', limit=200); first = pilot.cars()[0]; k = 0; long = len(pilot.outline())
    while max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pilot.cars()[0], first)) < 3 and k < 400: put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
    if k >= 400: bad.append(ALL[c] + ': no car moved'); shot('stuck'); continue
    a = now(); pilot.drive(lambda: time.time() - a['t'] > LONG, limit=LONG + 30); b = now(); shot(ALL[c].replace(' ', '-')); s = b['t'] - a['t']; q = b['q'] - a['q']
    r = rows[ALL[c]] = dict(metres=long, fps=round((b['f'] - a['f']) / s, 2), gaps=b['gaps'] - a['gaps'], host=round((b['host'] - a['host']) / 44100 / s, 2), heard=round((b['heard'] - a['heard']) / 44100, 1), shapes=q, hd=b['m'] - a['m'], memory=round(footprint(), 1), unknown=call('dispatch_stats')['miss_total'])
    print(f"{ALL[c]:24} {r['metres']:6} m  {r['fps']:5.2f} a second  gaps {r['gaps']}  sound taken {r['host']:.2f}  heard {r['heard']} s  HD {100 * r['hd'] / max(q, 1):5.1f} % of {q}  {r['memory']:.0f} MB  unknown {r['unknown']}", flush=True)
v = subprocess.run(['vmmap', '-summary', str(PID)], capture_output=True, text=True).stdout; peak = re.search(r'Physical footprint \(peak\): +(\S+)', v)
json.dump(dict(rows=rows, peak=peak and peak[1]), open(f"{W}/logs/courses-{WHICH.replace('/', 'of').replace(' ', '-').replace(',', '_')}.json", 'w'), indent=1)
print(len(rows), 'of', len(todo), 'courses;', len({r['metres'] for r in rows.values()}), 'different lengths; highest memory', peak and peak[1], '; slowest', *[f"{n} {r['fps']}" for n, r in sorted(rows.items(), key=lambda x: x[1]['fps'])[:3]]); report()
if bad or len(rows) != len(todo): sys.exit('FAILED: ' + '; '.join(bad))
