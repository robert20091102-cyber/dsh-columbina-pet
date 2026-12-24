#!/usr/bin/env bash
# verify.sh <場地> [段…]：重新匯入 GLB 量測，寫 src/verify_*.json 並印出重點。例：verify.sh 07-ferry C
. "$(dirname "$0")/env.sh" || exit 1; d=$1; shift
[ $# -gt 0 ] || set -- $(cd "$B/$d" && for s in Room A B B2 C D Link1 Link2 Elbow1 Elbow2; do ls *_$s.glb >/dev/null 2>&1 && echo $s; done)
printf '%s\n' "$@" | d=$d xargs -P"$JOBS" -I{} bash -c 'cd "$B/$d"; python3 ../lib/verify.py . {} > "$W/verify_$d-{}.txt" 2>&1 || echo "失敗 $d {}，見 $W/verify_$d-{}.txt"'; rc=$?
for s in "$@"; do grep -E "=====|三角|接口|可達|坡度|淨高|背面|重疊|符合|多餘|上空|貫通|MiB|Error|範圍" "$W/verify_$d-$s.txt" | cut -c1-400; done; exit $rc
