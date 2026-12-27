#!/bin/zsh
# лист кадров: zsh tools/sh.sh <имя листа> <ширина> <колонок> <кадр1> <кадр2> … (имена без .png из tools/out); «pd_0..15» — диапазон
cd "$(dirname "$0")/.."; O="$PWD/tools/out"; N=$1; W=$2; C=$3; shift 3; A=(); for q in $@; do if [[ $q == *..* ]]; then p=${q%%..*}; e=${q##*..}; s=${p##*[!0-9]}; b=${p%$s}; for i in {$s..$e}; do A+=("$O/$b$i.png"); done; else A+=("$O/$q.png"); fi; done; zsh tools/py.sh sheet "$O/$N.png" $W $C "${A[@]}"
