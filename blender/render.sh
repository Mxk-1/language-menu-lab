#!/bin/bash
# 在装了 Blender 的远程 Mac 上渲染，低优先级，不读写那台机器上 Blender 的个人设置。
# 用法：BLENDER_HOST=<ssh 别名> render.sh ko [采样数] [图层,图层]
set -eo pipefail
: "${BLENDER_HOST:?请先设置 BLENDER_HOST，填 ~/.ssh/config 里那台机器的别名}"
BLENDER_BIN="${BLENDER_BIN:-~/Applications/Blender.app/Contents/MacOS/Blender}"
cd "$(dirname "$0")"; mkdir -p "out/$1"
ssh -o BatchMode=yes "$BLENDER_HOST" "mkdir -p ~/blender-lab/$1"
scp -q kit.py "$1.py" "$BLENDER_HOST:blender-lab/"
ssh -o BatchMode=yes "$BLENDER_HOST" "cd ~/blender-lab && nice -n 15 $BLENDER_BIN -b --factory-startup --python-exit-code 1 -P $1.py -- ~/blender-lab/$1 ${2:-96} $3 2>&1 | grep -E 'Saved|Error|error|line|Traceback'"
scp -q "$BLENDER_HOST:blender-lab/$1/*.png" "out/$1/"
