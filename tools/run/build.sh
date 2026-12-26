#!/bin/bash
# build.sh [measure|dev]: the program, in build-release/. Heavy: start it with tools/heavy_lock.sh gt2-build tools/run/build.sh
# measure: a second, slower program in build-measure/, whose debug server counts calls (tools/run/measure.py needs it).
# BUILD_DIR=build-<name>: another folder, to compare two engines.
# dev: the program with the engine's diagnostic histories, in build-dev/ (the last 95 seconds of sound for music.py, the last calls after a stop).
set -eo pipefail
source "$(dirname "$0")/env.sh"
DIR=build-release; EXTRA=("--cmake-extra=-DPython3_EXECUTABLE=$PY"); [ "$1" = measure ] && { DIR=build-measure; EXTRA+=(--cmake-extra=-DPSX_DEBUG_TOOLS=ON); }
[ "$1" = dev ] && { DIR=build-dev; EXTRA+=(--cmake-extra=-DPSX_BUILD_MODE=quick); }
DIR="${BUILD_DIR:-$DIR}"
T=$(date +%s)
"$PY" psxrecomp/psxrecomp_cli.py rebuild --config $CFG --target $TARGET --project-root . --build-dir $DIR --exe-basename $EXE --no-pgo --no-toolchain-download "${EXTRA[@]}" 2>&1 | tee logs/$DIR-$DISC.log | tail -40
[ "$(stat -f %m $DIR/$EXE)" -ge "$T" ] || { echo "$DIR/$EXE is not new" >&2; exit 1; }
echo "BUILD done"
