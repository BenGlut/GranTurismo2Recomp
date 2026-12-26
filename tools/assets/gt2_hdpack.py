#!/usr/bin/env python3
"""gt2_hdpack.py - study, not in any kit: HD pictures of the courses of Gran Turismo 2 (PS1, Europe) from your own disc. Python 3, standard library only.

  gt2_hdpack.py <disc.cue | disc.bin> --out <pack folder> [--courses tahiti_t,tahiti_t_2p] [--ai <Real-ESRGAN folder>] [--jobs N]

Every course and sky picture, and every advertising board, is made 4 times larger with its own colours, by the two passes of dualpass.py. Keep the pack on your machine: it is made from the game's artwork.
psxrecomp finds a picture by its content: gt2-texture-replacements/TTTTTTTT-PPPPPPPP.png, T = CRC-32 of the uploaded picture, P = CRC-32 of its palette."""
import argparse, collections, multiprocessing, os, shutil, struct, sys, tempfile, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gt2_vol as g
from dualpass import *
IMAGES = 'gt2-texture-replacements'; PAGE = 1024

Art = collections.namedtuple('Art', 'w h px near')           # in texels; px: 15-bit colours; near: for each side (left, right, top, bottom) the 8 lines beside it, or None

def lines(w, h, px, side):
    """a picture's lines seen from one side, the outermost first"""
    if side < 2: return [px[x::w] for x in (range(w) if side == 0 else range(w - 1, -1, -1))]
    return [px[y * w:(y + 1) * w] for y in (range(h) if side == 2 else range(h - 1, -1, -1))]
def step(p, q): return sum(abs((a & 31) - (b & 31)) + abs((a >> 5 & 31) - (b >> 5 & 31)) + abs((a >> 10 & 31) - (b >> 10 & 31)) + 99 * ((a == 0) != (b == 0)) for a, b in zip(p, q)) / len(p)
def neighbours(ts, alone=False):
    """The pictures of one course -> their Art. What lies beside a picture: the one of this course, often itself, whose opposite line fits as well as any two lines inside.
    alone: a board stands beside itself or nothing. The road's two halves have the same line at their common border and the game's shapes stop before the last one: what follows is then the neighbour's second line."""
    pics = [(t.w * 4, t.h, [t.pal[v] for b in t.data for v in (b & 15, b >> 4)]) for t in ts]; seen = [[lines(*q, s) for s in range(4)] for q in pics]; out = []
    for n, (w, h, px) in enumerate(pics):
        near = []
        for s in range(4):
            own = seen[n][s]
            if len(set(own[0])) < 3: near.append(None); continue                          # one plain colour: the frame of a sign, which fits everything and goes on with nothing
            usual = sum(map(step, own, own[1:])) / (len(own) - 1); best = None
            for m in [n] + [m for m in range(len(ts)) if m != n and not alone]:
                q = seen[m][s ^ 1]
                if len(q[0]) == len(own[0]) and len(q) > 2:
                    d = step(own[0], q[0])
                    if best is None or d < best[0]: best = d, q
            d, q = best if best else (1e9, None)
            if d > 1.3 * usual + .4: near.append(None); continue
            q = q[1 if d < .3 * usual else 0:]; near.append([q[k % len(q)] for k in range(PAD)])
        out.append(Art(w, h, px, near))
    return out
def collect(disc, courses):
    """-> [(name of the picture in the pack, Tim, Art)], each picture once"""
    names = [n for n in sorted(disc.files) if n.startswith('crsobj/') and n.endswith('.trp.gz') and (not courses or n[7:-7] in courses)] + [n for n in sorted(disc.files) if n.startswith('bgsobj/') and n.endswith('.bsp.gz')] + ['.crstims.tsd.gz']
    out = {}
    for n in names:
        ts = (g.boards if 'crstims' in n else g.pictures)(disc.read(n)); key = ['%08x-%08x.png' % (zlib.crc32(t.data), zlib.crc32(struct.pack('<16H', *t.pal))) for t in ts]
        if all(k in out for k in key): continue
        for k, t, a in zip(key, ts, neighbours(ts, 'crstims' in n)): out.setdefault(k, (t, a))
    return [(k, *v) for k, v in sorted(out.items())]
def wide(a):
    """its colours and what lies beside it, or its border repeated: rows of w + 2 * PAD"""
    L, R, T, B = a.near; out = []
    for y in range(-PAD, a.h + PAD):
        if y < 0 and T: row = T[-y - 1]
        elif y >= a.h and B: row = B[y - a.h]
        else: r = min(max(y, 0), a.h - 1); row = a.px[r * a.w:(r + 1) * a.w]
        r = min(max(y, 0), a.h - 1); inside = 0 <= y < a.h
        out += [L[k][r] if L and inside else row[0] for k in range(PAD - 1, -1, -1)] + list(row) + [R[k][r] if R and inside else row[-1] for k in range(PAD)]
    return out, a.w + 2 * PAD, a.h + 2 * PAD
def cut(big, W, t, n, step): return [big[((y + PAD * n) * W * n + PAD * n) * step:((y + PAD * n) * W * n + (PAD + t.w) * n) * step] for y in range(t.h * n)]
def pass1(job):
    path, t = job; col, W, H = wide(t); near = nearness(lambda v: v); big = scale2x(scale2x(col, W, H, near), W * 2, H * 2, near); tab = {v: c16(v) for v in set(big)}
    png(path, t.w * 4, t.h * 4, b''.join(tab[v] for r in cut(big, W, t, 4, 1) for v in r)); return 1
