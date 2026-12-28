#!/usr/bin/env python3
"""courses.py <part|rev|rev:file,...|name,...> [seconds]: disc 1, with GAME_HD=<pack> IR=4x: a race on every course of the game, one after the other, from one saved state, in one session. part = 1/2, 2/2, 1/1.
For each course: pictures a second (50 is full speed), sound gaps, shapes in the pack, memory. A new player's list has three courses: the game looks for the checksum of the chosen one in its table of 126
courses (.crsinfo, 24 bytes each, in the order of the names of crsobj/) and takes everything from the place it finds. The test gives Tahiti Road's checksum to another entry, in the memory of the running game only. It stops when
two courses have the same length and start: on 2026-12-27 a first way of doing it drove one course 29 times (a checksum that is not found is place 0, Autumn Ring). rev: the 23 courses in reverse, named by their files (Green Forest Roadway has none, Pikes Peak Downhill is its own course). Two players: cover.py two:1.
Speed counts only on a computer that does nothing else (shared alone.sh). SHOTS=3: a picture at 4x every 3 seconds as well, to look at (then the speed does not count). Names no file of the game. Writes logs/courses-<part>.json."""
import ctypes, json, re, struct, subprocess
from steps import *
from scene import scene
import pilot
sys.path.insert(0, W + '/tools/assets')
LONG = float(sys.argv[2]) if len(sys.argv) > 2 else 15; PID = int(subprocess.check_output(['lsof', '-t', f'-iTCP:{PORT}', '-sTCP:LISTEN'], text=True).split()[0]); rows = {}; lines = {}; bad = []; SHOTS = float(os.environ.get('SHOTS', 0)); seen = [0, 0]
# the file of each course -> its name on the screen
ALL = dict(l.split(' ', 1) for l in """tahiti_t Tahiti Road|parma Midfield Raceway|testline High Speed Ring|autumn Autumn Ring|mini Autumn Ring Mini|circuit Grand Valley Speedway|short Grand Valley East|highway Special Stage Route 5
shortway Clubman Stage Route 5|mountain Trial Mountain|test_in2 Deep Forest|new_parmaS Apricot Hill|sprint2 Red Rock Valley|s_speed Super Speedway|laguna Laguna Seca|grindel Grindelwald|roma Rome Full Course
roma_night Rome Night|roma_short Rome Short Course|seattle Seattle Full Course|seatt_s Seattle Short Course|speed Test Course|cart Motor Sports Land|tahiti_d_new Tahiti Dirt Route 3|tahiti_test7 Tahiti Maze
nn_dirt_2 Smokey Mountain South|no_name_dirt Smokey Mountain North|nn_dirt_3 Green Forest Roadway|pikes Pikes Peak Hill Climb|pikes_rev Pikes Peak Downhill""".replace('\n', '|').split('|'))
ROAD = bytes.fromhex('5e7ed86a00001b00')          # Tahiti Road: its checksum, its flags, its sky
import gt2_vol, glob
ORDER = sorted(f[7:-7] for f in gt2_vol.Disc(glob.glob(f'{W}/ISO/disc1/*.cue')[0]).files if f.startswith('crsobj/') and f.endswith('.tro.gz'))
WHICH = sys.argv[1]
if WHICH.split(':')[0] == 'rev': ALL = {c: c for c in ('tahiti_t_rev parma_rev rev_testline rev_autumn rev_mini rev_circuit rev_short Rhighway Rshortway rev_mountain rev_test_in2 new_parmaS_rev rev_sprint2 lagunareverse '
                                        'rev_roma rev_roma_night rev_roma_short seattle_r seatt_s_r speedreverse nn_dirt_2_rev no_name_dirt_rev tahiti_d_new_rev').split()}
todo = list(ALL)
if '/' in WHICH: a, b = map(int, WHICH.split('/')); todo = [c for i, c in enumerate(ALL) if i % b == a - 1]
elif ':' in WHICH: todo = WHICH.split(':')[1].split(',')
elif WHICH != 'rev': todo = [c for c in ALL if ALL[c] in WHICH.split(',')]
def footprint():
    """what the game holds now, and the most it ever held, in MB, as macOS counts it"""
    b = (ctypes.c_uint64 * 64)(); ctypes.CDLL(None).proc_pid_rusage(PID, 4, b); return b[9] / 1048576, b[30] / 1048576
def now():
    h, a = call('hd_textures'), call('audio_stats'); return dict(t=time.time(), f=frame(), q=h.get('draw_queries', 0), m=h.get('matched_draws', 0), a=h.get('applied_draws', 0), gaps=a['underruns'] + a['out']['underruns'], host=a['taps'][2]['frames'], heard=a['taps'][0]['audible'])
