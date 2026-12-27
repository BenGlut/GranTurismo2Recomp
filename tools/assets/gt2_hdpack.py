#!/usr/bin/env python3
"""gt2_hdpack.py - make an HD texture pack for Gran Turismo 2 (PS1, Europe) from your own disc, Arcade Mode or Gran Turismo Mode. Python 3, standard library only.

  gt2_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

Every picture is made 4 times larger, with its own colours. Keep the pack on your machine: it is made from the game's artwork. This tool
contains no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card.

Files read by psxrecomp: Hashes.ini + gt2-texture-replacements/TTTTTTTT-*.png, T = CRC-32 of the picture that the game uploads.
  T-PPPPPPPP.png  colours, for one palette (P = CRC-32 of the palette).
  T-index.png     red = palette index: one picture follows every palette. For the cars (up to 30 colours each), and for pictures that the disc gives
                  without a palette: of these, only the figures and the panel of a race have pass 2."""
import os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dualpass as d, gt2_cars as cars, gt2_survey as s, gt2_vol as g
VERSION = 3      # raise it when the pictures change: the launcher then makes the pack again
SQUARE = 256     # a larger picture is cut in squares, each with what lies around it: the AI's page holds 488 at most
APART = tuple(1 + (n * 7 & 31 | (n * 13 + 5 & 31) << 5 | (n * 19 + 11 & 31) << 10) % 32767 for n in range(256))   # no palette known: colours that never look alike

def lines(w, h, px, side):
    """a picture's lines seen from one side, the outermost first"""
    if side < 2: return [px[x::w] for x in (range(w) if side == 0 else range(w - 1, -1, -1))]
    return [px[y * w:(y + 1) * w] for y in (range(h) if side == 2 else range(h - 1, -1, -1))]
def step(p, q): return sum(abs((a & 31) - (b & 31)) + abs((a >> 5 & 31) - (b >> 5 & 31)) + abs((a >> 10 & 31) - (b >> 10 & 31)) + 99 * ((a == 0) != (b == 0)) for a, b in zip(p, q)) / len(p)
def neighbours(pics, alone=False):
    """The pictures of one course, (w, h, colours) -> for each, what lies on its four sides: the one of this course, often itself, whose opposite line fits as well as any two lines
    inside. alone: a board stands beside itself or nothing. The road's two halves have the same line at their common border and the game's shapes stop before the last one: what follows
    is then the neighbour's second line."""
    seen = [[lines(*q, side) for side in range(4)] for q in pics]; out = []
    for n in range(len(pics)):
        near = []
        for side in range(4):
            own = seen[n][side]
            if len(set(own[0])) < 3: near.append(None); continue                          # one plain colour: the frame of a sign, which fits everything and goes on with nothing
            usual = sum(map(step, own, own[1:])) / max(len(own) - 1, 1); best = None
            for m in [n] + [m for m in range(len(pics)) if m != n and not alone]:
                q = seen[m][side ^ 1]
                if len(q[0]) == len(own[0]) and len(q) > 2:
                    v = step(own[0], q[0])
                    if best is None or v < best[0]: best = v, q
            v, q = best if best else (1e9, None)
            if v > 1.3 * usual + .4: near.append(None); continue
            q = q[1 if v < .3 * usual else 0:]; near.append([q[k % len(q)] for k in range(d.REACH)])
        out.append(near)
    return out

