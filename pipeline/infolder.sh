#!/bin/zsh
# Run after blind1.sh. Scores the real meant.sh path with folder context on the
# dev set, then on the first blind set (counts only, as in blind1.sh).
# ${0:A:h:h} is the folder two levels above this script, with links resolved: the repo root.
JOB=${0:A:h:h}
MODELS_DIR=${MODELS_DIR:-$HOME/Models}
Q=$MODELS_DIR/qwen2.5-coder-14b-instruct-q4_k_m.gguf
T=$MODELS_DIR/runs/v4-qwen3.5-4b/model-q4_k_m.gguf
$JOB/tools/score.sh shipped/v4-qwen3.5-4b $T $JOB/dev/dev.jsonl --in-folder --server-arg=--reasoning --server-arg=off
$JOB/tools/score.sh shipped/qwen14b $Q $JOB/dev/dev.jsonl --in-folder
C=$JOB/tests/blind/blind-1.jsonl; R=${BLIND_RUNS:-$JOB/tests/blind/runs-1}
for pair in "trained-v4-shipped $T --server-arg=--reasoning --server-arg=off" "qwen14b-shipped $Q"; do
  # ${=pair} splits the string into words, which zsh does not do on its own.
  # a[1] is the side's name, a[2] the model file, a[3,-1] the remaining collector arguments.
  a=(${=pair}); n=$a[1]; mkdir -p $R/$n
  python3 $JOB/training/collect.py --cases $C --out $R/$n/answers.jsonl --model $a[2] --in-folder $a[3,-1] > $R/$n/collect.log 2>&1
  printf '%s: ' $n
  python3 $JOB/lab/run.py --cases $C --answers $R/$n/answers.jsonl --out $R/$n/results.jsonl --counts-only 2> $R/$n/lab.log | tee $R/$n/counts.txt
done
echo DONE
