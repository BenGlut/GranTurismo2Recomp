#!/bin/bash
# player.sh <kit.zip> <new folder> <setup|update|play|soak|hdlook|hd|hdstop|hdcancel>: what a new player does with the kit, in a hidden window and silent. DISC=1 (default) or 2.
# Heavy: tools/heavy_lock.sh gt2-player ...; soak measures speed and sound: start it through the shared alone.sh.
#  setup  unzip (DISC=2: into the folder where disc 1 is already installed, or a new one), open the program, click Generate & rebuild (at SETUP_CLICK="x,y";
#         "none" = only a picture of the window), wait until the built game opens by itself
#  update unzip a newer kit over a folder where the game is built, open the program: it must say why and ask for Generate & rebuild; click (UPDATE_CLICK), wait for the new game, open again
#  play   open the built program, press PLAY, then disc 1: one Arcade race; disc 2: tools/run/gt1.py (car, licence, race, save), then a second start and load
#  soak   disc 1: PLAY, then SOAK_MIN (30) minutes of races at normal speed
#  hdlook the page MODS of the launcher with "HD Textures (from your disc)" chosen: a picture (hdlook2.png) to read its text and the place of its switch, HD_CLICK="x,y" (65,586 on 2026-12-27)
#  hd     click that switch as a player does, wait for the pack, PLAY at once in the same launcher (past 4096 files under mods/ the engine refused it before 309fed69), and one race at 4x: what the game took from the pack;
#         HD_AGAIN=1: then close, open again and PLAY a second time
#  hdstop as hd, but the program is closed HDSTOP seconds (600) after the click; start hd after it: the AI continues where it was
#  hdcancel as hd, but the button Cancel (CANCEL_CLICK="x,y", 402,506 in a window of 1100x880) is pressed HDSTOP seconds after the click: no program may stay, and no pack; says where the switch is; start hd after it
# logs/shots is emptied first, as run.sh does: a picture left by an earlier run would be copied into this one's results and read as its own.
# The new folder goes under remote/, which git and shared/remote.sh leave alone. KIT_PATH: the PATH of a computer whose build tools a login shell does not see.
source "$(dirname "$0")/env.sh"; PORT="${GT_PORT:=4376}"; export GT_PORT; Z="$1"; K="$2"; L="$W/logs/player$DISC"; rm -rf logs/shots; mkdir -p "$L" logs/shots; CUE="$W/$CUE"; B="$K/build-release"; : "${SETUP_CLICK:=374,783}"; [ "$SETUP_CLICK" = none ] && SETUP_CLICK=""
export SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy PSX_VSYNC=0 LNG_FORCE_USABLE_BOUNDS="${LNG_FORCE_USABLE_BOUNDS:-1920x1080}"     # the launcher makes its window smaller on a small or upright screen: the places to click would move
R=""; trap '[ -n "$R" ] && kill $R 2>/dev/null' EXIT
# the option --hidden-window would skip the launcher and every click with it, without a word (rule C57): the variable PSX_HIDDEN_WINDOW hides the window and keeps the launcher
pressed() { grep -q "\[dbg\] script" "$1" 2>/dev/null && grep -q "\[dbg\] Play requested through the normal button action" "$1"; }
port() { lsof -nP -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1; }
game() { # <name> <script> [arguments]: PLAY in the window, the script, then stop the game
  local n="$1"; shift; port && { echo "port $PORT is in use"; exit 1; }
  ( cd "$B" && PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:60;shot:$L/$n.png;play" exec env PSX_HIDDEN_WINDOW=1 ./$EXE --debug-port $PORT --disc "$CUE" ) > "$L/$n.log" 2>&1 & R=$!
  for _ in $(seq 120); do pressed "$L/$n.log" && port && break; kill -0 $R 2>/dev/null || break; sleep 0.5; done
  pressed "$L/$n.log" || { echo "FAILED: $n: PLAY was not pressed in the launcher"; tail -5 "$L/$n.log" | cut -c1-300; exit 1; }
  uptime; "$PY" "$@"; local c=$?; uptime; kill $R 2>/dev/null; wait $R 2>/dev/null; R=""; rm -rf "$L/$n-shots"; cp -R logs/shots "$L/$n-shots"; echo "$n: exit $c"
  [ $c = 0 ] || { grep -v 'overflow dropped' "$L/$n.log" | tail -5 | cut -c1-300; exit 1; }
}
case "$3" in
update) Z="$(cd "$(dirname "$Z")" && pwd)/$(basename "$Z")"; unzip -qo "$Z" -d "$K" || exit 1; K="$(cd "$K" && pwd)"; cd "$K" || exit 1; T=$(date +%s); old=$(cat build-release/psx_game_version.txt); echo "VERSION $(cat VERSION), built $old"
  # the note of the update is one line shorter than the usual text, the button moves up: UPDATE_CLICK; "none" = only a picture
  S="wait:120;shot:$L/update1.png"; [ "${UPDATE_CLICK:=374,765}" = none ] && S="$S;quit" || S="$S;click:$UPDATE_CLICK;wait:600;shot:$L/update2.png;wait:54000"
  run() { env -i LNG_FORCE_USABLE_BOUNDS="$LNG_FORCE_USABLE_BOUNDS" KIT_PATH="$KIT_PATH" PSX_VSYNC=0 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" LNG_TEST_HIDDEN=1 LNG_SCRIPT="$1" CUE="$CUE" EXE="$EXE" zsh -lc 'export PATH="${KIT_PATH:-$PATH}"; exec ./$EXE --disc "$CUE"'; }
  run "$S" > "$L/update.log" 2>&1 & R=$!
  [ "$UPDATE_CLICK" = none ] && { wait $R; R=""; grep "codegen_setup" "$L/update.log"; exit 0; }
  for i in $(seq 240); do sleep 5; grep -q "game config .*build-release" "$L/update.log" && break; kill -0 $R 2>/dev/null || break; [ $i = 36 ] && [ -z "$(find build-release generated* -newer VERSION -name '*.o' -print -quit 2>/dev/null)$(find . -maxdepth 3 -name '*_dispatch.c' -newermt "@$T" -print -quit 2>/dev/null)" ] && { echo "nothing is being built after 3 minutes: see $L/update2.png"; break; }; done; sleep 10
  grep "codegen_setup" "$L/update.log"; grep -q "game config .*build-release" "$L/update.log" || { echo "FAILED: the game's window did not open"; tail -8 "$L/update.log" | cut -c1-300; exit 1; }
  echo "updated in $(( $(date +%s) - T )) s, built now $(cat build-release/psx_game_version.txt)"; ls -la build-release/$EXE; pkill -f "$K/build-release/"; wait $R 2>/dev/null; R=""; sleep 2
  run "wait:120;shot:$L/update3.png;quit" > "$L/update-again.log" 2>&1; grep "codegen_setup" "$L/update-again.log" && { echo "FAILED: it asks again"; exit 1; }; grep -q "game config .*build-release" "$L/update-again.log" && echo "second start: straight to the game" || { echo "FAILED: second start"; exit 1; };;
setup) Z="$(cd "$(dirname "$Z")" && pwd)/$(basename "$Z")"; [ "$DISC" = 1 ] && [ -e "$K" ] && { echo "$K exists"; exit 2; }
  [ -e "$K" ] || { mkdir -p "$K" && unzip -q "$Z" -d "$K" || exit 1; }; K="$(cd "$K" && pwd)"; echo "zip $(shasum -a 256 "$Z" | cut -c1-16)"; cd "$K" || exit 1; echo "VERSION $(cat VERSION)"; T=$(date +%s)
  S="wait:120;shot:$L/setup1.png"; [ -n "$SETUP_CLICK" ] && S="$S;click:$SETUP_CLICK;wait:600;shot:$L/setup2.png;wait:54000" || S="$S;quit"
  env -i LNG_FORCE_USABLE_BOUNDS="$LNG_FORCE_USABLE_BOUNDS" KIT_PATH="$KIT_PATH" PSX_VSYNC=0 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" LNG_TEST_HIDDEN=1 LNG_SCRIPT="$S" CUE="$CUE" EXE="$EXE" zsh -lc 'export PATH="${KIT_PATH:-$PATH}"; echo "python3: $(python3 --version)"; exec ./$EXE --disc "$CUE"' > "$L/setup.log" 2>&1 & R=$!
  [ -z "$SETUP_CLICK" ] && { wait $R; R=""; tail -3 "$L/setup.log" | cut -c1-200; exit 0; }
  for i in $(seq 240); do sleep 5; grep -q "game config .*build-release" "$L/setup.log" && break; kill -0 $R 2>/dev/null || break; [ $i = 36 ] && [ ! -d build-release ] && { echo "nothing is being built after 3 minutes: see $L/setup2.png"; break; }; done; sleep 10
  grep -q "game config .*build-release" "$L/setup.log" && echo "built, and the game's window opened by itself: $(( $(date +%s) - T )) s" || { echo "FAILED: the game's window did not open"; tail -8 "$L/setup.log" | cut -c1-300; exit 1; }
  head -1 "$L/setup.log"; ls -la build-release/$EXE; du -sh .; pkill -f "$K/build-release/";;
