# V3 — Advanced corpus quality and analytics

V3 locally refines a completed V1/V2 corpus. It is not a downloader, proof checker, learned quality classifier or training job. It adds no new documents or changes the tokenizer or frozen evaluation split.

## 1. Refine

From the repository root, after completing [PIPELINE.md](PIPELINE.md):

```sh
python -m unittest discover -s tests -v
python scripts/refine_corpus.py runs/curated-v1 --out runs/refined-v3
```

Defaults: five-token shingles, 64 deterministic MinHash permutations, 16 bands of four rows, 0.85 hashed-shingle Jaccard threshold, 1,000 candidate matches per training row, 20,000 unique shingles and 250,000 characters per document. The disk-backed SQLite index stores full hashed shingle sets and band keys. Approximate retrieval proposes candidates; hashed-shingle Jaccard confirms matches. The idealized LSH retrieval probability is 1-(1-s^4)^16; this is not an empirical recall guarantee. Short texts without shingles are reported but not near-duplicate indexed. Exact duplicates were screened in V1/V2.

All parent validation records are retained, even if they near-duplicate each other. Training records near validation or earlier accepted training records are rejected. Candidate-cap overflow and resource limits quarantine training rows; validation exceeding limits stops the run. Group IDs cannot cross splits, document IDs must be unique and parent hashes/counts must match. No document is promoted or reassigned. Only quality metadata is added; validation rows are written first.

Outputs: documents.jsonl, rejections.jsonl (incremental V3 decisions), analytics.json and manifest.json. Preserve parent manifests and rejection logs. Failed outputs without a completion manifest must not be used for training.

## 2. Quality analytics

Every retained document receives quality_v3: 0–100 heuristic score (35% local lexical diversity, 30% nonrepeated-line fraction, 20% length support, 15% explanatory markers); math, code, science and formal keyword/symbol relevance and domain hints; unique words per model token, characters per token and repetition features.

analytics.json reports counts and tokens by split, dataset, lane, domain, score and length band, plus document-weighted feature means and rejection counts. These are proxies, not estimates of truth, educational value, Shannon information, actual learning gains or mathematical validity. The rules primarily target English and technical notation. Scores do not gate admission, and formal candidate labels do not bypass V1/V2 proof, license and semantic review gates.

## 3. Parquet export

Install reviewed dependencies with requirements-pipeline.txt in a dedicated environment and capture resolved versions.

```sh
python scripts/export_parquet.py runs/refined-v3 --out runs/parquet-v3 --batch-rows 256 --batch-bytes 16000000
```

Creates separate train.parquet and validation.parquet with Zstandard compression and full metadata preserved in metadata_json. The implementation reconstructs and checks stored rows against the corresponding canonical source digests and exact split counts before writing the export manifest. Batch limits bound estimated write payload, not total RSS, compression overhead or disk consumption. No performance gains have been benchmarked.

## 4. Mixtures

```sh
python scripts/mix_training.py verify runs/refined-v3
python scripts/mix_training.py build runs/refined-v3 --mixture math_specialized --tokens 10000000 --out runs/mix-v3
```

The builder consumes refined JSONL, not Parquet. It excludes validation, avoids repeats and explicitly reports underfilled token budgets.

## 5. Verification limits

The suite includes deterministic signatures, collision confirmation, validation priority, cap failures, group isolation, parent count checks, score bounds, mixture integration and an optional real Parquet round-trip (skipped when PyArrow is not installed). The suite must actually be executed before claiming it passes. LSH is approximate; it is not symbolic theorem-family screening. Pilot only: profile CPU, memory, index disk size and I/O before billion-token workloads. No raw corpora are downloaded by V3.
