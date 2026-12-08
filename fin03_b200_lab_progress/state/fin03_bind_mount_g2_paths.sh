#!/usr/bin/env bash
# Root-only B200 FIN-03 Bind-Mount Script for Protocol v17 Execution Readiness.
# Maps legacy /mnt/e, /mnt/f, /opt/research_cache/oai_kernel_v4341, and /home/researcher/.tmp
# onto /mnt/rsi-lab WITHOUT modifying a single byte of any of the 23 SHA-256-pinned v17 artifacts,
# while preserving hard root:rsi-eval isolation on /mnt/rsi-lab/frozen-eval/dm_c04_v2!
set -euo pipefail

[ "$(id -u)" -eq 0 ] || { echo "Run as root" >&2; exit 1; }

bind_if_needed() {
  local src="$1" dst="$2"
  mkdir -p "$dst"
  if ! mountpoint -q "$dst"; then
    mount --bind "$src" "$dst"
  fi
}

# 1. Workspace & data roots (canonical paths via bind mounts so os.path.realpath stays canonical!)
bind_if_needed /mnt/rsi-lab/work/ai-research-lab /mnt/f/AI_RESEARCH_WORKSPACE
bind_if_needed /mnt/rsi-lab/models/Qwen2.5-1.5B /mnt/e/AI_RESEARCH_DATA/models/Qwen2.5-1.5B
bind_if_needed /mnt/rsi-lab/checkpoints/v952_g1_qwen25_15b /mnt/e/AI_RESEARCH_DATA/checkpoints/v952_g1_qwen25_15b
bind_if_needed /mnt/rsi-lab/work/repos/openai-math /mnt/e/AI_RESEARCH_DATA/datasets/openai-math
bind_if_needed /mnt/rsi-lab/datasets/v952_c04_c05_v4_pure /mnt/e/AI_RESEARCH_DATA/runs/v952_c04_c05_v4_pure
bind_if_needed /mnt/rsi-lab/work/ai-research-lab/runs_summaries/v952_comparator_v3_batch8_25 /mnt/e/AI_RESEARCH_DATA/runs/v952_comparator_v3_batch8_25
bind_if_needed /mnt/rsi-lab/cache/oai_kernel_v4341 /opt/research_cache/oai_kernel_v4341

# 2. Writable G2 output roots owned by rsi on /mnt/rsi-lab
mkdir -p /mnt/rsi-lab/checkpoints/v952_g2_qwen25_15b \
         /mnt/rsi-lab/runs/v952_wave24_g2_harvest_outputs \
         /mnt/rsi-lab/runs/v952_wave24_g2_eval_panels \
         /mnt/rsi-lab/runs/v952_wave24_g2_eval_outputs \
         /mnt/rsi-lab/cache/g2_verifier_tmp
chown rsi:rsi /mnt/rsi-lab/checkpoints/v952_g2_qwen25_15b \
              /mnt/rsi-lab/runs/v952_wave24_g2_harvest_outputs \
              /mnt/rsi-lab/runs/v952_wave24_g2_eval_panels \
              /mnt/rsi-lab/runs/v952_wave24_g2_eval_outputs \
              /mnt/rsi-lab/cache/g2_verifier_tmp
bind_if_needed /mnt/rsi-lab/checkpoints/v952_g2_qwen25_15b /mnt/e/AI_RESEARCH_DATA/checkpoints/v952_g2_qwen25_15b
bind_if_needed /mnt/rsi-lab/runs/v952_wave24_g2_harvest_outputs /mnt/e/AI_RESEARCH_DATA/runs/v952_wave24_g2_harvest_outputs
bind_if_needed /mnt/rsi-lab/runs/v952_wave24_g2_eval_panels /mnt/e/AI_RESEARCH_DATA/runs/v952_wave24_g2_eval_panels
bind_if_needed /mnt/rsi-lab/runs/v952_wave24_g2_eval_outputs /mnt/e/AI_RESEARCH_DATA/runs/v952_wave24_g2_eval_outputs
bind_if_needed /mnt/rsi-lab/cache/g2_verifier_tmp /home/researcher/.tmp/v953_verified_opt_v1/g2

# 3. Protected DM-C04 v2 holdout: bind-mounted READ-ONLY with strict 0750 root:rsi-eval (rsi gets Permission denied!)
bind_if_needed /mnt/rsi-lab/frozen-eval/dm_c04_v2 /mnt/e/AI_RESEARCH_DATA/runs/v952_wave22_b01_cross_lab_deepmind_2026
mount -o remount,bind,ro /mnt/e/AI_RESEARCH_DATA/runs/v952_wave22_b01_cross_lab_deepmind_2026
chown root:rsi-eval /mnt/e/AI_RESEARCH_DATA/runs/v952_wave22_b01_cross_lab_deepmind_2026
chmod 0750 /mnt/e/AI_RESEARCH_DATA/runs/v952_wave22_b01_cross_lab_deepmind_2026

echo "FIN03_G2_V17_BIND_MOUNTS_OK=True"
