#!/usr/bin/env python3
"""music.py: disc 1, in the Arcade race: 6 s of what each stage of the sound gives (logs/sound/tap*.wav: 0 the sound chip's output, 1 the music from the disc,
2 to the speakers, 3 the 24 voices), and the place on the disc. For music_check.py. Start it through run.sh with PSX_X_DEBUG_PAUSE=1."""
import json
from steps import *
from scene import scene
import pilot
D = f'{W}/logs/sound'; os.makedirs(D, exist_ok=True); N = 6 * 44100
reach('title', lambda: scene() == 'title', keys='START CROSS'); reach('arcademenu', lambda: scene() == 'arcademenu', keys='CROSS')
reach('race', lambda: scene() == 'race' and pilot.placed(), keys='CROSS', limit=200); put(1, 'CROSS'); frames(1200); put(1); print(call('pause'))
st = call('spu_status'); cd = call('cdrom_state'); json.dump(dict(spu=st, cd=cd), open(f'{D}/state.json', 'w'))
def tap(t, start, n): return call('audio_wav', tap=t, path=f'{D}/tap{t}.wav', start=str(start), count=str(n))
for t in range(4): print(t, tap(t, tap(t, 0, 1)['tap_total'] - N, N))
print({k: st[k] for k in ('main_l', 'main_r', 'cd_l', 'cd_r')}, cd['last_sector'], 'file', cd['filter_file'], 'channel', cd['filter_channel'])
