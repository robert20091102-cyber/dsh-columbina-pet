#!/usr/bin/env bash
# render.sh <場地> <段|all> [視角…]：試看小圖，輸出到 tools/.work/<場地>/。
# FINAL=1 改成正式尺寸並輸出到該場 preview/（PNG，之後跑 pack.sh）。段：Room Sim A B B2 C D Whole WholeB2。
. "$(dirname "$0")/env.sh" || exit 1; d=$1 q=$2; shift 2
if [ -n "$FINAL" ]; then export SCALE=${SCALE:-.8} SPP=${SPP:-16} OUT=$B/$d/preview; else export SCALE=${SCALE:-.45} SPP=${SPP:-8} OUT=$W/$d; fi; mkdir -p "$OUT"
one() { cd "$B/$d"; L=$W/render_$d-$1.txt; python3 render.py "$@" > "$L" 2>&1; rc=$?; grep -h SKIP "$L"; [ $rc = 0 ] && echo "完成 $d $1" || { echo "失敗 $d $1，見 $L"; return 1; }; }
export d; export -f one
if [ "$q" = all ]; then [ "$d" = 13-siege ] && { echo "13-siege 沒有 all，請看該夾 render.py 的段名"; exit 1; }
  S='A B B2 C D'; ls "$B/$d"/*_Room.glb >/dev/null 2>&1 && S="Room Sim $S Whole WholeB2"; printf '%s\n' $S | xargs -P"$JOBS" -I{} bash -c 'one {}'
else one "$q" "$@"; fi
