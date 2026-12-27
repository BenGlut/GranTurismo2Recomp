#!/usr/bin/env python3
"""coverage.py <disc 1 .cue> <disc 2 .cue> <version> <where> [courses-*.json...]: writes docs/hd-coverage.json (what the release needs: how much of what is drawn has an HD picture, scene by scene, and which files
of the two discs are read) from docs/hd/hdscenes-*.json and the files of courses.py. Counts only. What counts is what was drawn in HD (applied_draws); a shape that only has a picture in the pack
(matched_draws) stands beside it, under "compared". The engine's counters are read a moment apart: a scene may find a few more shapes than it asked for; it is then written as all of them."""
import glob, json, os, sys
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, W + '/tools/assets')
import gt2_vol as g
LANG = dict(zip('12345', ('English', 'French', 'German', 'Italian', 'Spanish'))); scenes = {}; compared = {}
for f in sorted(glob.glob(W + '/docs/hd/hdscenes-*.json')):
    disc, lang, course = f[:-5].split('-')[-3:]
    for name, v in json.load(open(f)).items():
        a, b = v['count']; key = f'disc {disc}, {LANG[lang]}, {name}'
        if course not in '01' and 'course' not in name: continue                          # the same way there as for the first course
        if 'matched' not in v: sys.exit(f'{f}: counted before hdscenes.py read applied_draws: run it again')
        if b: scenes[key] = [min(a, b), b]
        if v['matched']: compared[key] = [min(a, v['matched']), v['matched']]
for f in sys.argv[5:]:
    for name, r in json.load(open(f))['rows'].items(): scenes['race on ' + name] = [min(r['hd'], r['shapes']), r['shapes']]; compared['race on ' + name] = [min(r['hd'], r['matched']), r['matched']]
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
    have = [n for n in disc.files if pictures(n)]; read = [n for n in have if n.startswith(READ) or n in ('crstim.arc', '.crstims.tsd.gz') or n.endswith(('.trp.gz', '.bsp.gz', '.cdp.gz', '.cnp.gz'))]
    print(cue.split('/')[-2], len(disc.files), 'files,', len(have), 'with pictures,', len(read), 'read;', 'not read:', sorted(set(have) - set(read))[:20])
    for k, v in zip(files, (len(disc.files) + 6, len(have) + 1, len(read))): files[k] += v      # and the 6 files beside GT2.VOL; the program is the one with pictures
LEFT = ["The figures and words shown during a race (font/racefont.dat, both discs): the game sends them in strips of 8 lines and draws shapes taller than one strip; the engine finds a picture only for a shape inside one strip. About one shape in twelve of a race.",
        "The menus of the Gran Turismo disc (gtmenu: commonpic.dat, and gtmenudat.dat and iconimg.dat.gz of each language): not in the pack yet. Nearly all of what is drawn there stays original.",
        "The program of each disc holds two small pictures: not in the pack.",
        "180 files of the licence tests on the Gran Turismo disc (license/*.lgf.gz): a form that we have not read; counted as files without pictures.",
        "An empty picture of 4,096 bytes at zero that the game draws in a race: nothing to redraw.",
        "The glow of the lamps by night (crstim.arc): a soft round spot of 64 x 64 dots in 16 greys, whose edge stays stepped. For the next version. About one shape in twenty-five on Rome Night.",
        "Films and the small moving view of a course in the menus: video.",
        "24 pictures in direct colour of another edition's title page (arcade/arc_topmenu*): never seen in the video memory.",
        "Each disc holds the same pictures of cars, courses and Arcade menus: they are counted twice in the files, once in the pack."]
json.dump(dict(version=sys.argv[3], where=sys.argv[4], counter='applied_draws', scenes=scenes, compared=compared, files=files, left_out=LEFT), open(W + '/docs/hd-coverage.json', 'w'), indent=1); print(len(scenes), 'scenes', files)
