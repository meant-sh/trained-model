#!/bin/zsh
# Round v10: does it help to train the model on excerpts of a tool's manual page?
# Two models continue the adapter of version 2 (round v9, first pass) on new cases about Homebrew tools:
#   control    sees each new pair twice, with no manual excerpt
#   candidate  sees each new pair once without and once with the excerpt tools/manual_excerpt.py picks
# Each is also built from the adapter after the first pass, as in rounds v8 and v9.
#
# Usage: v10.sh data                  builds the pairs of both models (about 20 minutes)
#        v10.sh train control         trains the control (about 5 hours)
#        v10.sh train candidate       trains the candidate (about 7 hours)
#        v10.sh build control         builds the control's two gguf files (needs 16 GB of free disk while it runs)
#        v10.sh build candidate       the same for the candidate
#
# Needs the lab's tools base (python3 lab/run.py --prepare-tools-base), the manual pages
# (python3 tools/copy_manuals.py), cases/train/brew*.jsonl and, before the "pairs" step of
# "data", their rewordings in cases/para/. Set MEANT_REPO to the meant.sh checkout to use.
# Stop at the first step that fails.
set -e
# ${0:A:h:h} is the folder two levels above this script, with links resolved: the repo root.
JOB=${0:A:h:h}
MODELS_DIR=${MODELS_DIR:-$HOME/Models}
PYTHON=${PYTHON:-$JOB/training/.venv/bin/python}
export MEANT_REPO
BASE=$MODELS_DIR/hf/Qwen3.5-4B
VERSION_2=$MODELS_DIR/runs/v9half-qwen3.5-4b
# A row with a manual excerpt is longer than the 2048 tokens earlier rounds allowed.
# Both models get the same limit, so the only difference between them is the excerpt.
MAX_TOKENS=${MAX_TOKENS:-4096}
cd $JOB

build_data() {
  cat cases/train/brew{media,text,data,files}.jsonl > data/cases-v10.jsonl
  python3 lab/run.py --self-check data/cases-v10.jsonl --out data/selfcheck-v10.txt > data/selfcheck-v10.log 2>&1
  tail -2 data/selfcheck-v10.log
  # The held back cases are chosen once. A second run must not choose again.
  [[ -e dev/dev-brew-seen.jsonl ]] || python3 tools/build_v10.py hold
  python3 tools/build_v10.py pairs
  # Version 2's own answer to each new pair, which half the training rows pick their excerpt from.
  mkdir -p data/draft-v10
  python3 training/collect.py --cases data/snapshot-input-v10.jsonl --out data/draft-v10/answers.jsonl \
    --model $VERSION_2/model-q4_k_m.gguf --in-folder --server-arg=--reasoning --server-arg=off > data/draft-v10/collect.log 2>&1
  python3 context/snapshot.py --cases data/snapshot-input-v10.jsonl --out data/snapshot-v10-new.jsonl --level 2 > data/snapshot-v10.log 2>&1
  python3 tools/build_v10.py arms
}

# Build the small gguf file of one run folder. The two large files it is made from
# are deleted as soon as they are no longer needed, because each is about 8 GB.
build_model() {
  $PYTHON train.py fuse --base $BASE --out $1 >> $LOG 2>&1
  $PYTHON train.py gguf --base $BASE --out $1 >> $LOG 2>&1
  rm -rf $1/fused
  $PYTHON train.py quantize --base $BASE --out $1 >> $LOG 2>&1
  rm -f $1/model-f16.gguf
}

# Set the names that belong to one of the two models.
names_for() {
  arm=$1
  OUT=$MODELS_DIR/runs/v10-$arm-qwen3.5-4b
  HALF=$MODELS_DIR/runs/v10half-$arm-qwen3.5-4b
  LOG=$JOB/v10-$arm-qwen3.5-4b-train.log
  # One pass is a quarter of the rows, in batches of 4.
  PASS=$(( $(wc -l < data/pairs-v10-$arm.jsonl) / 4 ))
  cd training
}

train_arm() {
  names_for $1
  $PYTHON train.py prepare --pairs $JOB/data/pairs-v10-$arm.jsonl --system production --context $JOB/data/snapshot-v10.jsonl --context-share 0.7 \
    --base $BASE --out $OUT > $LOG 2>&1
  # caffeinate -i keeps the Mac from going to sleep while the training runs.
  caffeinate -i $PYTHON train.py train --resume-adapter $VERSION_2/adapters/adapters.safetensors \
    --iters $(( PASS * 2 )) --learning-rate 3e-5 --save-every $PASS --max-seq-length $MAX_TOKENS --base $BASE --out $OUT >> $LOG 2>&1
}

build_arm() {
  names_for $1
  build_model $OUT
  mkdir -p $HALF/adapters
  cp $OUT/adapters/adapter_config.json $HALF/adapters/
  # ${(l:7::0:)PASS} pads the step count with zeros to 7 digits, which is how mlx-lm names the adapter it keeps.
  cp $OUT/adapters/${(l:7::0:)PASS}_adapters.safetensors $HALF/adapters/adapters.safetensors
  build_model $HALF
}

case $1 in
  data) build_data ;;
  train) train_arm $2 ;;
  build) build_arm $2 ;;
  *) print -u2 "usage: v10.sh data | train ARM | build ARM, where ARM is control or candidate"; exit 2 ;;
esac
echo DONE
