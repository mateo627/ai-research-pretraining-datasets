# RECUR research integrity and trust boundaries

## Current status

This update adds a public **metadata-only** acquisition snapshot, a historical claim index, local checks, and registered-source training guards. It does not train a model, certify an archive, execute Lean, establish verifier independence, or reproduce historical experiments.

## Local inventory and acceptance

```sh
python scripts/recur_integrity.py validate
python scripts/recur_integrity.py inventory /path/to/private/library --out runs/private-inventory.json --hash-files
python scripts/validate_repository.py
python -m unittest discover -s tests -v
```

Keep detailed inventories, raw third-party files and paths private. Hash checks are byte integrity, not authenticity. Multipart gaps are detected among observed parts only; the expected final part requires a trusted upstream manifest.

| Gate | Required evidence |
| --- | --- |
| L0 acquired | local metadata only, quarantine |
| L1 integrity | immutable upstream revision and matching file hashes |
| L2 license | documented approval for intended use, redistribution separate |
| L3 build | pinned Lean toolchain and dependency lock, clean build |
| L4 formal audit | exact statement/proof, independent replay, transitive axioms, semantic review |
| L5 experiment eligible | frozen evaluation split and source/theorem-family leakage review |

These are proposed maturity gates, not achieved library-wide. The existing S/A/B/C protocol remains the formal quality standard.

## NO_TRAIN

The policy applies to the registered identity, known canonical source URL or explicit admission marker. Acquisition apply, corpus preparation and mixture construction reject reserved registered sources. Unknown mixture sources are rejected. Training licenses are rechecked at mixing. New archives are quarantined and are not inserted into the existing approved registry by this change. Acquisition for research reference is not training admission.

Known reserved materials include Formal Papers, AlphaProof Nexus results, Ten Proofs, PutnamBench, historical Lean 3, and explicitly identified held-out benchmark IDs. Keep copies, variants and derived samples separated. The guard cannot infer provenance from arbitrary text or detect all semantic duplicates. Never bypass it by relabeling a source.

## Evidence bindings for new formal runs

Formal preparation now requires clearance schema version 2. Each row preserves the existing review fields and adds: content_sha256, source_revision, lean_toolchain, kernel_checker_id, independent_checker_id, and relative path/SHA-256 pairs for statement, proof, dependency_lock, audit_log and independent_log. All files must exist within the clearance directory; symlinks and parent escapes are refused. Distinct checker identities and log files are required.

Artifact binding is not proof of authenticity or semantic correctness. The existing formal_allowed checks and reviewer approvals are still required. A separate trusted operator must execute and inspect the checkers, confirm dependencies and exact statements, and attest independence. Legacy formal clearance files must be migrated and re-audited before use in this updated pipeline; historical outputs remain intact.

## Token recount

For a new mixture, pass --tokenizer with the original pinned tokenizer file to scripts/mix_training.py build. The existing optional tokenizers dependency is used; no package is added. Recount mismatches fail the run. Without that flag, the output is labeled inherited_not_recomputed; it is not an independently recounted token budget. No claim is made about packing or special-token overhead.

## Controls and limitations

Keep generation outside trusted verification. No learner may change its own acceptance policy during a frozen experiment. Reserve the evaluation manifest before selection. Record compute, seeds, exact model and tokenizer identity, configuration, failures and negative results. Do not report novelty from Lean acceptance alone. Record any protocol revision in a new experiment ID, not as a silent change to historical runs.

Pending: semantic/theorem-family matching, authenticated independent checker execution, trusted upstream archive completeness, full license audit, real-data regression and independent experiment replication.
