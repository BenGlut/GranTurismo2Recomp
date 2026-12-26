#!/usr/bin/env python3
"""make_overlay_recipe.py [1|2] [--check]: write aot/overlays.json (disc 1) or aot/overlays-disc2.json (disc 2) from the disc in ISO/.
Addresses, sizes and hashes only, no game data. GT2.OVL starts with six {offset, packed size} pairs; each part is a gzip member that the
game unpacks at 0x80010000, one at a time, under the resident code that starts at 0x8005D640 (NOTES.md)."""
import glob, hashlib, json, os, struct, sys, zlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
N = 2 if '2' in sys.argv[1:] else 1
SERIAL, BOOT = {1: ('SCES-02380', 'SCES_023.80'), 2: ('SCES-12380', 'SCES_123.80')}[N]
OUT = f'{ROOT}/aot/overlays{"-disc2" if N == 2 else ""}.json'; LOAD = 0x80010000
disc = open(glob.glob(f'{ROOT}/ISO/disc{N}/*.bin')[0], 'rb'); sha = lambda b: hashlib.sha256(b).hexdigest()
def read(lba, size):
    out = b''
    for i in range((size + 2047) // 2048): disc.seek((lba + i) * 2352 + 24); out += disc.read(2048)
    return out[:size]
root = read(16, 2048)[156:190]; d = read(*struct.unpack_from('<I4xI', root, 2)); files = {}; i = 0
while i < len(d):
    if not d[i]: i = (i // 2048 + 1) * 2048; continue
    e = d[i:i + d[i]]; files[e[33:33 + e[32]].decode('latin1').split(';')[0]] = struct.unpack_from('<I4xI', e, 2); i += d[i]
ovl = read(*files['GT2.OVL']); prepared, extents = [], []
table = [struct.unpack_from('<2I', ovl, 8 * k) for k in range(6)]
for k, (offset, stored) in enumerate(table, 1):
    z = zlib.decompressobj(31); body = z.decompress(ovl[offset:]); used = len(ovl) - offset - len(z.unused_data)
    assert z.eof and used <= stored and LOAD + len(body) <= 0x8005D640, f'part {k}'
    name = f'OVL/PART{k}'
    prepared.append(dict(name=name, method='gzip_member', source=dict(file='GT2.OVL', file_offset=f'0x{offset:X}'), consumed=f'0x{used:X}',
                         source_sha256=sha(ovl[offset:offset + used]), size=f'0x{len(body):X}', sha256=sha(body)))
    code = body[:max(o for o in range(0, len(body) - 3, 4) if body[o:o + 4] == b'\x08\x00\xe0\x03') + 8]      # up to the delay slot of the last jr $ra
    extents.append(dict(file=name, file_offset='0x0', base='0x0', address='0x0', size=f'0x{len(code):X}', sha256=sha(code), load_addr=f'0x{LOAD:08X}',
                        entry_word=dict(file=BOOT, file_offset='0x800', base='0x80010000', address=f'0x{0x800911B4 + 4 * (k - 1):08X}')))     # where the loader jumps
exe = read(*files[BOOT]); word = lambda a: struct.unpack_from('<I', exe, a - 0x80010000 + 0x800)[0]
values = {f'0x{a:08X}': f'0x{word(a):08X}' for a in (0x8005DB64, 0x8005DB68, 0x8005DB94, 0x8005DB9C, 0x8005DBA4)}     # the destination, then the call that unpacks
assert values['0x8005DB64'] == '0x3C058001' and values['0x8005DB68'] == '0x24A50000', values
whole = hashlib.sha256(); disc.seek(0)
while block := disc.read(1 << 22): whole.update(block)
recipe = {
    'schema': 'psxrecomp AOT methods v1', 'game_id': SERIAL,
    '_comment': [
        f'Gran Turismo 2 PAL disc {N} ({SERIAL}). {BOOT} stays resident from 0x8005D640 to 0x800A9000. GT2.OVL holds six code parts, each',
        'a gzip member; the resident loader (0x8005DB18) unpacks one of them at 0x80010000, over the start-up code of the program itself.',
        'Listed up to the end of their code: data follows it. Written by tools/study/make_overlay_recipe.py.'],
    'disc_hashes': {'sha256': whole.hexdigest()},
    'checks': [{'method': 'words', 'file': BOOT, 'file_offset': '0x800', 'base': '0x80010000', 'values': values}],
    'prepared_files': prepared, 'cross_image_call_roots': True,
    'images': [{'method': 'fixed_address_extents', 'allow_missing': True, 'extents': extents}],
    'static_output': f'generated{"-disc2" if N == 2 else ""}/overlays_static.c', 'expected_records': len(extents)}
text = json.dumps(recipe, indent=1) + '\n'
if '--check' in sys.argv:
    same = open(OUT, encoding='utf-8').read() == text; print('recipe: OK' if same else f'recipe: {OUT} differs'); sys.exit(not same)
open(OUT, 'w', encoding='utf-8').write(text); print(OUT, len(extents), 'images')
