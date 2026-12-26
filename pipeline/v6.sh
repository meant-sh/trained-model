#!/bin/zsh
# Sixth data set: the verified fifth set with repairs, plus 800 cases on eight themes from the v4 analysis.
# Retrains Qwen3.5-4B with mixed folder context and scores it on the dev set three ways.
# Needs MEANT_REPO (see the README), the base weights in $MODELS_DIR/hf/Qwen3.5-4B,
# and the Python environment in training/.venv. Set PYTHON to use another one.
# ${0:A:h:h} is the folder two levels above this script, with links resolved: the repo root.
JOB=${0:A:h:h}
MODELS_DIR=${MODELS_DIR:-$HOME/Models}
PYTHON=${PYTHON:-$JOB/training/.venv/bin/python}
cd $JOB
check=(cases/train/t[1-8].jsonl cases/train/{compound,fields,files,rename,pdesign}.jsonl)
python3 lab/run.py --self-check "${check[@]}" --out data/selfcheck-v6.txt > data/selfcheck-v6.log 2>&1
tail -2 data/selfcheck-v6.log
python3 tools/build_v6.py cases
paras=(cases/para/*.jsonl)
python3 tools/make_para_pairs.py data/cases-v6.jsonl data/pairs-v6.jsonl "${paras[@]}"
python3 tools/build_v6.py snapin
python3 context/snapshot.py --cases data/snapshot-input-v6.jsonl --out data/snapshot-v6-new.jsonl --level 2 > data/snapshot-v6.log 2>&1
python3 tools/build_v6.py snapshot
wc -l data/pairs-v6.jsonl data/snapshot-v6.jsonl
cd training
$PYTHON train.py all --pairs $JOB/data/pairs-v6.jsonl --system production --context $JOB/data/snapshot-v6.jsonl --context-share 0.7 --epochs 2 \
  --base $MODELS_DIR/hf/Qwen3.5-4B --out $MODELS_DIR/runs/v6-qwen3.5-4b > $JOB/v6-qwen3.5-4b-train.log 2>&1
M=$MODELS_DIR/runs/v6-qwen3.5-4b/model-q4_k_m.gguf
$JOB/tools/score_context.sh v6-qwen3.5-4b $M --server-arg=--reasoning --server-arg=off
$JOB/tools/score.sh shipped/v6-qwen3.5-4b $M $JOB/dev/dev.jsonl --in-folder --server-arg=--reasoning --server-arg=off
$JOB/tools/score.sh v6-qwen3.5-4b $M $JOB/dev/dev.jsonl --server-arg=--reasoning --server-arg=off
echo DONE
