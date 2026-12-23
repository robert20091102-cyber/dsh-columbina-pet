#!/bin/sh
# 需要：Python 3.11+、ffmpeg、fluidsynth、musescore-general-soundfont-lossless（Debian／Ubuntu 套件）
#   apt-get install -y ffmpeg fluidsynth musescore-general-soundfont-lossless && pip install -r requirements.txt
cd "$(dirname "$0")" || exit 1
seq 1 8 | sed 's/^/T0/' | xargs -P "${JOBS:-4}" -I{} python3 build.py {} all && python3 transitions.py && python3 verify.py
