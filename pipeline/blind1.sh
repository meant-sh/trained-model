#!/bin/zsh
# Score the first blind set. Per-case files go to tests/blind/runs-1.
# This script passes --counts-only to the lab for every side, so that nobody could
# read per-case verdicts while the set was still in use. Most sides were graded again
# later without that option, which is where the published results.jsonl files come
# from. qwen14b-full and trained-v4-none have counts only.
# ${0:A:h:h} is the folder two levels above this script, with links resolved: the repo root.
JOB=${0:A:h:h}
MODELS_DIR=${MODELS_DIR:-$HOME/Models}
S=$JOB/tests/blind; C=$S/blind-1.jsonl; R=${BLIND_RUNS:-$S/runs-1}; mkdir -p $R
Q=$MODELS_DIR/qwen2.5-coder-14b-instruct-q4_k_m.gguf
T=$MODELS_DIR/runs/v4-qwen3.5-4b/model-q4_k_m.gguf
grade() { # name answers
  # ${2:h} is the folder that holds the answers file.
  printf '%s: ' $1
  python3 $JOB/lab/run.py --cases $C --answers $2 --out ${2:h}/results.jsonl --counts-only 2> ${2:h}/lab.log | tee ${2:h}/counts.txt
}
python3 $JOB/context/snapshot.py --cases $C --out $S/snapshot-blind-1.jsonl --level 2 > $R/snapshot.log 2>&1
wc -l < $S/snapshot-blind-1.jsonl
python3 $JOB/context/collect_context.py --cases $C --snapshot $S/snapshot-blind-1.jsonl --model $T --out-dir $R/trained-v4 --levels none full --server-arg=--reasoning --server-arg=off > $R/trained-v4-collect.log 2>&1
grade trained-v4-full $R/trained-v4-full/answers.jsonl
grade trained-v4-none $R/trained-v4-none/answers.jsonl
mkdir -p $R/trained-v4-prod $R/qwen14b-prod $R/fm
python3 $JOB/training/collect.py --cases $C --out $R/trained-v4-prod/answers.jsonl --model $T --server-arg=--reasoning --server-arg=off > $R/trained-v4-prod/collect.log 2>&1
grade trained-v4-prod $R/trained-v4-prod/answers.jsonl
python3 $JOB/training/collect.py --cases $C --out $R/qwen14b-prod/answers.jsonl --model $Q > $R/qwen14b-prod/collect.log 2>&1
grade qwen14b-prod $R/qwen14b-prod/answers.jsonl
python3 $JOB/context/collect_context.py --cases $C --snapshot $S/snapshot-blind-1.jsonl --model $Q --out-dir $R/qwen14b --levels full > $R/qwen14b-collect.log 2>&1
grade qwen14b-full $R/qwen14b-full/answers.jsonl
python3 $JOB/tools/collect_fm.py $C $R/fm/answers.jsonl > $R/fm/collect.log 2>&1
grade fm $R/fm/answers.jsonl
echo DONE
