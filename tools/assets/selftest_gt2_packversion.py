#!/usr/bin/env python3
"""Self-test: the launcher expects the version of the HD pack that the tool makes. When only gt2_hdpack.py is raised, a player's old pictures are kept after an update and nothing says so."""
import os, re, sys
here = os.path.dirname(os.path.abspath(__file__))

def number(path, pattern):
    with open(os.path.join(here, path), encoding='utf-8') as f:
        return re.search(pattern, f.read(), re.M)[1]

tool = number('gt2_hdpack.py', r'^VERSION = (\d+)')
plugin = number(os.path.join('..', '..', 'mods', 'plugins', 'gt2_hd_textures.cpp'), r'kToolVersion = (\d+)')
if tool != plugin:
    print(f'pack version: gt2_hdpack.py makes {tool}, gt2_hd_textures.cpp expects {plugin}')
    sys.exit(1)
print('pack version: OK')
