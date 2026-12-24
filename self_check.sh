#!/bin/sh
# Regenerates the synthetic cases, runs the case suite, the draft gate, the mutation check and the baseline comparison.
cd "$(dirname "$0")" || exit 2
echo "self_check start $(date '+%F %T %Z')"
python3 make_cases.py; m=$?; echo "make_cases exit=$m"
python3 run_cases.py; a=$?; echo "run_cases exit=$a"
python3 run_drafts.py; b=$?; echo "run_drafts exit=$b"
python3 mutation_check.py; c=$?; echo "mutation_check exit=$c"
python3 baseline_compare.py; d=$?; echo "baseline_compare exit=$d"
if [ $m -eq 0 ] && [ $a -eq 0 ] && [ $b -eq 0 ] && [ $c -eq 0 ] && [ $d -eq 0 ]; then echo "self_check PASS"; rc=0; else echo "self_check FAIL"; rc=1; fi
echo "self_check end $(date '+%F %T %Z') exit=$rc"
exit $rc