play) if [ "$DISC" = 1 ]; then game race tools/run/race1.py; else game gt tools/run/gt1.py; game load tools/run/gt1.py load; fi; find "$K" -name "card1.mcd" -exec ls -la {} \;;;
soak) game soak tools/run/soak.py "${SOAK_MIN:-30}";;
hdlook) ( cd "$B" && LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:120;view:mods;wait:60;shot:$L/hdlook1.png;mod-select:${HD_MOD:-4};wait:60;shot:$L/hdlook2.png;quit" ./$EXE --disc "$CUE" > "$L/hdlook.log" 2>&1 ); echo "exit $?"; ls -la "$L"/hdlook*.png;;
hd|hdstop|hdcancel) P="$B/mods/texture-packs/SCES-02380-dualpass"; : "${HD_CLICK:=65,586}"; T=$(date +%s)
  on() { grep -A3 'gt2.hd-textures' "$B/mods/state.toml" 2>/dev/null | grep -q 'enabled = true'; }
  say() { echo "$1: $(cat "$P/status.txt" 2>/dev/null || echo no pack), AI pages kept: $(ls "$P"/tools/unfinished/*/ 2>/dev/null | grep -c png)"; }; say before
  S="wait:120;view:mods;wait:60;"; on || S="${S}click:$HD_CLICK;"; [ "$3" = hdstop ] && E="wait:$(( ${HDSTOP:-600} * 60 ));shot:$L/hdstop.png;quit" || E="wait:900;shot:$L/hd1.png;wait-ready;wait:60;shot:$L/hd2.png;play"
  [ "$3" = hdcancel ] && E="wait:$(( ${HDSTOP:-600} * 60 ));shot:$L/hdcancel1.png;click:${CANCEL_CLICK:-402,506};wait:600;shot:$L/hdcancel2.png;quit"
  if [ "$3" = hd ]; then
    port && { echo "port $PORT is in use"; exit 1; }; export IR="${IR:-4x}" PSX_X_INPUT_INJECT_FULL=1; export PSX_INTERNAL_RESOLUTION="$IR"
    ( cd "$B" && PSX_DEBUG_SERVER=1 LNG_TEST_HIDDEN=1 LNG_SCRIPT="$S$E" exec env PSX_HIDDEN_WINDOW=1 ./$EXE --debug-port $PORT --disc "$CUE" ) > "$L/hd.log" 2>&1 & R=$!
    for _ in $(seq "${HD_WAIT:-2400}"); do pressed "$L/hd.log" && port && break; kill -0 $R 2>/dev/null || break; sleep 1; done; echo "from the click to the game: $(( $(date +%s) - T )) s"; say after; echo "files under mods: $(find "$B/mods" | wc -l)"
    pressed "$L/hd.log" && port || { echo "FAILED: PLAY after the pack did not start the game"; tail -5 "$L/hd.log" | cut -c1-300; exit 1; }
    GAME_HD=1 "$PY" tools/run/hdcars.py 0 day; c=$?; kill $R; wait $R 2>/dev/null; R=""; rm -rf "$L/hdplay-shots"; cp -R logs/shots "$L/hdplay-shots"; echo "race in the same launcher: exit $c"; [ $c = 0 ] || exit 1
  else ( cd "$B" && LNG_TEST_HIDDEN=1 LNG_SCRIPT="$S$E" ./$EXE --disc "$CUE" > "$L/$3.log" 2>&1 ); fi; echo "launcher: exit $?, $(( $(date +%s) - T )) s"; grep -i "hdpack\|prepar" "$L/$3.log" | tail -4 | cut -c1-250; on && echo "the switch is on" || echo "the switch is off"; say after
  [ "$3" = hdstop ] && exit 0
  [ "$3" = hdcancel ] && { n=$(pgrep -f "gt2_hdpack.py|realesrgan.*$(cd "$K" && pwd)" | wc -l); echo "programs still running: $n"; [ $n = 0 ] && [ ! -f "$P/Hashes.ini" ] && exit 0; echo "FAILED: Cancel left a program or a pack"; exit 1; }
  on && [ -f "$P/status.txt" ] || { echo "FAILED: no pack was made by the click"; exit 1; }; echo "$(ls "$P/gt2-texture-replacements" | wc -l) files, $(du -sh "$P" | cut -f1)"
  [ "${HD_AGAIN:-}" = 1 ] || exit 0; GAME_HD=1 game hdrace tools/run/hdcars.py 0 day; grep -i "preloaded" "$L/hdrace.log" | cut -c1-200;;
*) sed -n 2,13p "$0"; exit 2;;
esac
