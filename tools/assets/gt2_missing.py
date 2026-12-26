#!/usr/bin/env python3
"""gt2_missing.py <disc.cue> <survey.json of gt2_survey.py> <rawfind> <hdscenes-*.json...>: where does each picture come from that was in the video memory and not in the pack?
A CRC-32 also fits by chance: about once in 9 for one picture over 485 MB. So a place that is no multiple of 4, or stands alone among its family, is not believed.
First the pictures with a header, then the raw bytes of every file, compressed parts opened (gt2_rawfind.c). Names, sizes and checksums only."""
import collections, json, subprocess, sys, zlib
import gt2_vol as g, gt2_survey as s
SKIP = 'FAULTY.PSX', 'MUSIC.DAT', 'GT2.VOL'                                                    # silence, music, and the archive that is opened file by file
def main():
    disc = g.Disc(sys.argv[1]); where = json.load(open(sys.argv[2]))['where']; seen = {}; scenes = collections.defaultdict(list)
    for p in sys.argv[4:]:
        for scene, r in json.load(open(p)).items():
            for h, (x, y, w, hh) in r['not_in_pack'].items(): seen[h] = w, hh; scenes[h].append(scene)
    rest = sorted((2 * w * h, c) for c, (w, h) in seen.items() if c not in where); found = collections.defaultdict(list); done = set(); size = 0
    print(len(seen), 'pictures or palettes not in the pack;', len(seen) - len(rest), 'have a header on the disc,', len(rest), 'are searched as raw bytes')
    p = subprocess.Popen([sys.argv[3]], stdin=subprocess.PIPE, stdout=open('work/rawfind.txt', 'w')); p.stdin.write(('%d\n' % len(rest) + ''.join('%s %d\n' % (c, n) for n, c in rest)).encode())
    def give(name, b):
        nonlocal size
        k = zlib.crc32(b), len(b)
        if k in done or not b: return
        done.add(k); size += len(b); p.stdin.write(('%s %d\n' % (name.replace(' ', '_'), len(b))).encode() + b)
    def both(name, b):
        give(name, b)
        for i, d in enumerate(s.packed(b, 0)): give(f'{name}#gz{i}', d)
    for n, (at, z) in sorted(s.walk(disc).items()):
        if n not in SKIP: both('DISC:' + n, disc.sectors(at, z))
    for n in sorted(disc.files): both(n, disc.read(n))
    p.stdin.close(); p.wait(); print(len(done), 'files and parts,', size >> 20, 'MB, code', p.returncode)
    for l in open('work/rawfind.txt'): 
        c, n, name, o = l.split()
        if int(o) % 4 == 0: found[c].append(f'{name}@{o}')
    for c, (w, h) in sorted(seen.items(), key=lambda v: (v[0] in where, v[0] in found, v[1])):
        print(c, '%4dx%-3d' % (w, h), 'header ' + where[c] if c in where else 'raw    ' + ' '.join(found[c][:2]) + (f' and {len(found[c]) - 2} more' if len(found[c]) > 2 else '') if c in found else 'NOWHERE', '|', ', '.join(dict.fromkeys(scenes[c])))
main()
