#!/bin/zsh
# Round v8: continues round v6's adapter on the curl pairs mixed with a sample of the pairs it already saw.
# It does not start again from the base model, which is what round v7 did.
# Needs round v6's adapter in $MODELS_DIR/runs/v6-qwen3.5-4b/adapters, data/pairs-v7.jsonl and
# data/snapshot-v7.jsonl from pipeline/v7.sh, MEANT_REPO (see the README), and the base weights.
# It also builds a model from the adapter as it was after the first of the two passes (round v8 half).
# Stop at the first step that fails.
set -e
# ${0:A:h:h} is the folder two levels above this script, with links resolved: the repo root.
JOB=${0:A:h:h}
MODELS_DIR=${MODELS_DIR:-$HOME/Models}
PYTHON=${PYTHON:-$JOB/training/.venv/bin/python}
BASE=$MODELS_DIR/hf/Qwen3.5-4B
OUT=$MODELS_DIR/runs/v8-qwen3.5-4b
HALF=$MODELS_DIR/runs/v8half-qwen3.5-4b
cd $JOB
python3 tools/build_v8.py
cd training
$PYTHON train.py prepare --pairs $JOB/data/pairs-v8.jsonl --system production --context $JOB/data/snapshot-v7.jsonl --context-share 0.7 \
  --base $BASE --out $OUT > $JOB/v8-qwen3.5-4b-train.log 2>&1
# 2,400 rows in batches of 4 is 600 steps a pass. caffeinate -i keeps the Mac from going to sleep.
caffeinate -i $PYTHON train.py train --resume-adapter $MODELS_DIR/runs/v6-qwen3.5-4b/adapters/adapters.safetensors \
  --epochs 2 --learning-rate 3e-5 --save-every 600 --base $BASE --out $OUT >> $JOB/v8-qwen3.5-4b-train.log 2>&1
for step in fuse gguf quantize; do
  $PYTHON train.py $step --base $BASE --out $OUT >> $JOB/v8-qwen3.5-4b-train.log 2>&1
done
mkdir -p $HALF/adapters
cp $OUT/adapters/adapter_config.json $HALF/adapters/
cp $OUT/adapters/0000600_adapters.safetensors $HALF/adapters/adapters.safetensors
for step in fuse gguf quantize; do
  $PYTHON train.py $step --base $BASE --out $HALF >> $JOB/v8-qwen3.5-4b-train.log 2>&1
done
echo DONE
