# Workstation pipeline v1

## Purpose and limits
This is a local, reproducible pilot data pipeline. It is not a hosted dataset mirror, a claim of formal verification or a GPU training job. Nothing is downloaded automatically by GitHub. Run commands on your workstation from the repository root. Python 3.10+, Git, and authenticated access to this private repository are required. Optional Hugging Face gated datasets require publisher-approved access. Keep credentials outside Git.

## 1. Install and test

```sh
python -m pip install -r requirements-pipeline.txt
python -m unittest discover -s tests -v
python scripts/acquire.py --list
```

The tests cover path guards, duplicate detection, held-out containment, formal admission, mixture allocation, integrity checks and conservative Lean transcript interpretation. They use synthetic local fixtures and do not download datasets or execute Lean. They do not establish correctness at production scale.

## 2. Acquire bounded files

```sh
python scripts/batch_acquire.py plan configs/acquisition.example.json --max-bytes 1500000000 --out runs/plan.json
```

The alternative `configs/acquisition.all.example.json` lists all 24 sources. Fill exact dataset path prefixes, verify source IDs and select the corpora you need. The planner resolves revisions and selects whole files in deterministic lexicographic order, not a random sample. GitHub-backed sources and unresolved prefixes remain manual. If a remote request fails, correct the selection and rerun; a partial network failure does not produce a plan. Preserve the plan hash. Review the source and underlying rights for each selected file, then document review evidence and approved training use in LICENSE_REGISTRY.json (do not imply redistribution approval).

```sh
python scripts/batch_acquire.py apply runs/plan.json --output data
```

Before downloading, the executor revalidates pinned remote metadata, file paths, byte budget, license gate and available publisher SHA-256. It writes a local manifest for completed downloads. Cache overhead and decompressed size can exceed the payload budget; confirm available disk space. Interrupted runs may leave files without a completed manifest; use a fresh output directory or verify existing files against publisher hashes. No third-party code is executed.

For GitHub source trees, `python scripts/fork_upstreams.py` previews optional public forks; adding `--apply` creates forks through your authenticated GitHub CLI. For training, clone and checkout reviewed pinned upstream commits locally; a fork is not itself a license or quality review.

## 3. Freeze evaluation and prepare input config

Create a local nonempty evaluation JSONL with one `{"text":"..."}` per held-out question, proof, solution or evaluation variant. Freeze it and the independent theorem-family review BEFORE choosing training records. Use the exact tokenizer.json for the base model; compute file SHA-256 with e.g. `python -c "import hashlib,pathlib;print(hashlib.sha256(pathlib.Path('data/tokenizer.json').read_bytes()).hexdigest())"`.

Copy `configs/corpus.example.json` to a local config under runs/. Fill the exact acquisition file paths, pinned revisions, hashes, format (parquet, jsonl, jsonl.gz or text), text field, lane and optional globally meaningful group field. Other formats must be converted separately with recorded provenance. For individual Lean files use text format and formal clearance. The config and license approvals are operator-provided; match source paths/revisions/hashes to the acquisition manifest or upstream pinned Git source manually. The pipeline checks local hashes but does not authenticate provenance claims.

```sh
python scripts/corpus_pipeline.py runs/corpus.json --out runs/curated-v1
```

This screens documents for basic length/encoding/repetition/email candidates, normalized exact duplicates, approximate near duplicates (64-bit SimHash, Hamming distance at most 3), exact held-out matches and held-out 5-token shingle containment. It keeps original text, writes provenance and rejection reasons, computes exact local tokenizer document counts, and deterministically assigns groups to train/validation. Empty evaluation, unapproved sources, hash mismatches or empty splits fail closed. It is not a comprehensive semantic quality or PII detector; neither symbolic theorem leakage nor model base-training exposure can be ruled out. All shards are processed in config order; earlier records win duplicate conflicts. This implementation is intended for pilot-scale runs; benchmark memory, CPU and disk overhead before scaling to billions of tokens.

## 4. Lean audit

Prepare a declaration/module spec from `configs/lean-audit.example.json`:

```sh
python scripts/lean_audit.py generate runs/lean-spec.json --out runs/Audit.lean
```

Run the generated Audit.lean in an independently reviewed, isolated Lean project with pinned Lean/mathlib dependencies (network disabled, no secrets, disposable filesystem). Capture stdout and stderr and the actual exit code of `lake env lean Audit.lean`. The tool does NOT execute untrusted code itself.

```sh
python scripts/lean_audit.py analyze runs/lean-spec.json runs/lean.log --lean-exit-code 0 --out runs/axioms.json
```

Replace 0 with the actual exit code. Unapproved/custom axioms, sorryAx, missing or unexpected reports and Lean errors require review. A transcript screen is not a proof certificate. Independently validate each formal document's complete declaration coverage, source hash, kernel execution, semantics, dependencies and leakage. The formal_clearance entry in a formal source config must point to a local hashed JSON file with a documents array; each row has content_sha256 (exact UTF-8 document), kernel_checked (true), semantic_review/dependency_review/evaluation_review ("approved"), axioms (actual dependency union), reviewer, and audit_log_sha256. These are trusted operator assertions, not generated approvals. Standard axioms allowed by the current policy: propext, Classical.choice, Quot.sound. The copied quarantined Lean files do not yet have clearance.

## 5. Reproducible mixtures

```sh
python scripts/mix_training.py verify runs/curated-v1
python scripts/mix_training.py build runs/curated-v1 --mixture math_specialized --tokens 10000000 --seed 42 --out runs/mix-v1
```

Use lane names matching the mixture definition. If a lane lacks eligible data, the builder reports a shortfall and returns exit code 2; it never silently repeats documents, borrows other lanes or includes validation data. Whole-document budgets are upper bounds and may be underfilled even with sufficient raw tokens. Token counts exclude EOS/separators/packing; account for those at training time. Keep the same frozen split, base checkpoint, tokenizer hash, seed and exact effective token counts when comparing experiments.

## 6. Reproducibility

Preserve acquisition and curation manifests, source revisions, tokenizer, input hashes, exact dependency versions (e.g. pip freeze), runtime versions, seed, review evidence and per-lane actual token counts. Run `mix_training.py verify` to verify completed output hashes. Underfilled mixes remain explicitly incomplete. Do not commit local data or sensitive evaluations. GitHub stores source code and the original small source copies only; large downloads remain on local storage.
