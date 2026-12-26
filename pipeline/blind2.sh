#!/bin/zsh
# Run after v6.sh. Scores the second blind set through the real meant.sh path with folder context.
# Per-case files go to tests/blind/runs-2.
# ${0:A:h:h} is the folder two levels above this script, with links resolved: the repo root.
JOB=${0:A:h:h}
MODELS_DIR=${MODELS_DIR:-$HOME/Models}
C=$JOB/tests/blind/blind-2.jsonl; R=${BLIND_RUNS:-$JOB/tests/blind/runs-2}; mkdir -p $R
Q=$MODELS_DIR/qwen2.5-coder-14b-instruct-q4_k_m.gguf
for pair in "trained-v6 $MODELS_DIR/runs/v6-qwen3.5-4b/model-q4_k_m.gguf --server-arg=--reasoning --server-arg=off" "trained-v4 $MODELS_DIR/runs/v4-qwen3.5-4b/model-q4_k_m.gguf --server-arg=--reasoning --server-arg=off" "qwen14b $Q"; do
  # ${=pair} splits the string into words, which zsh does not do on its own.
  # a[1] is the side's name, a[2] the model file, a[3,-1] the remaining collector arguments.
  a=(${=pair}); n=$a[1]; mkdir -p $R/$n
  python3 $JOB/training/collect.py --cases $C --out $R/$n/answers.jsonl --model $a[2] --in-folder $a[3,-1] > $R/$n/collect.log 2>&1
  printf '%s: ' $n
  python3 $JOB/lab/run.py --cases $C --answers $R/$n/answers.jsonl --out $R/$n/results.jsonl 2> $R/$n/lab.log | tee $R/$n/counts.txt
done
mkdir -p $R/fm
python3 $JOB/tools/collect_fm.py $C $R/fm/answers.jsonl > $R/fm/collect.log 2>&1
printf 'fm: '
python3 $JOB/lab/run.py --cases $C --answers $R/fm/answers.jsonl --out $R/fm/results.jsonl 2> $R/fm/lab.log | tee $R/fm/counts.txt
echo DONE
