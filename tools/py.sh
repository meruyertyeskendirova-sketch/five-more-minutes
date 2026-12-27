#!/bin/zsh
# скрипт без сцены: звук, проверки
cd "$(dirname "$0")/.."; S=$1; shift; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python "blender/scripts/$S.py" -- "$@" 2>&1 | grep -E "Error|line |^\[" ; true
