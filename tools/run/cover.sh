#!/bin/bash
# cover.sh <build folder> <case>...: cover.py for each case, a new start each time; a case that fails does not stop the others. Pictures: logs/cover/<case>/.
# Heavy: tools/heavy_lock.sh gt2-cover-route tools/run/cover.sh build-release road:2 rally:1 two:1 lang:2
D="$1"; shift; cd "$(dirname "$0")/../.."; mkdir -p logs/cover; bad=0
for c in "$@"; do n="${c/:/-}"; rm -rf "logs/cover/$n"; tools/run/run.sh "$D" tools/run/cover.py "$c" > "logs/cover-$n.log" 2>&1; r=$?; mv logs/shots "logs/cover/$n"; mkdir -p logs/shots
  echo "== $c exit $r"; grep -E "laps|metres|FAILED|unknown disp|interpreter|sound:|back in" "logs/cover-$n.log" | tail -7 | cut -c1-260; [ $r = 0 ] || bad=1; done
exit $bad
