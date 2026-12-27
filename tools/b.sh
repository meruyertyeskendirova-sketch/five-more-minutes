#!/bin/zsh
# запуск скрипта Blender с коротким выводом: tools/b.sh имя [аргументы]
D="${0:A:h}/../blender/scripts"; n=$1; shift
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python "$D/$n.py" -- "$@" 2>&1 | grep -E "^\[|Error|Traceback|line [0-9]+|WARN" | grep -v "Warning: region" | head -${LINES_MAX:-30}
