#!/bin/zsh
# Score the two untrained sides published in results/base on the development set:
# Qwen2.5-Coder-14B through the production path, and Apple's fm.
# The script this comes from scored Qwen2.5-Coder-14B and seven untrained candidate
# bases with score.sh. Those seven results are not published here. The fm side was
# collected by hand with the two commands at the end.
# ${0:A:h:h} is the folder two levels above this script, with links resolved: the repo root.
JOB=${0:A:h:h}
MODELS_DIR=${MODELS_DIR:-$HOME/Models}
D=$JOB/dev/dev.jsonl; R=${RESULTS_DIR:-$JOB/results}/base
echo "== qwen14b"; $JOB/tools/score.sh base/qwen14b $MODELS_DIR/qwen2.5-coder-14b-instruct-q4_k_m.gguf $D
mkdir -p $R/fm
python3 $JOB/tools/collect_fm.py $D $R/fm/answers.jsonl > $R/fm/collect.log 2>&1
printf 'fm: '
python3 $JOB/lab/run.py --cases $D --answers $R/fm/answers.jsonl --out $R/fm/results.jsonl 2> $R/fm/lab.log | tee $R/fm/counts.txt
echo DONE
