#!/usr/bin/env python3
"""gt2_survey.py <disc.cue> [out.json]: every file of the disc, the programs and the members of GT2.VOL included: which hold pictures, in which form. Counts only. Python 3, standard library only.
A TIM is counted when its header, palette and picture blocks agree with each other and fit in the video memory. Compressed parts inside a file are opened too."""
import collections, json, struct, sys, zlib
import gt2_vol as g
def tims(b):
    """-> [(offset, kind, x, y, w, h)]. 34 of the maps say twice their size."""
    out = []; o = b.find(b'\x10\0\0\0')
    while o >= 0:
        try:
            kind = struct.unpack_from('<I', b, o + 4)[0]; q = o + 8
            if kind in (0, 1, 2, 3, 8, 9):
                if kind & 8:
                    s, x, y, w, h = struct.unpack_from('<IHHHH', b, q)
                    if s != 12 + 2 * w * h or not w or x + w > 1024 or y + h > 512: raise ValueError
                    q += s
                s, x, y, w, h = struct.unpack_from('<IHHHH', b, q)
                if s in (12 + 2 * w * h, 12 + 2 * w * h + 2, 12 + 4 * w * h) and w and h and x + w <= 1024 and y + h <= 512 and q + 12 + 2 * w * h <= len(b): out.append((o, kind, x, y, w, h)); o = q + 12 + 2 * w * h - 4
        except (struct.error, ValueError): pass
        o = b.find(b'\x10\0\0\0', o + 4)
    return out
def packed(b, start):
    """gzip and GT-ZIP parts inside a file -> their contents"""
    out = []; o = b.find(b'\x1f\x8b\x08', start)
    while o >= 0:
        z = zlib.decompressobj(31)
        try: d = z.decompress(b[o:]); out.append(d); n = len(b) - o - len(z.unused_data)
        except zlib.error: n = 3
        o = b.find(b'\x1f\x8b\x08', o + n)
    o = b.find(g.GTZIP, start)
    while o >= 0: out.append(g.gtzip(b, o)); o = b.find(g.GTZIP, o + 16)
    return out
def walk(disc):
    """the files of the disc itself: {name: (sector, size)}"""
    out = {}; todo = [('', *struct.unpack_from('<I4xI', disc.sectors(16, 2048)[156:190], 2))]
    while todo:
        path, at, size = todo.pop(); d = disc.sectors(at, size); i = 0
        while i < len(d):
            if not d[i]: i = (i // 2048 + 1) * 2048; continue
            e = d[i:i + d[i]]; i += d[i]; name = e[33:33 + e[32]]
            if name in (b'\0', b'\1'): continue
            at, size = struct.unpack_from('<I4xI', e, 2); name = path + name.decode('latin1').split(';')[0]
            if e[25] & 2: todo.append((name + '/', at, size))
            else: out[name] = at, size
    return out
def group(n):
    base = n.rsplit('/', 1)[-1]; return (n.rsplit('/', 1)[0] + '/*' if '/' in n else '') + ('.' + base.split('.', 1)[1] if '.' in base and '/' in n else '' if '/' in n else n)
def main():
    disc = g.Disc(sys.argv[1]); where = {}; rows = collections.OrderedDict(); seen = {}
    def note(name, b, got):
        for o, kind, x, y, w, h in got:
            q = o + 8 + (struct.unpack_from('<I', b, o + 8)[0] if kind & 8 else 0) + 12
            where.setdefault('%08x' % zlib.crc32(b[q:q + 2 * w * h]), name)
    def add(name, b):
        k = zlib.crc32(b), len(b)
        if k not in seen:
            got = tims(b); c = collections.Counter('%d' % t[1] for t in got); note(name, b, got); inner = packed(b, 0)
            for d in inner: got = tims(d); c.update('%d in gz' % t[1] for t in got); note(name, d, got)
            seen[k] = c, len(inner), sum(map(len, inner))
        c, n, size = seen[k]; r = rows.setdefault(group(name), dict(files=0, bytes=0, with_tim=0, tims=collections.Counter(), gz_parts=0, gz_bytes=0, heads=collections.Counter()))
        r['files'] += 1; r['bytes'] += len(b); r['with_tim'] += bool(c); r['tims'].update(c); r['gz_parts'] += n; r['gz_bytes'] += size; r['heads'][b[:4].hex()] += 1
    for n, (at, size) in sorted(walk(disc).items()):
        if n == 'GT2.VOL': continue
        if size > 64 << 20: rows[n] = dict(files=1, bytes=size, with_tim=0, tims={}, gz_parts=0, gz_bytes=0, heads={disc.sectors(at, 4).hex(): 1}, note='too large, only named'); continue
        add('DISC:' + n, disc.sectors(at, size))
    for n in sorted(disc.files): add(n, disc.read(n))
    for n, r in rows.items(): print('%-34s files %5d  %11d bytes  with TIM %5d  %s%s  %s' % (n, r['files'], r['bytes'], r['with_tim'], dict(r['tims']), '  gz parts %d, %d bytes' % (r['gz_parts'], r['gz_bytes']) if r['gz_parts'] else '', collections.Counter(r['heads']).most_common(2)))
    print(sum(r['files'] for r in rows.values()), 'files,', sum(r['with_tim'] for r in rows.values()), 'with TIM pictures')
    if len(sys.argv) > 2: json.dump(dict(groups=rows, where=where), open(sys.argv[2], 'w'))
if __name__ == '__main__': main()
