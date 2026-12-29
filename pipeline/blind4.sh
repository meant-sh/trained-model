#!/bin/zsh
# Run after v9.sh. Scores the fourth general blind set and the second curl blind set through the real meant.sh path.
# Round v6 and round v9 half are asked from inside each case's folder, and fm from an empty folder, as shipped.
# Per-case files go to tests/blind/runs-4 and tests/blind/runs-curl-2.
# Set MEANT_REPO to one meant.sh checkout for every side, because the cookbook in it changes the answers.
# ${0:A:h:h} is the folder two levels above this script, with links resolved: the repo root.
JOB=${0:A:h:h}
MODELS_DIR=${MODELS_DIR:-$HOME/Models}
for set in "blind-curl-2 runs-curl-2" "blind-4 runs-4"; do
  # ${=set} splits the string into words, which zsh does not do on its own.
  s=(${=set}); C=$JOB/tests/blind/$s[1].jsonl; R=$JOB/tests/blind/$s[2]
  for round in v6 v9half; do
    n=trained-$round; mkdir -p $R/$n
    python3 $JOB/training/collect.py --cases $C --out $R/$n/answers.jsonl --model $MODELS_DIR/runs/$round-qwen3.5-4b/model-q4_k_m.gguf \
      --in-folder --server-arg=--reasoning --server-arg=off > $R/$n/collect.log 2>&1
    printf '%s %s: ' $s[1] $n
    python3 $JOB/lab/run.py --cases $C --answers $R/$n/answers.jsonl --out $R/$n/results.jsonl 2> $R/$n/lab.log | tee $R/$n/counts.txt
  done
  mkdir -p $R/fm
  python3 $JOB/tools/collect_fm.py $C $R/fm/answers.jsonl > $R/fm/collect.log 2>&1
  printf '%s fm: ' $s[1]
  python3 $JOB/lab/run.py --cases $C --answers $R/fm/answers.jsonl --out $R/fm/results.jsonl 2> $R/fm/lab.log | tee $R/fm/counts.txt
done
echo DONE
