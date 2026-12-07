# Acquisition quick start

Clone this private repository with authenticated GitHub access. Use Python 3.10+.

```sh
python -m pip install -r requirements.txt
python scripts/acquire.py --list
python scripts/acquire.py finemath-4plus --max-bytes 500000000 --max-files 1
```

This resolves the current dataset revision and lists a deterministic, bounded file selection. It is not random sampling. Review the dataset card and underlying terms, document evidence and approved use in LICENSE_REGISTRY.json, inspect the planned paths, then run with the exact revision and selected path prefix:

```sh
python scripts/acquire.py finemath-4plus --revision REVISION_FROM_PLAN --prefix EXACT_PATH_PREFIX --max-bytes 500000000 --max-files 1 --apply
```

Files larger than the budget are skipped, not truncated. The byte limit applies to selected payloads, not transient cache overhead. If no file fits, change the budget only after confirming disk space. Downloads remain local under data/ and include SHA-256 manifests. File hashes document the acquired bytes; they do not certify source accuracy. Do not add raw data to Git.

For GitHub-backed datasets, the acquisition script resolves refs with git ls-remote; clone and pin the reviewed commit manually. For collection-backed or pointer-based datasets, consult original instructions; neither the catalogue nor acquisition tool guarantees all content is available.

Optional public forks (requires GitHub CLI authenticated as mateo627):

```sh
python scripts/fork_upstreams.py
python scripts/fork_upstreams.py --apply
```

The second command requests forks without cloning them or modifying any existing repositories. It records failures and pending verification in runs/. Forks from public upstreams may be public. The central registry remains private.

## Status

Scripts are initial implementations; test with dry runs before real acquisition. Source IDs and prefixes must be verified from live metadata, and no license approvals or raw acquisitions are included.
