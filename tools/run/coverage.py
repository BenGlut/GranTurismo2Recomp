#!/usr/bin/env python3
"""coverage.py [--both <folder> | --passes-from <older hd-coverage.json>] <disc 1 .cue> <disc 2 .cue> <version> <where> [courses-*.json...]: writes docs/hd-coverage.json (what the release needs: how much of what is drawn has an HD picture, scene by scene, and which files
of the two discs are read) from docs/hd/hdscenes-*.json and the files of courses.py. Counts only. What counts is what was drawn in HD (applied_draws); a shape that only has a picture in the pack
(matched_draws) stands beside it, under "compared". The engine's counters are read a moment apart: a scene may find a few more shapes than it asked for; it is then written as all of them.
--both <folder>: the same counts made with the pack of passes.py, which has no picture that was made without the AI. Written under "shares": the share of the shapes drawn with both
passes, and with the first one only (all that is in HD, less those). The two counts are two runs of the same route, so only shares are compared. Also written then, under "passes": how many pictures of the pack are made each way
(docs/hd/pass1-only.txt), and how many pictures of the discs stay original."""
import glob, json, os, re, sys
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, W + '/tools/assets'); BOTH = None
if sys.argv[1:2] == ['--both']: BOTH = sys.argv[2]; del sys.argv[1:3]
OLD = None
if sys.argv[1:2] == ['--passes-from']: OLD = json.load(open(sys.argv[2])); del sys.argv[1:3]      # the same pack tool and pictures: say so in <where>
import gt2_vol as g
LANG = dict(zip('12345', ('English', 'French', 'German', 'Italian', 'Spanish')))
def count(folder, courses):
    scenes = {}; compared = {}
    for f in sorted(glob.glob(folder + '/hdscenes-*.json')): read(f, scenes, compared)
    for f in courses:
        for name, r in json.load(open(f))['rows'].items(): scenes['race on ' + name] = [min(r['hd'], r['shapes']), r['shapes']]; compared['race on ' + name] = [min(r['hd'], r['matched']), r['matched']]
    return scenes, compared
def read(f, scenes, compared):
    disc, lang, course = f[:-5].split('-')[-3:]
    for name, v in json.load(open(f)).items():
        a, b = v['count']; key = f'disc {disc}, {LANG[lang]}, {name}'
        if course not in '01' and 'course' not in name: continue                          # the same way there as for the first course
        if 'matched' not in v: sys.exit(f'{f}: counted before hdscenes.py read applied_draws: run it again')
        if b: scenes[key] = [min(a, b), b]
        if v['matched']: compared[key] = [min(a, v['matched']), v['matched']]
def passes(all_, both):
    """{group: [% with both passes, % with the first only, % original]}, of all the shapes drawn in the group"""
    if set(all_) != set(both): sys.exit(f'--both: not the same scenes: {sorted(set(all_) ^ set(both))}')
    group = lambda k: 'races' if 'race' in k or 'grid' in k else 'menus of the Gran Turismo disc' if k.startswith('disc 2') and 'menu' in k else 'start of the game' if k.endswith('start and intro') else 'menus of the Arcade disc'
    out = {}
    for name in dict.fromkeys(map(group, all_)):
        a, b = (100 * sum(v[0] for k, v in d.items() if group(k) == name) / sum(v[1] for k, v in d.items() if group(k) == name) for d in (all_, both))
        out[name] = [round(b, 1), round(max(a - b, 0), 1), round(100 - max(a, b), 1)]
    return out
scenes, compared = count(W + '/docs/hd', sys.argv[5:]); more = {}
TEXTS, DIRECT, PROGRAM = 15361, 24, 2       # pictures that stay original: the texts of the Gran Turismo menus (distinct, five languages), drawings in direct colour (the tool's own count), those of the two programs
def pictures_each_way():
    n, one = map(int, re.match(r'(\d+) pictures; (\d+) with pass 1 only', open(W + '/docs/hd/pass1-only.txt').read()).groups())
    return dict(both=n - one, first_only=one, original=TEXTS + DIRECT + PROGRAM,
                why="first_only: pictures that hold palette entries, for the palettes that the discs do not name (fades, lights); the AI works on colours, so these keep the first pass, and the pictures with their own colours have both. "
                    "Also the strips of the Gran Turismo menus that hold only small text (histories of the makers, legal notices, credits under the city map, subtitle of the logo): the AI draws holes, false accents and merged lines in them, seen on sheets; in a strip counted in both, the tiles of such text are pass 1 too. Of the pictures that have no other drawing, 93 are such strips, one is the sheet of letters of Gran Turismo Mode (gtmode_font.tim: the AI bends its accents, seen on a sheet), one a sheet of the Arcade menus without a language for which no palette is known (topmenu_panels.tim), one a skin of a car in one flat colour. "
                    "original: the %d texts of the Gran Turismo menus (the AI breaks their letters, seen on a sheet; the first pass alone changes almost nothing there and would add about 1.5 GB and an hour, measured), %d drawings in direct colour and %d pictures of the programs." % (TEXTS, DIRECT, PROGRAM))
