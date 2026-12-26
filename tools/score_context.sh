#!/bin/zsh
# Collect answers with and without folder context (the same prompt path for both),
# then grade each in the VM lab. Usage: score_context.sh NAME MODEL.gguf [collector args]
# Results go to results/context/NAME-none and NAME-full, or under $RESULTS_DIR when it is set.
# ${0:A:h:h} is the folder two levels above this script, with links resolved: the repo root.
JOB=${0:A:h:h}
name=$1; model=$2; shift 2
R=${RESULTS_DIR:-$JOB/results}/context
mkdir -p $R
python3 $JOB/context/collect_context.py --cases $JOB/dev/dev.jsonl --snapshot $JOB/results/context/snapshot-dev.jsonl \
  --model $model --out-dir $R/$name --levels none full "$@" > $R/$name-collect.log 2>&1
for level in none full; do
  out=$R/$name-$level
  printf '%s %s: ' $name $level
  python3 $JOB/lab/run.py --cases $JOB/dev/dev.jsonl --answers $out/answers.jsonl --out $out/results.jsonl 2> $out/lab.log | tee $out/counts.txt
done
