#!/usr/bin/env bash
# pack.sh <場地>：正式 PNG 轉 JPG、做 640×360 對照，並依 about.md 內的位移參數重產 README.md。
. "$(dirname "$0")/env.sh" || exit 1; cd "$B/$1" || exit 1; python3 ../lib/pack.py . || exit 1
o=$(grep -oE -- '--off "[^"]*"' about.md | head -1 | sed 's/^--off "//; s/"$//'); [ -n "$o" ] || { echo "about.md 找不到 --off，README 沒有重產"; exit 1; }
python3 ../lib/report.py . --off "$o" && echo "完成 $1"