class Pack:
    def __init__(self): self.arts = []; self.known = {}; self.sheets = {}
    def art(self, w, h, px, pal, around=None):
        k = w, h, px, pal
        if k not in self.known: self.known[k] = len(self.arts); self.arts.append(d.Art(w, h, px, pal, around, flat=not (around and any(around)), small=pal is APART))
        return self.known[k]
    def sheet(self, w, h, data): return self.sheets.setdefault(zlib.crc32(data), dict(w=w, h=h, data=data, put={}, index=None))
    def whole(self, w, h, data, mode, pal, around=None, top=0, tall=None):
        """a picture of w words x h lines, as the game uploads it. pal: its palette, or None. The strips of a tall picture: data is all of it, the upload is `tall` lines from `top` on"""
        W = w * (2 if mode else 4); all_px = data if mode else bytes(v for b in data for v in (b & 15, b >> 4)); n = tall or h; part = data[top * w * 2:(top + n) * w * 2]
        if not any(part): return
        sh = self.sheet(w, n, part); look = pal or APART[:256 if mode else 16]; look = APART if pal is None else look; key = mode, pal
        if key in sh['put'] or pal is None and sh['index']: return
        put = {}
        if W <= 2 * SQUARE - 24 and n == h: put[0, 0, W, n] = self.art(W, n, tuple(all_px), look, around)
        else:
            col = [look[v] for v in all_px]
            for y in range(top, top + n, SQUARE):
                for x in range(0, W, SQUARE):
                    a, b = min(SQUARE, W - x), min(SQUARE, top + n - y); R = range(d.REACH)
                    beside = [[[col[r * W + x - 1 - k] for r in range(y, y + b)] for k in R] if x >= d.REACH else None, [[col[r * W + x + a + k] for r in range(y, y + b)] for k in R] if x + a + d.REACH <= W else None,
                              [col[(y - 1 - k) * W + x:(y - 1 - k) * W + x + a] for k in R] if y >= d.REACH else None, [col[(y + b + k) * W + x:(y + b + k) * W + x + a] for k in R] if y + b + d.REACH <= h else None]
                    put[x, y - top, a, b] = self.art(a, b, tuple(v for r in range(y, y + b) for v in all_px[r * W + x:r * W + x + a]), look, beside)
        if pal is None: sh['index'] = mode, put
        else:
            sh['put'][key] = put
            if not sh['index']: sh['index'] = mode, put                                   # any other palette (a fade, a page that shades it): pass 1 follows it

def scenery(pack, disc, courses):
    """courses, skies, advertising boards: each picture with the palette that stays in the video memory"""
    names = [n for n in sorted(disc.files) if n.startswith('crsobj/') and n.endswith('.trp.gz') and (not courses or n[7:-7] in courses)] + [n for n in sorted(disc.files) if n.startswith('bgsobj/') and n.endswith('.bsp.gz')] + ['.crstims.tsd.gz']
    for n in names:
        boards = 'crstims' in n; ts = (g.boards if boards else g.pictures)(disc.read(n)); key = [(zlib.crc32(t.data), (0, t.pal)) for t in ts]
        if all(c in pack.sheets and p in pack.sheets[c]['put'] for c, p in key): continue
        for t, near in zip(ts, neighbours([(t.w * 4, t.h, [t.pal[v] for b in t.data for v in (b & 15, b >> 4)]) for t in ts], boards)): pack.whole(t.w, t.h, t.data, 0, t.pal, near)

def framed(pack, b):
    """every picture in the console's own form inside a file -> how many in direct colour were left"""
    left = 0
    for o, kind, x, y, w, h in s.tims(b):
        q = o + 8; pals = []
        if kind & 8: n, _, _, pw, ph = struct.unpack_from('<IHHHH', b, q); c = 256 if kind & 1 else 16; v = struct.unpack_from('<%dH' % (pw * ph), b, q + 12); pals = [v[i:i + c] for r in range(ph) for i in range(r * pw, r * pw + pw - c + 1, c)]; q += n
        if kind & 3 > 1: left += 1; continue
        for pal in pals[:16] or [None]: pack.whole(w, h, b[q + 12:q + 12 + 2 * w * h], kind & 1, pal and tuple(pal))
    return left

def glow(pack, b):
    """the round light of the lamps (crstim.arc), 64 x 64 dots: its place in the video memory goes past the right edge, so it is not found as the others are"""
    o = b.find(struct.pack('<5I', 16, 8, 44, 508 << 16 | 544, 1 << 16 | 16)); q = o + 52
    if o < 0 or struct.unpack_from('<I4xHH', b, q) != (2060, 16, 64): return
    pal = struct.unpack_from('<16H', b, o + 20); data = b[q + 12:q + 2060]; pack.whole(16, 64, data, 0, pal)
    for put in pack.sheets[zlib.crc32(data)]['put'].values():
        for n in put.values(): pack.arts[n].more = 'glow'

