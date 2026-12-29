#!/bin/zsh
# Round v9: round v8 again with the cases of cases/train/curlout.jsonl added, about where curl's output goes.
# Like round v8 it continues round v6's adapter and also builds a model from the adapter after the first pass.
# Needs the same things as pipeline/v8.sh, and cases/para/curlout.jsonl.
# Stop at the first step that fails.
set -e
# ${0:A:h:h} is the folder two levels above this script, with links resolved: the repo root.
JOB=${0:A:h:h}
MODELS_DIR=${MODELS_DIR:-$HOME/Models}
PYTHON=${PYTHON:-$JOB/training/.venv/bin/python}
BASE=$MODELS_DIR/hf/Qwen3.5-4B
OUT=$MODELS_DIR/runs/v9-qwen3.5-4b
HALF=$MODELS_DIR/runs/v9half-qwen3.5-4b
LOG=$JOB/v9-qwen3.5-4b-train.log
cd $JOB
python3 lab/run.py --self-check cases/train/curlout.jsonl --out data/selfcheck-v9.txt > data/selfcheck-v9.log 2>&1
tail -2 data/selfcheck-v9.log
python3 tools/build_v9.py pairs
python3 tools/build_v9.py snapin
python3 context/snapshot.py --cases data/snapshot-input-v9.jsonl --out data/snapshot-v9-new.jsonl --level 2 > data/snapshot-v9.log 2>&1
python3 tools/build_v9.py snapshot
# One pass is a quarter of the rows, in batches of 4.
PASS=$(( $(wc -l < data/pairs-v9.jsonl) / 4 ))
cd training
$PYTHON train.py prepare --pairs $JOB/data/pairs-v9.jsonl --system production --context $JOB/data/snapshot-v9.jsonl --context-share 0.7 \
  --base $BASE --out $OUT > $LOG 2>&1
# caffeinate -i keeps the Mac from going to sleep while the training runs.
caffeinate -i $PYTHON train.py train --resume-adapter $MODELS_DIR/runs/v6-qwen3.5-4b/adapters/adapters.safetensors \
  --iters $(( PASS * 2 )) --learning-rate 3e-5 --save-every $PASS --base $BASE --out $OUT >> $LOG 2>&1
for step in fuse gguf quantize; do
  $PYTHON train.py $step --base $BASE --out $OUT >> $LOG 2>&1
done
mkdir -p $HALF/adapters
cp $OUT/adapters/adapter_config.json $HALF/adapters/
# ${(l:7::0:)PASS} pads the step count with zeros to 7 digits, which is how mlx-lm names the adapter it keeps.
cp $OUT/adapters/${(l:7::0:)PASS}_adapters.safetensors $HALF/adapters/adapters.safetensors
for step in fuse gguf quantize; do
  $PYTHON train.py $step --base $BASE --out $HALF >> $LOG 2>&1
done
echo DONE
