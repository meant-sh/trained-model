#!/bin/zsh
# Seventh data set: the sixth set plus 200 cases that use curl, which run against the lab's local web server.
# Retrains Qwen3.5-4B the same way as round v6. Scoring is in pipeline/blind3.sh.
# Needs MEANT_REPO (see the README), the base weights in $MODELS_DIR/hf/Qwen3.5-4B,
# and the Python environment in training/.venv. Set PYTHON to use another one.
# ${0:A:h:h} is the folder two levels above this script, with links resolved: the repo root.
# Stop at the first step that fails, so that training never starts on half-built data.
set -e
JOB=${0:A:h:h}
MODELS_DIR=${MODELS_DIR:-$HOME/Models}
PYTHON=${PYTHON:-$JOB/training/.venv/bin/python}
cd $JOB
python3 lab/run.py --self-check cases/train/curlget.jsonl cases/train/curlsend.jsonl --out data/selfcheck-v7.txt > data/selfcheck-v7.log 2>&1
tail -2 data/selfcheck-v7.log
python3 tools/build_v7.py cases
paras=(cases/para/*.jsonl)
python3 tools/make_para_pairs.py data/cases-v7.jsonl data/pairs-v7.jsonl "${paras[@]}"
python3 tools/build_v7.py snapin
python3 context/snapshot.py --cases data/snapshot-input-v7.jsonl --out data/snapshot-v7-new.jsonl --level 2 > data/snapshot-v7.log 2>&1
python3 tools/build_v7.py snapshot
wc -l data/pairs-v7.jsonl data/snapshot-v7.jsonl
cd training
# caffeinate -i keeps the Mac from going to sleep while the training runs.
caffeinate -i $PYTHON train.py all --pairs $JOB/data/pairs-v7.jsonl --system production --context $JOB/data/snapshot-v7.jsonl --context-share 0.7 --epochs 2 \
  --base $MODELS_DIR/hf/Qwen3.5-4B --out $MODELS_DIR/runs/v7-qwen3.5-4b > $JOB/v7-qwen3.5-4b-train.log 2>&1
echo DONE