def soft(a):
    """a light in 16 levels -> x4 without steps, going down to nothing at its edge (the lowest level on the disc is half of the brightest). 127 = see-through, where the disc has no dot"""
    w, h = a.w, a.h; v = [d.c16(a.pal[i])[0] for i in a.px]; clamp = lambda i, n: min(max(i, 0), n - 1); pull = []
    for k in range(4):
        f = (k + .5) / 4 - .5; g = [2.718281828 ** (-(i - f) ** 2 / 1.6) for i in range(-3, 4)]; pull.append([x / sum(g) for x in g])
    across = [[sum(p * v[y * w + clamp(x + i - 3, w)] for i, p in enumerate(pull[k])) for x in range(w) for k in range(4)] for y in range(h)]; rows = []
    for y in range(h):
        for k in range(4):
            line = [round(sum(p * across[clamp(y + i - 3, h)][x] for i, p in enumerate(pull[k]))) for x in range(w * 4)]
            rows.append(b''.join(bytes((c, c, c, 255 if a.px[y * w + x // 4] else 127)) if c > 3 else bytes(4) for x, c in enumerate(line)))
    return rows
def blend(arts, hd, say, pool, p0, p1):
    for n, a in enumerate(arts):
        if a.more == 'glow' and hd.get(n): hd[n] = soft(a)

def grey(v): return v << 10 | v << 5 | v
def faint(px, W, H, top):
    """dots of the letters whose highest level is top, with the dark edge around them: a full letter goes up to 14 or 15"""
    pale = bytearray(W * H); seen = bytearray(W * H)
    for at in range(W * H):
        if px[at] < 2 or seen[at]: continue
        seen[at] = 1; one = [at]
        for p in one:
            for q in (p - W, p + W, p - 1, p + 1, p - W - 1, p - W + 1, p + W - 1, p + W + 1):
                if 0 <= q < W * H and px[q] > 1 and not seen[q]: seen[q] = 1; one.append(q)
        if max(px[p] for p in one) == top:
            for p in one: pale[p] = 1
    for at in [p for p in range(W * H) if pale[p]]:       # and the edge around it
        for q in (at - W, at + W, at - 1, at + 1):
            if 0 <= q < W * H and px[q] < 2: pale[q] = 1
    return pale

PANEL = 0x3e2cf20b   # arcade/game_status_files.gz, 256 x 234 dots: the same on both discs
CELLS = [(80 * x, 80 * y, 80, 80, 0) for y in (0, 1) for x in (0, 1, 2)] + [(240, 16 * n, 16, 16, 0) for n in range(10)] + [(16 * n, 160, 16, 16, 0) for n in range(12)] + \
        [(192, 160, 40, 16, 1), (216, 176, 40, 16, 1)] + [(36 * n, 176, 36, 24, 1) for n in range(6)] + [(0, 200, 28, 28, 0), (28, 200, 28, 28, 0), (56, 200, 60, 14, 1), (116, 200, 60, 14, 0)]
def panel(pack):
    """the rev counters, the speed, the gear, the place, km/h: one picture without a palette, in levels as the letters below. Each cell is drawn alone, so that nothing of its neighbour comes in.
    Last value 1: written the other way round, 0 the letter, 14 the dark edge, 15 see-through or nothing. The figures of the rev counters stop at 2"""
    sh = pack.sheets.get(PANEL)
    if not sh or (sh['w'], sh['h']) != (64, 234): return
    W, H = 256, 234; px = [v for q in sh['data'] for v in (q & 15, q >> 4)]; pale = faint(px, W, H, 2); over = {}
    up = tuple([0] + [grey(1 + 2 * v) for v in range(1, 16)] + [0, grey(3)] + [grey(31)] * 14); down = tuple([grey(1 + 3 * v // 2) for v in range(15)] + [grey(31)])
    for x, y, w, h, other in CELLS:
        dots = [r * W + c for r in range(y, y + h) for c in range(x, x + w)]
        over[x, y, w, h] = len(pack.arts); pack.arts.append(d.Art(w, h, bytes(px[p] + (0 if other else 16 * pale[p]) for p in dots), down if other else up, flat=False, follow=16))
    sh['index'] = sh['index'][:2] + (over,)

def letters(pack, b):
    """the figures and words of a race (font/racefont.dat): one picture of 512 dots in 4 bits, four alphabets, sent in strips of 8 lines. The entries are levels: 0 nothing, 1 the dark edge,
    15 the letter; the palest alphabet, below on the right, stops at 3. The game colours them with many palettes, so one picture follows them all. Each strip is drawn with the lines above and below it"""
    W, tall, half = 512, 8, 256; H = len(b) * 2 // W; px = [v for q in b for v in (q & 15, q >> 4)]; pale = faint(px, W, H, 3)
    pal = tuple([0] + [grey(1 + 2 * v) for v in range(1, 16)] + [0, grey(3), grey(17), grey(31)] + [grey(31)] * 12)
    px = [v + 16 * o for v, o in zip(px, pale)]; col = [pal[v] for v in px]; dot = lambda x, y, x0: col[y * W + x] if x0 <= x < x0 + half and 0 <= y < H else 0; R = range(d.REACH)
    for y in range(0, H, tall):
        part = b[y * W // 2:(y + tall) * W // 2]
        if not any(part): continue
        put = {}
        for x in (0, half):
            near = [None, None, [[dot(q, y - 1 - k, x) for q in range(x, x + half)] for k in R], [[dot(q, y + tall + k, x) for q in range(x, x + half)] for k in R]]
            put[x, 0, half, tall] = len(pack.arts); pack.arts.append(d.Art(half, tall, bytes(v for r in range(y, y + tall) for v in px[r * W + x:r * W + x + half]), pal, near, flat=False, follow=16))
        pack.sheet(W // 4, tall, part)['index'] = 0, put

def bodies(pack, disc, only, say):
    """the skins of the cars, one picture each for all their colours; what two skins share is drawn once"""
    W, H, R = cars.W, cars.H, range(d.REACH); names = [n[:-7] for n in sorted(disc.files) if n.endswith('.cdp.gz') and (not only or n[7:-7] in only)]
    bases, skins = cars.skins(disc, names, lambda i, n: say(.06 + .05 * i / n, 'Reading the cars')); first = len(pack.arts)
    for px, pal, kinds in bases: pack.arts.append(d.Art(W, H, px, pal, follow=16)); pack.arts[-1].kinds = kinds
    for data, k, diff, px, pal, kinds in skins:
        over = {}
        for x, y, w, h in diff:
            box = x, y, w, h, px, pal; cut = lambda x, y, w, h: px[y * W + x:y * W + x + w]
            near = [[[pal[px[r * W + x - 1 - q]] for r in range(y, y + h)] for q in R] if x else None, [[pal[px[r * W + x + w + q]] for r in range(y, y + h)] for q in R] if x + w < W else None,
                    [[pal[v] for v in cut(x, y - 1 - q, w, 1)] for q in R] if y else None, [[pal[v] for v in cut(x, y + h + q, w, 1)] for q in R] if y + h < H else None]
            over[x, y, w, h] = len(pack.arts); pack.arts.append(d.Art(w, h, b''.join(cut(x, r, w, 1) for r in range(y, y + h)), pal, near, follow=16, flat=False)); pack.arts[-1].kinds = kinds
        pack.sheet(W // 4, H, data)['index'] = 0, {(0, 0, W, H): first + k}, over

def read(source, only, say):
    disc = g.Disc(source); pack = Pack(); left = 0
    want = only.split(',') if only else []; few = {v[4:] for v in want if v.startswith('car:')}; some = [v for v in want if not v.startswith('car:') and v not in ('menus', 'race')]
    if not only or some: scenery(pack, disc, some)
    if not only or few: bodies(pack, disc, few, say)
    if not only or 'menus' in want:
        for n in sorted(disc.files):
            if n == 'crstim.arc' or n.startswith(('arcade/', 'carlogo/', 'carwheel/', 'crsmap/')) and (not only or 'menus' in want):
                b = disc.read(n); left += framed(pack, b)
                if n == 'crstim.arc': glow(pack, b)
                if n.startswith(('arcade/', 'crstim')):
                    for q in s.packed(b, 0): left += framed(pack, q)
    panel(pack)
    if (not only or 'race' in want) and 'font/racefont.dat' in disc.files: letters(pack, disc.read('font/racefont.dat'))
    say(.11, '%d drawings; %d in direct colour are left as they are' % (len(pack.arts), left), True)
    return pack.arts, pack.sheets

if __name__ == '__main__':
    d.run(d.Tool('Gran Turismo 2', 'gt2_hdpack.py', VERSION, 'gt2-texture-replacements', read, __doc__, only=('--only', 'for a test, only these courses (with the skies and boards), cars, the menus, the figures of the race: tahiti_t,parma,car:ccrcn,car:t002n,menus,race'), blend=blend))
