#!/bin/bash
# sound_job.sh <built folder> [minutes]: disc 1: does a real sound device keep up with the game? In silence: volume 0 in settings.toml, proved first on the
# test device. It measures sound: start it alone (the shared alone.sh on this Mac).
cd "$(dirname "$0")/../.."; B="$1"; T="$B/settings.toml"; [ -e "$T" ] && cp "$T" "$T.keep"; trap 'rm -f "$T"; [ -e "$T.keep" ] && mv "$T.keep" "$T"' EXIT; printf '[audio]\nvolume = 0\n' > "$T"; export QUIET=1
echo "== test device"; tools/run/run.sh "$B" tools/run/menus.py | grep -v audiodiag > logs/sound-job.txt; grep "sound" logs/sound-job.txt | cut -c1-200
grep -q "('host', 0," logs/sound-job.txt || { echo "the sound is not silent, or nothing was measured: stop"; exit 1; }
echo "== real device"; GAME_AUDIO=coreaudio tools/run/run.sh "$B" tools/run/soak.py "${2:-10}" | grep -v "audiodiag\|wanted" | cut -c1-200; R=${PIPESTATUS[0]}
grep -i 'audio\|sdl' logs/game.log | grep -v 'overflow\|audiodiag' | head -5 | cut -c1-200; exit $R
