#!/usr/bin/env python3
"""kit_audit.py <kit.zip>...: fails when a kit holds anything from a disc, a retail BIOS, a saved game or a private path, or misses a file it needs."""
import glob, hashlib, os, re, subprocess, sys, zipfile
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); bad = False
def git(d, *a): return subprocess.run(['git', '-C', d, *a], capture_output=True, text=True).stdout.strip()
def public(name, data):
    """A framework file that is byte for byte the one of the pinned public commit (every submodule on the way must be at its pin)."""
    d = os.path.dirname(os.path.join(W, name))
    if not os.path.isdir(d): return False
    top = root = git(d, 'rev-parse', '--show-toplevel')
    if not root or os.path.realpath(root) == os.path.realpath(W): return False
    blobs = [hashlib.sha1(b'blob %d\0' % len(x) + x).hexdigest() for x in (data, data.replace(b'\r\n', b'\n'))]      # Windows kits hold texts with CRLF
    if git(top, 'rev-parse', 'HEAD:' + os.path.relpath(os.path.join(W, name), top)) not in blobs: return False
    while os.path.realpath(root) != os.path.realpath(W):
        up = git(root, 'rev-parse', '--show-superproject-working-tree')
        if not up or git(up, 'rev-parse', 'HEAD:' + os.path.relpath(root, up)) != git(root, 'rev-parse', 'HEAD'): return False
        root = up
    return True
DATA = re.compile(r'^generated|\.(cue|iso|chd|sbi|mcd|mcr|pst|psxrpl|thumb|STR|XA)$|\(Europe\)|SCES_(023|123)\.80$|(^|/)(GT2\.(OVL|VOL)|MUSIC\.DAT|STREAM\.DAT)$|-texture-replacements/|Hashes\.ini$|mods/state\.toml$|overlay_captures|^saves|^build-release/|^(ISO|logs|remote|work)/|scph\d+|settings\.toml$', re.I)
PRIVATE = re.compile(rb'/Users/(?!runner\b)[A-Za-z]+/|@atome|RecompWorker', re.I)
def on_disc(path):                                     # every file of the disc's top folder up to 80 MB, by content
    import struct
    out = {}
    with open(path, 'rb') as d:
        def read(lba, size):
            b = b''
            for i in range((size + 2047) // 2048): d.seek((lba + i) * 2352 + 24); b += d.read(2048)
            return b[:size]
        root = read(*struct.unpack_from('<I4xI', read(16, 2048), 158)); i = 0
        while i < len(root):
            if not root[i]: i = (i // 2048 + 1) * 2048; continue
            e = root[i:i + root[i]]; i += root[i]; lba, size = struct.unpack_from('<I4xI', e, 2)
            if not e[25] & 2 and 512 < size < 80 << 20: out[hashlib.sha256(read(lba, size)).digest()] = e[33:33 + e[32]].decode('latin1')
    return out
disc = {}
for n in glob.glob(f'{W}/ISO/disc*/*.bin'): disc |= on_disc(n)
if len(sys.argv) < 2: sys.exit(__doc__)
if not disc: sys.exit('FAILED: ISO/ holds no disc, the content cannot be compared')
for z in sys.argv[1:]:
    f = zipfile.ZipFile(z); names = f.namelist(); err = [] if not f.testzip() else ['damaged zip']; win = 'windows' in z
    for i in f.infolist():
        if i.is_dir(): continue
        d = f.read(i); n = i.filename; framework = n.startswith(('psxrecomp/', 'recomp-ui/'))
        if DATA.search(n) and not framework: err.append('name of game data: ' + n)
        if hashlib.sha256(d).digest() in disc: err.append(f'a file of the disc: {n} = {disc[hashlib.sha256(d).digest()]}')
        if (m := PRIVATE.search(d)) and not (framework and public(n, d)): err.append(f'private path in {n}: {m[0]}')
    err += ['missing ' + n for n in (*(n + '.exe' * win for n in ('Gran_Turismo_2_Arcade', 'Gran_Turismo_2_GT_Mode')), 'Gran_Turismo_2_GT_Mode.game.toml', 'codegen_setup_gt_mode.c', 'aot/overlays.json', 'aot/overlays-disc2.json', 'bios/openbios.bin', 'VERSION', 'README.md', 'LICENSE', 'game.toml', 'assets/psxrecomp.png') if n not in names]
    if 'VERSION' in names and f.read('VERSION').decode().split() != open(f'{W}/VERSION').read().split(): err.append('VERSION differs')
    print(f'{os.path.basename(z)}: {len(names)} files, {os.path.getsize(z) / 1e6:.0f} MB, compared with {len(disc)} files of the disc:', 'FAILED' if err else 'OK'); [print('  ', e) for e in err[:30]]
    print('   BIOS files:', [n for n in names if n.startswith('bios/')]); bad |= bool(err)
sys.exit(bad)