if BOTH: more = dict(passes=pictures_each_way(), shares=passes(scenes, count(BOTH, glob.glob(BOTH + '/courses-*.json'))[0]), shares_are='of the shapes drawn, in %: with both passes, with the first pass only (no AI), original')
if OLD: more = {k: OLD[k] for k in ('passes', 'shares', 'shares_are')}
READ = ('arcade/', 'carlogo/', 'carwheel/', 'crsmap/'); files = dict(looked_at=0, with_pictures=0, read_by_the_tool=0)
def pictures(n):
    """does this file hold pictures? from docs/hd/survey-disc*.txt, and the forms without a header that NOTES.md names"""
    if n.startswith('arcade/'): return n in ARCADE
    return n in ('crstim.arc', '.crstims.tsd.gz', 'font/racefont.dat', 'gtmenu/commonpic.dat') or n.startswith(('carlogo/', 'carwheel/', 'crsmap/')) or n.endswith(('.trp.gz', '.bsp.gz', '.cdp.gz', '.cnp.gz', 'gtmenudat.dat', 'iconimg.dat.gz'))
import gt2_survey as s
for cue in sys.argv[1:3]:
    disc = g.Disc(cue); ARCADE = set()
    for n in disc.files:
        if n.startswith('arcade/'):
            b = disc.read(n)
            if s.tims(b) or any(s.tims(q) for q in s.packed(b, 0)): ARCADE.add(n)
    have = [n for n in disc.files if pictures(n)]; read = [n for n in have if n.startswith(READ) or n in ('crstim.arc', '.crstims.tsd.gz', 'font/racefont.dat', 'gtmenu/commonpic.dat') or n.endswith(('.trp.gz', '.bsp.gz', '.cdp.gz', '.cnp.gz', 'iconimg.dat.gz'))]
    print(cue.split('/')[-2], len(disc.files), 'files,', len(have), 'with pictures,', len(read), 'read;', 'not read:', sorted(set(have) - set(read))[:20])
    for k, v in zip(files, (len(disc.files) + 6, len(have) + 1, len(read))): files[k] += v      # and the 6 files beside GT2.VOL; the program is the one with pictures
LEFT = ["The texts of the Gran Turismo menus (gtmenu/<language>/gtmenudat.dat, 15,361 different pictures of small letters): original. The AI breaks their letters (seen on a sheet of the original, pass 1 and both), pass 1 alone changes almost nothing there and would add about 1.5 GB to the pack and more than an hour to its making (measured on 80 of them). Headings stand in the same pictures as the small letters.",
        "First pass only, not the AI: the pictures named in docs/hd/pass1-only.txt, and the arrows and small drawings of the panel of a race. \"passes\" says how much of what is drawn that is.",
        "The program of each disc holds two small pictures: not in the pack.",
        "180 files of the licence tests on the Gran Turismo disc (license/*.lgf.gz): a form that we have not read; counted as files without pictures.",
        "An empty picture of 4,096 bytes at zero that the game draws in a race: nothing to redraw.",
        "Films and the small moving view of a course in the menus: video.",
        "24 pictures in direct colour of another edition's title page (arcade/arc_topmenu*): never seen in the video memory.",
        "Each disc holds the same pictures of cars, courses and Arcade menus: they are counted twice in the files, once in the pack."]
json.dump(dict(version=sys.argv[3], where=sys.argv[4], counter='applied_draws', scenes=scenes, compared=compared, **more, files=files, left_out=LEFT), open(W + '/docs/hd-coverage.json', 'w'), indent=1); print(len(scenes), 'scenes', files, more.get('passes', ''), more.get('shares', ''))