def place(items):
    """the padded pictures on pages, at x2 -> [[(number, x, y)]]"""
    out = []; now = []; x = y = row = 0
    for n in sorted(range(len(items)), key=lambda n: (-items[n].h, -items[n].w)):
        t = items[n]; w, h = (t.w + 2 * PAD) * 2, (t.h + 2 * PAD) * 2
        if x + w > PAGE: x = 0; y += row; row = 0
        if y + h > PAGE: out.append(now); now = []; x = y = row = 0
        now.append((n, x, y)); x += w; row = max(row, h)
    return out + [now]
def write_page(job):
    path, ts = job; b = bytearray(b'\x80\x80\x80\xff' * (PAGE * PAGE))
    for t, x, y in ts:
        col, W, H = wide(t); big = scale2x(fill(col, W, H), W, H, nearness(lambda v: v)); tab = {v: c16(v)[:3] + b'\xff' for v in set(big)}
        for r in range(H * 2): b[((y + r) * PAGE + x) * 4:((y + r) * PAGE + x + W * 2) * 4] = b''.join([tab[v] for v in big[r * W * 2:(r + 1) * W * 2]])
    png(path, PAGE, PAGE, bytes(b)); return 1
def read_page(job):
    """the AI's page -> the pictures of the pack; a damaged one keeps pass 1. Returns how many were damaged"""
    src, dst, ts = job; S, _, c, b = read_png(dst); s, _, sc, sb = read_png(src); bad = 0
    for path, t, x, y in ts:
        col, W, H = wide(t); w, h = W * 2, H * 2; part = lambda d, n, c, m: b''.join(d[((y * m + r) * n + x * m) * c:((y * m + r) * n + (x + w) * m) * c] for r in range(h * m))
        big, small = part(b, S, c, 2), part(sb, s, sc, 1); ch = [bytearray(big[k::c]) for k in range(3)]
        if damaged([bytes(v) for v in ch], w * 2, (w, h, sc, small)): bad += 1; continue
        look = [c16(v) for v in fill(list(col), W, H)]; look = [v for r in cut(look, W, t, 1, 1) for v in r]; tw = t.w
        keep_colour(ch, W * 4, PAD * 4 * W * 4 + PAD * 4, tw * 4, t.h * 4, means([bytes([v[k] for v in look]) for k in range(3)], tw, 0, tw, t.h, 16))
        draw = outline(col, W, H); rows = [bytearray(b'\xff' * (tw * 16)) for _ in range(t.h * 4)]
        for k in range(3):
            for r, line in zip(rows, cut(ch[k], W, t, 4, 1)): r[k::4] = line
        if draw:
            for r, line in zip(rows, cut(draw, W, t, 4, 1)):
                for i, v in enumerate(line):
                    if v != 1: r[i * 4:i * 4 + 4] = b'\0\0\0\0' if not v else r[i * 4:i * 4 + 3] + b'\x7f'
        png(path, tw * 4, t.h * 4, b''.join(rows))
    return bad

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('source'); p.add_argument('--out', required=True); p.add_argument('--courses'); p.add_argument('--ai')
    p.add_argument('--jobs', type=int, default=max(1, (os.cpu_count() or 2) // 2)); a = p.parse_args(); out = os.path.join(a.out, IMAGES); say = Report(False)
    if os.path.exists(a.out) and os.listdir(a.out): sys.exit(a.out + ' is not empty')
    items = collect(g.Disc(a.source), a.courses and a.courses.split(',')); arts = [i[2] for i in items]; os.makedirs(out); at = lambda n: os.path.join(out, items[n][0]); passes = 1; bad = 0
    with multiprocessing.Pool(a.jobs) as pool:
        say.pool(pool.imap_unordered(pass1, [(at(n), t) for n, t in enumerate(arts)]), len(items), 0, .4, 'Pass 1')
        if a.ai:
            exe = find_ai(a.ai)
            if not exe: sys.exit('no realesrgan-ncnn-vulkan in ' + a.ai)
            with tempfile.TemporaryDirectory(dir=a.out) as tmp:
                src, dst = os.path.join(tmp, 'src'), os.path.join(tmp, 'dst'); os.makedirs(src); os.makedirs(dst); page = place(arts); f = lambda d, i: os.path.join(d, '%04d.png' % i)
                say.pool(pool.imap_unordered(write_page, [(f(src, i), [(arts[n], x, y) for n, x, y in q]) for i, q in enumerate(page)]), len(page), .4, .5, 'Pages')
                code, err = ask_ai(exe, cards(exe, say, tmp)[0][0], src, dst, say, lambda: None)
                if code or len(os.listdir(dst)) != len(page): sys.exit('Real-ESRGAN failed: ' + last(code, err))
                bad = sum(say.pool(pool.imap_unordered(read_page, [(f(src, i), f(dst, i), [(at(n), arts[n], x, y) for n, x, y in q]) for i, q in enumerate(page)]), len(page), .8, .99, 'Pass 2')); passes = 2
    with open(os.path.join(a.out, 'Hashes.ini'), 'w') as f: f.write('; Gran Turismo 2 HD course pictures, made by gt2_hdpack.py from your own disc\n; passes=%d\n' % passes)
    print(len(items), 'pictures,', passes, 'pass(es),', bad, 'damaged;', sum(os.path.getsize(at(n)) for n in range(len(items))) // 1024, 'KB')
if __name__ == '__main__': main()
