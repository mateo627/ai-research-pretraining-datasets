# Which Lean features transfer across harmless edits?

Defined on 15 December 2026 UTC, after reading the earlier RJ-02B baseline and before scoring the edited states. This is a follow-up on a known panel. These are local protocol records.

## Primary question

An earlier predictor trained against a representation of the successor state scored 91.4% from raw bytes in a tiny two-action game. Does that policy still select the opening that closes with assumption after a combination of new names, declaration order, whitespace and irrelevant tautologies? The primary quantity is the paired change in choice accuracy between the original and the joint edit for that frozen raw predictor, averaged over its three saved seeds. Also report regressions, gains, preference flips, near ties, both partners correct, accuracy by edit and comparisons to a direct closure model, the other input views, a constant policy and an exact formula comparison.

## State construction

The fixed RJ-02B v1 generator produces 512 states with two openings each. The original split uses 24 training families and 8 held-out operator and association families with 16 states each. Keep pairs together. Check two candidate transitions from the identical state in Lean 4.34.1 and check every winning declaration and failure of the losing two-step script independently. Failure is specific to these scripts. It is not general unprovability.

Apply the following variants to the same panel. Use deterministic edits independent of model outputs. The winning action index is preserved except for the two explicitly reversed conditions.

1. Original.
2. Extra spaces, newlines and parentheses in the source.
3. Alpha-renaming of proposition names and fact, including a held naming scheme in the combined case. Keep the two selectable implication binder names as part of the action interface.
4. Reorder proposition and independent proof declarations.
5. Add irrelevant, constructively true self-implications on the existing atoms.
6. Reverse the two alternatives, exchanging the order of disjuncts or the premises assigned to the two action names. Compare choices after reversing their coordinates. The resulting disjunction is logically equivalent, with a different syntax.
7. A combination of formatting, fresh names, reordering and distractors.
8. The combination with alternatives reversed.

Use observed Lean states for token, tree and graph features. Ignore metadata. Verify candidate orientation from the pre-state for the symbolic rule. Hash the original, edited, and canonical decision inputs and report cross-split and within-split repeats, including those from reversing paired cases. Count the original 128 held-out states once per condition. Variants, repeated seeds and pair members are dependent.

## Matched learning controls

Refit for seeds 17, 29, 43, 61, 79, 101, 127 and 149. Cross four input views, predictive and direct training targets, and three input policies. Retain the original dimensions, optimization, batch sizes, item order, initialization and update count. One update uses 64 action examples. Each retrained model uses 48 epochs of 768 training transitions, or 576 updates. Use no held-out information to update parameters. The first three seeds are shared with the original study.

- Ordinary uses unchanged inputs.
- Augmented cycles through the first six conditions, covering each eight times in 48 epochs. No joint edit is used in training. Compute normalization on the six training variants with equal weight.
- Canonical uses an explicit, grammar-specific parser on the pre-state only. Remove identity implications, normalize binder order and retitle atoms by order of occurrence across the left and right options, then the fact. Re-render the input. This exposes structure and can collapse many states. It uses neither the winning choice nor successor observations.

For every retrained predictive arm, align the two observed successor formulae to that same pre-state coordinate system before computing the frozen target. The direct arm uses the original signed closure code. Report these retrained controls separately from the frozen experiment because the predictive supervision changed. Compare canonical and augmented inputs with ordinary on the joint condition. Exact formula comparison receives no learned credit.

## Inverse and calibration diagnostics

For a separate inverse task, predict the action index from a pre-state and the observed open successor or the open successor alone. Use signed hashing of tagged token or expression features of width 512, the same training schedule, one constant action channel, binary direct target and the same eight seeds. Do not expose the closing verdict, action, pair, score or example key. Inverse action prediction uses future information and is not a proof policy. Also check symbolic recovery through the required premise. Separate original edit types because a disjunction loses its pre-state choices after an opening.

Use unscaled pairwise softmax confidence, NLL and binary Brier score only as scale-sensitive diagnostics. No threshold tuning. Compare paired differences after averaging seeds within family. Estimate descriptive 95% percentile intervals from 20,000 paired bootstrap draws of the eight held-out families, and show all eight primary family effects. Give exact two-sided sign randomization over families for the primary contrast as a sensitivity check. Also aggregate the four related families within each of the two operator-pair groups. Those two groups sharply limit inferential claims. Report balanced label counts, agreement and evidence of shortcut solutions.
