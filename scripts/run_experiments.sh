#!/bin/bash
# Grid search, final training runs (3 seeds) and test evaluation.
# Variants U and P run as two parallel chains, ACT-R-BPR as a third. Logs: outputs/logs/.
# Run from the project root: bash scripts/run_experiments.sh   (SKIP_GRID=1 reuses grid results)
PY=${PY:-.venv/bin/python}
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
mkdir -p outputs/logs
SEEDS=$($PY -c "import yaml;print(' '.join(map(str,yaml.safe_load(open('configs/train.yaml'))['run_seeds'])))")

chain() {  # $1 = variant
  local v=$1
  if [ "${SKIP_GRID:-0}" != "1" ]; then
    $PY scripts/04_train.py --model pisa --variant $v --grid > outputs/logs/grid_pisa_$v.log 2>&1
    $PY scripts/04_train.py --model reacta --variant $v --grid > outputs/logs/grid_reacta_$v.log 2>&1
  fi
  for s in $SEEDS; do
    $PY scripts/04_train.py --model pisa --variant $v --seed $s > outputs/logs/train_pisa_${v}_$s.log 2>&1
    $PY scripts/04_train.py --model reacta --variant $v --seed $s > outputs/logs/train_reacta_${v}_$s.log 2>&1
  done
}

bpr() {
  for s in $SEEDS; do
    $PY scripts/04_train.py --model actr_bpr --seed $s > outputs/logs/train_actr_bpr_$s.log 2>&1
  done
}

chain P &
chain U &
bpr &
wait
$PY scripts/05_evaluate.py > outputs/logs/evaluate.log 2>&1
echo EXPERIMENTS_DONE
