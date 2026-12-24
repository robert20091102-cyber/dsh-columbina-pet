#!/usr/bin/env bash
# rebuild.sh <場地> [段…]：重建 GLB（不給段名＝該場現有的全部）。例：rebuild.sh 07-ferry C D
. "$(dirname "$0")/env.sh" || exit 1; d=$1; shift
[ $# -gt 0 ] || set -- $(cd "$B/$d" && ls *.glb | sed 's/^[^_]*_//; s/\.glb$//')
printf '%s\n' "$@" | d=$d xargs -P"$JOBS" -I{} bash -c 'L=$W/build_$d-{}.txt; cd "$B/$d"; python3 build.py {} > "$L" 2>&1; rc=$?; grep -hE "^GLB|Error" "$L"; [ $rc = 0 ] || { echo "失敗 $d {}，見 $L"; exit 1; }'
