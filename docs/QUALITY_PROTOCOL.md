# Data quality and acceptance protocol

## 1. Provenance and license
Resolve canonical source identifiers and full revision hashes; record source URL, publisher, dataset card, terms, download date, file hashes and upstream citation. Review permissions for training and redistribution separately. Never bypass gated access. No data is approved by default.

## 2. Quality and overlap
Sample documents by source, subset and language. Check text completeness, equation preservation, code validity, OCR corruption, spam, personally identifiable material, synthetic hallucinations and language balance. Record sampling seed and acceptance/rejection counts. Deduplicate exact normalized documents and near duplicates globally, including nested dataset subsets. Keep source-level lineage for every retained row.

## 3. Formal verification
Pin Lean version, mathlib revision, imports and build command. Verify the theorem statement matches the intended mathematical claim; check dependencies using `#print axioms`, reject `sorryAx` and unapproved custom axioms, and review proof assumptions. Standard Lean axioms such as propext, Classical.choice and Quot.sound require an explicit accepted policy. A successful kernel check alone does not demonstrate semantic equivalence or novelty. Record proof hashes, toolchain, build logs and reviewer decision. Never execute unreviewed upstream scripts or code outside a sandbox.

## 4. Leakage prevention
Freeze evaluation questions, exact formal theorem statements, solutions, imports, theorem-family identities and source revisions before selection. Compare against both exact hashes and near-duplicate/symbolic theorem matches, with independent review of variants. Quarantine uncertain matches. Do not train on the evaluation set. Model pretraining contamination cannot be ruled out solely by checking the new corpus.

## 5. Freeze and evaluation
Create immutable split manifests, hashes and versioned preprocessing configuration. Verify integrity before training. Log actual tokenizer token counts and unique document counts, not aggregate publisher claims. Compare matched base checkpoints, token budgets, compute, seeds and held-out evaluation metrics. Separate proof success, semantic correctness and claims of novelty.

## 6. Admission tiers
S: kernel-checked, statement aligned, audited dependencies, no unapproved axioms. A: kernel-checked, audited dependencies, semantic review pending (not eligible for S). B: unresolved dependency or semantic issues, quarantine. C: informal content, eligible only for non-formal lanes after normal quality review. Reject: invalid, unlicensed, contaminated, or corrupt. Record reasons; do not collapse the tiers into a numeric score without validation.
