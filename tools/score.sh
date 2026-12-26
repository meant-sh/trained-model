#!/bin/zsh
# Collect answers from one model on a cases file through the production path,
# then grade them in the VM lab. Usage: score.sh NAME MODEL.gguf CASES.jsonl [collector args]
# Results go to results/NAME, or to $RESULTS_DIR/NAME when RESULTS_DIR is set.
set -e
# ${0:A:h:h} is the folder two levels above this script, with links resolved: the repo root.
JOB=${0:A:h:h}
name=$1; model=$2; cases=$3; shift 3
out=${RESULTS_DIR:-$JOB/results}/$name
mkdir -p $out
python3 $JOB/training/collect.py --cases $cases --out $out/answers.jsonl --model $model "$@" > $out/collect.log 2>&1
tail -1 $out/collect.log
python3 $JOB/lab/run.py --cases $cases --answers $out/answers.jsonl --out $out/results.jsonl 2> $out/lab.log | tee $out/counts.txt
