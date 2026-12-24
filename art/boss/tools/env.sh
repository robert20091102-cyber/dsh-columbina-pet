# source 這個檔後，python3 就是裝好 Blender 模組的那一個。
T=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); B=$(dirname "$T"); W=${W:-$T/.work}; mkdir -p "$W"
[ -x "$T/.venv/bin/python3" ] || { echo "請先執行 bash $T/setup.sh" >&2; return 1 2>/dev/null || exit 1; }
export T B W PATH="$T/.venv/bin:$PATH" CHARS=${CHARS:-$T/.chars} JOBS=${JOBS:-4}