def see(t, d):
    if SHOTS and time.time() - seen[0] > SHOTS: seen[0] = time.time(); seen[1] += 1; big(f"{ALL[c].replace(' ', '-')}-{seen[1]:03d}")
def outline():
    """the line of the course, once it is read twice the same: the game may still be loading it when the grid is shown"""
    last = None
    for _ in range(90):
        try: line = pilot.outline()
        except (StopIteration, struct.error, ZeroDivisionError): line = None
        if line and len(line) > 300 and line == last: return line
        last = line; frames(20)
    fail('no line of the course in memory')
def state(op):
    r = call('savestate', op=op, slot=1)
    if not r.get('ok'): fail(f'state {op}: {r}')
    frames(60)
reach('title', lambda: scene() == 'title', keys='START CROSS'); reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS'); frames(200)
for _ in range(7): press('CROSS', after=300)
shot('course-page'); m = b''.join(ram(0x80000000 + a, 0x10000) for a in range(0, 0x200000, 0x10000)); at = [i.start() for i in re.finditer(re.escape(ROAD), m)]; print('entries of Tahiti Road in memory:', [hex(a) for a in at])
if len(at) != 1: fail('the table of the courses is not there once')
state('save')
for c in todo:
    state('load')
    if c != 'tahiti_t':
        for a, v in ((at[0], b'\xff\xff\xff\xff'), (at[0] + 24 * (ORDER.index(c) - ORDER.index('tahiti_t')), ROAD[:4])):
            for i in range(4): call('write_ram', addr=hex(0x80000000 + a + i), val=hex(v[i]))
    reach('race', lambda: scene() == 'race' and pilot.placed(), keys='CROSS', limit=200); first = pilot.cars()[0]; k = 0; line = outline(); long = len(line); same = [n for n, v in lines.items() if v == (long, line[0][:2])]; lines[ALL[c]] = long, line[0][:2]
    if same: fail(f'{ALL[c]} is the same course as {same}')
   
    while max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pilot.cars()[0], first)) < 3 and k < 400: put(1, 'CROSS' if k % 4 < 2 else ''); k += 1; frames(10)
    if k >= 400: bad.append(ALL[c] + ': no car moved'); shot('stuck'); continue
    a = now(); pilot.drive(lambda: time.time() - a['t'] > LONG, limit=LONG + 30, see=see); b = now(); shot(ALL[c].replace(' ', '-')); s = b['t'] - a['t']; q = b['q'] - a['q']
    r = rows[ALL[c]] = dict(metres=long, fps=round((b['f'] - a['f']) / s, 2), gaps=b['gaps'] - a['gaps'], host=round((b['host'] - a['host']) / 44100 / s, 2), heard=round((b['heard'] - a['heard']) / 44100, 1), shapes=q, hd=b['a'] - a['a'], matched=b['m'] - a['m'], memory=round(footprint()[0], 1), peak=round(footprint()[1], 1), unknown=call('dispatch_stats')['miss_total'])
    print(f"{ALL[c]:24} {r['metres']:6} m  {r['fps']:5.2f} a second  gaps {r['gaps']}  sound taken {r['host']:.2f}  heard {r['heard']} s  HD {100 * r['hd'] / max(q, 1):5.1f} % of {q}, {100 * r['hd'] / max(r['matched'], 1):.2f} % of those with a picture  {r['memory']:.0f} MB, {r['peak']:.0f} at the highest  unknown {r['unknown']}", flush=True)
v = subprocess.run(['vmmap', '-summary', str(PID)], capture_output=True, text=True).stdout; open(f"{W}/logs/memory-courses.txt", 'w').write(v); peak = footprint()[1]
m = [r['memory'] for r in rows.values()]; print('memory added by the last ten courses:', f'{m[-1] - m[-11]:+.1f} MB' if len(m) > 10 else 'too few courses')
json.dump(dict(rows=rows, peak=round(peak, 1)), open(f"{W}/logs/courses-{WHICH.replace('/', 'of').replace(' ', '-').replace(',', '_')}.json", 'w'), indent=1)
print(len(rows), 'of', len(todo), 'courses;', len({r['metres'] for r in rows.values()}), 'different lengths; highest memory', f'{peak:.1f} MB', '; slowest', *[f"{n} {r['fps']}" for n, r in sorted(rows.items(), key=lambda x: x[1]['fps'])[:3]]); report()
if bad or len(rows) != len(todo): sys.exit('FAILED: ' + '; '.join(bad))
