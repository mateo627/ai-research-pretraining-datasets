# V2 reliability and reproducibility

## Offline checks

Run from the repository root with Python 3.10 or newer:

```sh
python -m compileall -q scripts tests
python scripts/validate_repository.py
python -m unittest discover -s tests -v
```

No external datasets, credentials, model downloads or Lean execution are required for this suite. The end-to-end integration fixture supplies a mock tokenizer and mock Hugging Face client; it exercises data flow and failure handling, not compatibility with real third-party services. The validator checks the dataset/license registry relationship, all-source inventory, mixture weights, pinned upstream revisions and exact original Git blob hashes of the copied Lean sources and accompanying files. Keep quarantined bytes unchanged; .gitattributes disables newline conversion for the copied upstream material.

V2 fixes the mixture manifest coverage gap, rejects invalid paths and unexpected acquisition metadata, checks plan budgets and duplicate source selections, and rejects malformed or duplicate Lean axiom reports. Single-line, well-formed reports are accepted for screening; unusual or wrapped output requires manual review. An axiom screen is still not an independent proof audit.

## Continuous integration

The optional GitHub Actions workflow runs on push, pull_request and manual dispatch. It uses pinned checkout and Python setup action commits, read-only contents access, and short Linux/Windows jobs. It runs only compilation, repository validation and the offline unit suite. No paid runners, dataset downloads, secret access, cloud resource provisioning or third-party proof execution are configured. GitHub-hosted jobs may consume the account's included Actions minutes. Check Actions before treating a commit as passing CI.

If the connected GitHub integration cannot publish workflow files, the same workflow is provided under ci/reliability.yml; review it and copy it to .github/workflows/reliability.yml locally, then commit and push.

## Dependency reproducibility

Use a dedicated virtual environment, install reviewed dependencies from requirements-pipeline.txt, run pip check and the regression tests, then capture exact installed versions:

```sh
python scripts/snapshot_environment.py --out runs/environment-v1
```

The script rejects editable/direct-URL installs, records Python/platform and hashes the exact version snapshot. This is not a wheel-hash lock, a universal resolver result or a vulnerability scan. The repository's broad requirements remain compatibility ranges; no platform-specific dependency snapshot is claimed until the actual environment has been resolved and validated. Before production use, generate platform-specific hash-locked artifacts and independently review the dependency supply chain.

## Remaining gates

Real-data Parquet and tokenizer integration tests, full dataset acquisition, independent Lean execution, semantic/leakage reviews, storage performance tests, and verified dependency locks remain pending. Do not declare the pipeline production-ready based solely on synthetic fixtures.
