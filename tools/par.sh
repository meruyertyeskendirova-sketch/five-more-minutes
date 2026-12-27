#!/bin/zsh
# несколько проверок сразу: zsh tools/par.sh <сек> a b c  (скрипты из папки SP) — сначала сверка модулей
cd "$(dirname "$0")/.."; SP=${SP:-tools/out}; T=$1; shift; python3 tools/chk.py | tail -5 > $SP/chk.log; if ! grep -q "ошибок 0" $SP/chk.log; then cat $SP/chk.log; exit 1; fi
P=(); for n in $@; do python3 tools/hl.py $SP/$n.js --url "${GURL:-/?dev#ch2}" --time $T > $SP/$n.log 2>&1 & P+=($!); done; for p in $P; do wait $p; done; for n in $@; do echo "== $n"; tail -${LN:-8} $SP/$n.log | cut -c1-${CW:-900}; done
