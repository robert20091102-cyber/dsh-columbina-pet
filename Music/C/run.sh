#!/bin/sh
# 建三張並檢查：sh run.sh C01 C02 C03
cd "$(dirname "$0")" && python3 build.py "$@" && python3 qa.py "$@"
