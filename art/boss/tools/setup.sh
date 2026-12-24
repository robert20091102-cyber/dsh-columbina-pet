#!/usr/bin/env bash
# 一次性安裝：Blender 的 Python 模組、量測與影像套件、預覽圖用的角色模型。需要 Python 3.13 與網路。
# 用法：bash art/boss/tools/setup.sh   （可用 PY=python3.13 指定直譯器）
set -e
T=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); PY=${PY:-python3.13}
"$PY" -c 'import sys; assert sys.version_info[:2] == (3, 13), "bpy 5.3.1 需要 Python 3.13"'
[ -x "$T/.venv/bin/python3" ] || "$PY" -m venv "$T/.venv"
"$T/.venv/bin/pip" install -q bpy==5.3.1 numpy==2.5.5 scipy==1.18.1 pillow==13.0.0 fonttools==4.69.1 brotli==1.2.1
# 角色只用來在預覽圖裡比例與明暗對照，不進任何場地 GLB；抓不到時算圖會改用素色人形
R=https://raw.githubusercontent.com/robert20091102-cyber/dsh-columbina-pet/5466437c128a0b3cb4cb437f6adcdcbcc547ceda/fields/assets/models
mkdir -p "$T/.chars"
for c in bastion guard iris nyx rin vesper worker; do
  [ -s "$T/.chars/char_$c.glb" ] || curl -fsSL --retry 3 -o "$T/.chars/char_$c.glb" "$R/char_$c.glb" || { rm -f "$T/.chars/char_$c.glb"; echo "角色 $c 下載失敗，算圖會用素色人形"; }
done
"$T/.venv/bin/python3" -c 'import bpy, scipy, PIL; print("完成：Blender", bpy.app.version_string)'
