#!/usr/bin/env bash
set -euo pipefail

export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export TOKENIZERS_PARALLELISM=false
export PYTHONUNBUFFERED=1

PY=/mnt/rsi-lab/envs/rsi-gpu/bin/python
SCRIPT=/mnt/rsi-lab/work/f01_heavy_train/train_f01_heavy.py
OUT_DIR=/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy

mkdir -p "$OUT_DIR" /mnt/rsi-lab/logs

echo "================================================================="
echo "START F01-QWEN15B-LEAN4-HEAVY (9.5h: 6.0h CPT + 3.5h Proof-SFT)"
echo "UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "================================================================="

"$PY" "$SCRIPT" \
  --phase cpt \
  --init-model /mnt/rsi-lab/models/Qwen2.5-1.5B \
  --out-dir "$OUT_DIR" \
  --duration-hours 6.0 \
  --seq-len 4096 \
  --micro-batch 8 \
  --grad-accum 8 \
  --peak-lr 3e-5 \
  --min-lr 3e-6 \
  --warmup-steps 200 \
  --weight-decay 0.1 \
  --grad-clip 1.0 \
  --eval-interval-min 20 \
  --save-interval-min 60 \
  --seed 42

echo "================================================================="
echo "PHASE 1 CPT DONE — STARTING PHASE 2 PROOF-GENERATION SFT (3.5h)"
echo "UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "================================================================="

"$PY" "$SCRIPT" \
  --phase sft \
  --init-model "$OUT_DIR/cpt_final" \
  --out-dir "$OUT_DIR" \
  --duration-hours 3.5 \
  --seq-len 4096 \
  --micro-batch 8 \
  --grad-accum 8 \
  --peak-lr 1.2e-5 \
  --min-lr 1.2e-6 \
  --warmup-steps 100 \
  --weight-decay 0.05 \
  --grad-clip 1.0 \
  --eval-interval-min 20 \
  --save-interval-min 60 \
  --seed 43

echo "================================================================="
echo "F01-QWEN15B-LEAN4-HEAVY 9.5h PIPELINE COMPLETE!"
echo "UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "================================================================="
