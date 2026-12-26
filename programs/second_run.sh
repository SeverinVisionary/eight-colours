#!/bin/bash
# Refutes needed formulas again and checks every proof.  Needs Linux, git, a C++ compiler, make, python3 (3.11 or newer).
#   second_run.sh setup                builds cadical 3.1.1 and the checker, recomputes the lists, tests the whole route on known answers
#   second_run.sh some                 a few formulas of every kind, some minutes
#   second_run.sh part K [seconds]     part K (main, 0, 1, ..., 7) of the 12,184 formulas; can be called again until the part is complete; all parts: 36 processor hours
set -e; cd "$(dirname "$0")"; B=${BUILD:-$PWD/build}; mkdir -p "$B" results; export CADICAL=$B/cadical/build/cadical OWN_LRAT=$B/own_lrat WORK=$B/work PYTHONDONTWRITEBYTECODE=1
python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))' || { echo "python3 is older than 3.11"; exit 1; }
[ "$(uname)" = Linux ] || { echo "this script needs Linux: elsewhere the solver does not write its proof into a pipe"; exit 1; }
case $1 in
setup)
  [ -d "$B/cadical" ] || git clone -q https://github.com/arminbiere/cadical "$B/cadical"
  (cd "$B/cadical" && git checkout -q 601d873c26b9061c6f35a5a39d59a18ed175010e && ./configure > /dev/null && make -j4 > "$B/make.log" 2>&1)
  g++ -O2 -o "$OWN_LRAT" repeat/own_lrat.cpp; python3 repeat/own_lists.py | tail -1; python3 repeat/make_parts.py > /dev/null; python3 repeat/gate.py;;
some) printf '%s\n' sqs_int1 sqs_int3 A_A4_b29 caseII_0 caseII_539 s28_0 cube_825 > "$B/some.txt"; python3 repeat/run_full.py "$B/some.txt" results/some.jsonl 500;;
part) python3 repeat/run_full.py repeat/parts/part_$2.txt results/part_$2.jsonl ${3:-520};;
*) echo "usage: second_run.sh setup | some | part K [seconds]"; exit 1;;
esac
