#!/usr/bin/env python3
"""Self-test of the letters of a race in the HD pack: a small letter keeps its shape. No disc, no graphics card: a font drawn here goes through pass 1 and the finish step of gt2_hdpack.py.
0.4.0 failed it: both passes filled the corner between a letter and its tail of one dot, and "Lap" read "LaD"."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dualpass as d, gt2_hdpack as h

W, H = 512, 256
SIGNS = {'p': ('####.', '##.##', '##.##', '##.##', '####.', '##...'), 't': ('.##..', '#####', '.##..', '.##..', '.####'), 'stair': ('....##', '...##.', '..##..', '.##...', '##....')}
AT = {'p': (40, 42), 't': (60, 42), 'stair': (80, 42)}

def font():
    """the levels of a race font: the signs in 14, a dark edge (1) around them"""
    px = bytearray(W * H)
    for name, rows in SIGNS.items():
        x0, y0 = AT[name]
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c == '#': px[(y0 + y) * W + x0 + x] = 14
    for at in [i for i in range(W * H) if px[i] == 14]:
        for q in (at - W - 1, at - W, at - W + 1, at - 1, at + 1, at + W - 1, at + W, at + W + 1):
            if not px[q]: px[q] = 1
    return bytes(px[i] | px[i + 1] << 4 for i in range(0, W * H, 2))

def pictures(folder):
    """-> the 4 times larger font as the pack gets it: entry of each dot, W * 4 wide"""
    pack = h.Pack(); data = font(); h.letters(pack, data); rows = [d.plain(a) for a in pack.arts]; big = {}
    lines = {zlib_crc(data[y * W // 2:(y + 8) * W // 2]): y for y in range(0, H, 8)}
    for crc, sheet in pack.sheets.items():
        job = d.sheet_job(folder, crc, sheet, 0, None, d.laid(sheet['index'], rows)); d.finished((sheet.get('finish'), job))
        w, tall, c, raw = d.read_png(job[0])
        for r in range(tall): big[lines[crc] * 4 + r] = bytes(raw[r * w * c:(r + 1) * w * c:c])
    return big

def zlib_crc(b):
    import zlib
    return zlib.crc32(b)

def main():
    bad = []
    with tempfile.TemporaryDirectory() as folder: big = pictures(folder)
    def letter(name, x, y):
        """how many of the 16 dots of this dot of a sign show the letter"""
        X, Y = (AT[name][0] + x) * 4, (AT[name][1] + y) * 4
        return sum(big[Y + v][X + u] % 16 > 1 for u in range(4) for v in range(4))
    def check(what, ok):
        if not ok: bad.append(what)
    check('the corner between the bowl of the p and its tail is filled: it reads as a D', letter('p', 2, 5) == 0)
    check('the tail of the p is gone', letter('p', 0, 5) >= 12 and letter('p', 1, 5) >= 12)
    check('the hole of the p is filled', not any(letter('p', 2, y) for y in (1, 2, 3)))
    check('the bar of the t melts into its stem: it reads as an arrow', letter('t', 0, 0) == 0 and letter('t', 0, 2) == 0 and letter('t', 3, 0) == 0 and letter('t', 3, 2) == 0)
    check('a 45 degree stroke is left as square steps', letter('stair', 3, 0) == 3 and letter('stair', 4, 0) == 13)
    for what in bad: print('letters: ' + what)
    if not bad: print('letters: OK')
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main())
