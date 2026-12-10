# Wave 9F independent admission audit for F01-EI1-MEGA

**Verdict — HOLD. Do not train on this frozen cache.** Lean verified contradictions in the premises of **12 retained rows**. **Seven other rows** have the same complete Lean proposition as five miniF2F targets. Two more rows give the integral and answer from Putnam 1980 A3. Direct proof transfers also reach ProofNet and an authorized dev target. All 2,094 rows carry an Apache-2.0 label, but the available provenance does not establish an exclusively Apache-2.0/MIT chain for every row. Removing only the rows identified below would leave that question and untested reformulations open.

## Artifact identity

| Check | Independent result |
|---|---|
| Input SHA-256 before audit | `c5618d7198def7c1a4dfe72e690d9c00f80e7085a905e57d0a2f0941aacc3d3f` |
| Input SHA-256 after all input checks | `c5618d7198def7c1a4dfe72e690d9c00f80e7085a905e57d0a2f0941aacc3d3f` |
| JSON array counted directly | 2,094 targets. LeanWorkbook.Proved 997, FineLeanCorpus.d1 400, FineLeanCorpus.d2 299, GoedelRLv2.Completion 398 |
| Literal `lean_workbook_plus_17` | Zero exact names and zero whole-identifier occurrences in serialized target rows |
| Difference from the immediately preceding cache | The frozen array is an ordered subsequence of the 2,100 original rows. All retained row objects compare equal, and six were removed. The predecessor SHA-256 is `3eb7c99b7667fedfb0e4f7cae12b26121354c248b9e654f1daebff963fae7209`. |

Every row index in the findings is **zero-based in the frozen `targets` array**. The repeated name `prove` requires the index to identify the row. All checks used CPU, stdin and memory. The audit accessed the named cache, its builder and predecessor, public releases, the two named local public-benchmark exports and authorized dev manifests. Protected confirmation splits and training processes were outside the audit. The report is the only file written. [Frozen cache](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei1_mega_astra9e_cleared.json)

## Contradictory premises

Each row below has a fresh Lean proof of `False` using its original hypotheses. The original conclusion was unavailable to the proof. All 12 certificates report exactly `propext`, `Classical.choice` and `Quot.sound`. A shared proof covers three different named rows.

| Row | Theorem name | Contradiction |
|---:|---|---|
| 468 | `lean_workbook_plus_3919` | Three nonpositive reals have nonpositive product. The hypothesis sets their product to 1. |
| 482 | `lean_workbook_plus_4043` | The antecedent `2 * √6 + 5 = 10` forces `√6 = 5/2`. Squaring contradicts `6 = 25/4`. The antecedent is inside the result-side implication. |
| 505 | `lean_workbook_plus_4260` | Three positive reals whose squares sum to 1 are each below 1. Their product is required to equal 1. |
| 527 | `lean_workbook_plus_4525` | Same impossible square-sum and product premises as row 505. |
| 789 | `lean_workbook_plus_6945` | With `abc = 1`, clearing the three positive denominators in `Σ 1/(1+a²) = 2` forces `a²b² + b²c² + c²a² = −1`. |
| 871 | `lean_workbook_plus_7806` | Squaring `a+b+c = 0` and substituting `ab+bc+ca = 3/2` makes a sum of squares equal −3. |
| 929 | `lean_workbook_plus_8296` | Same impossible square-sum and product premises as row 505. |
| 1385 | `prove` | A positive right triangle with perimeter 60 and `ab/2 = 12c` would have `c = 150/7`. Substitution forces `(a−b)² < 0`. |
| 1714 | `lean_workbook_plus_12937` | Four positive reals summing to 1 have product at most `1/256`. The hypothesis requires `1/64`. |
| 1848 | `lean_workbook_plus_6931` | The integer `b*d` would equal `3√2`, strictly between 4 and 5. |
| 1876 | `lean_workbook_45081` | The two equations for `(a+b)/3` and `a ≠ 0` force `mn = 1/3`. With `m+n = 1`, this makes `(m−n)² < 0`. |
| 2012 | `lean_workbook_plus_65200` | The height equations and `sin² γ ≤ 1` make the square-root argument nonpositive. The arcsine equation forces `γ = 0` despite `γ > 0`. |

**Search coverage.** I tried a bounded Lean proof from the explicit binders and syntactic leading quantifiers and implications in every cached header. This preserved row 482’s antecedent. The tactic pass produced 2,094 axiom reports, one positive certificate and 2,093 failure placeholders, including six rows with diagnostics. Failure placeholders contributed zero evidence of consistency. Independently, I translated supported arithmetic premises from elaborated types to SMT, including conjunctions, comparisons, polynomial arithmetic and supported real square roots. The translation reached 850 rows, including **429 with at least two recognized comparison atoms and at least one order inequality**. The bounded solver nominated 12 inconsistent contexts, of which 11 replayed in Lean. Manual inspection and replay added row 2012. A positive control at row 192 has the witness `a=b=c=1`. For the rejected solver nomination at row 1626, Lean verified the two distinct roots `(−1 ± √13)/6` satisfy all premises in the required order. Only the fresh Lean proofs enter the table. The count of 12 is a lower bound.

The patch explicitly excludes Workbook 17, skips its nonlinear probe when the header has fewer than three opening parentheses, cuts at the last ungrouped colon, and keeps rows after a timeout, checker error or unsuccessful tactic. That procedure misses row 482 and the square-sum relatives of Workbook 17. The appendix contains the complete certificate source. [Wave 9E cleaner](/mnt/rsi-lab/work/f01_heavy_train/clean_ei1_mega_cache_astra9e.py)

## Benchmark and dev overlap

I extracted theorem declarations after removing comments, compared names from both declarations and identifiers, and regenerated goals from the source statements. For local exports I used `prefix`. The surface column counts pairs with identical tokens in the declared result after the first ungrouped signature colon. The two Lean columns use ordered expression trees with de Bruijn indices and normalized universe-parameter names. Full-type keys retain binder domains, binder visibility, constants, literals and argument order. Terminal-goal keys strip leading binders and rename references to those binders by first occurrence. A terminal hit can arise from unrelated premises. Counts are pairs within a roster, and overlapping public releases should not be added.

| Reference | Rows checked for names and surface goals | Name hits | Surface goal hits | Types compared in Lean | Full-type hits | Terminal-goal hits |
|---|---:|---:|---:|---:|---:|---:|
| Official PutnamBench Lean files | 672 | 0 | 0 | 667 | 0 | 2 |
| miniF2F historical Lean 4 valid | 244 | 0 | 0 | 244 | 0 | 0 |
| miniF2F historical Lean 4 test | 244 | 0 | 3 | 244 | 5 | 6 |
| miniF2F-v2s, valid + test | 488 | 0 | 3 | 480 | 7 | 9 |
| Local `Base_minif2f_v2s_test.jsonl` | 244 | 0 | 0 | 238 | 1 | 2 |
| Local `Base_proofnet_verified.jsonl` | 364 | 0 | 0 | 364 | 0 | 1 |
| all327 clean dev | 327 | 0 | 0 | 327 | 0 | 0 |
| `p2_v3_exclusive_dev_roster.json` | 427 | 0 | 0 | 427 | 0 | 0 |

All 2,094 cache types elaborated on the target pin. The historical miniF2F files cover both complete 244-problem splits. An additional check on the builder’s Tonic mirror covered all 488 surface records and 423 elaborated types. It reproduced the same five full-type pairs as the historical test split. Putnam commit `5fb50bbcdc24954889e571005dee91c199384360` has 672 tracked Lean files in the requested directory. All 672 declaration names match their file stems. Replaying the patch’s own extraction separately yields 673 names and 671 normalized keys. It reads the word `asserts` from a comment in `putnam_1974_a3` as a theorem name. No surviving row hits those original patch keys. [PutnamBench release](https://github.com/trishullab/PutnamBench/tree/5fb50bbcdc24954889e571005dee91c199384360/lean4/src) · [Historical miniF2F](https://github.com/yangky11/miniF2F-lean4/tree/5746b7d6c47855ce1294bed87329618ff7f1bc31/MiniF2F) · [v2s release](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl)

**Seven exact cache rows.** In a separate Lean replay, I defined both propositions from each pair of independently extracted statements and proved their equality by `rfl`. These checks cover five distinct v2s targets.

| Frozen row and theorem | miniF2F target |
|---|---|
| 91 `lean_workbook_plus_719`, 202 `lean_workbook_plus_1598`, 440 `lean_workbook_plus_3627` | `algebra_absapbon1pabsapbleqsumabsaon1pabsa` |
| 229 `lean_workbook_plus_1842` | `aime_1990_p15` |
| 293 `lean_workbook_plus_2378` | `numbertheory_sqmod4in01d`, also in the local test prefix |
| 400 `lean_workbook_plus_3309` | `mathd_algebra_598` |
| 1006 `logb3` | `mathd_algebra_484` |

**Additional problem reuse and proof transfers.** Each entry identifies evidence beyond a name, shared topic or short conclusion.

| Frozen row and theorem | Reference | Evidence |
|---|---|---|
| 1255 `integral_notation`, 1344 `algebra_469387` | Putnam 1980 A3 | Both give the exact integrand, bounds and published answer `π/4`. The official file uses a placeholder answer constant and documents its value in a comment. After substituting that documented value, Lean proved each cached proposition equivalent to the public one using the interval-integral conversion and equality of the open and half-open interval integrals. |
| 162 `lean_workbook_plus_1379` | `imo_1964_p2` | Lean transferred the cached proof by permuting triangle hypotheses and commuting one addition. |
| 179 `lean_workbook_plus_1474` | `amc12a_2017_p2` | Lean transferred the proof by reassociating multiplication and rewriting reciprocals. |
| 1034 `cos7` | `imo_1963_p5` | Lean transferred the proof using `cos(5π/7) = −cos(2π/7)`. |
| 1167 `prove` | `amc12_2001_p2`, also in local v2s test | Both ask for the last digit of the two-digit number equal to the sum of its digit product and digit sum. Lean derived the cache’s numeric bounds from the official digit-length condition and transferred the proof. |
| 1248 `prove` | `amc12_2000_p15` | Reviewed problem-family match. The same functional equation and `−1/9` answer appear under a change of summation variable and a real versus complex domain. The relation was established by statement review. |
| 1569 `group_theory` | Local ProofNet `Dummit_Foote_exercise_1_1_22a` and `22b` | The cache joins both order-of-group-element identities in a conjunction. Lean recovered each public target from the corresponding projection at the same universe level. |
| 335 `lean_workbook_plus_2795` | `twoCoordinate_cauchy` in both dev rosters | This is a generalization of the dev target. Instantiating the two extra coordinates with zero and simplifying gives the complete dev proposition. Lean checked that transfer. This relationship alone does not establish copying. |

The two Putnam terminal-goal hits pair rows 341 and 752 with `putnam_2000_b4`. They share the terminal assertion that a real-valued expression at an argument is zero. Their premises and mathematical problems differ. The ProofNet terminal hit for row 960 similarly shares integer divisibility with `Artin_exercise_11_2_13` under different hypotheses. The confirmed Putnam A3 and ProofNet conjunction examples above were found outside these terminal hits. [Putnam 1980 A3, including answer](https://github.com/trishullab/PutnamBench/blob/5fb50bbcdc24954889e571005dee91c199384360/lean4/src/putnam_1980_a3.lean)

**Coverage limits.** The five Putnam entries without clean elaboration on the lab pin were 1971 A4, 1987 A4, 2021 A1, 2022 A5 and 2025 A3. The first two use older multivariate-polynomial coefficient syntax and the last three use older list-chain APIs. Eight v2s entries, six of them in the named local test export, also lack qualified structural results. All were included in the surface and name checks. For the dev roster, 35 printed types required their mathematical notation scopes. The local ProofNet replay isolated the theorem boundary in a prefix containing a partial proof and preserved the root namespace of a local helper. Additional token and informal-text searches nominated candidates for review. These searches do not bound the number of reformulations elsewhere in the cache.

## Source and license provenance

| Test | Result |
|---|---|
| Cache license and source fields | 2,094 Apache-2.0 labels, zero MIT rows, zero CC-BY-SA-4.0 labels, zero STP source rows. The scoped builder reads the three contributing releases. Its optional fourth source contributed zero rows. |
| Workbook polarity | All 997 cache rows matched a pinned upstream ID and the extracted header under the builder’s trailing proof-wrapper rule. Each matched only `proved` tactic-step records. No matched `disproved` status. |
| FineLean identity | All 699 headers occurred verbatim at the matching difficulty in the first 25,000 rows of the public default parquet export. All matched `AoPs`. The source card declares Apache-2.0 and requires users to honor original licenses for referenced content. The cache supplies no per-row rights grant for this upstream material. |
| Goedel prompt type | All 398 exact headers occurred in `lean4_completion` records within the builder’s first 10,000 rows. The builder excludes `lean4_revision` prompts. Two Goedel rows also have identical headers in revision records, and one independently sourced Workbook row matches a revision header. |
| Statement rewriting | The builder applies no math-operator or lemma migration shim. Exact source payloads reproduce the admitted headers with the documented Workbook proof-wrapper normalization. It does use regexes for declaration extraction, strips preambles, and can inject `open Real Nat BigOperators`. In 43 rows its stored theorem name differs from the declaration name read from the header. |

The frozen targets contain no whole-token `STP`, `CC-BY-SA-4.0`, `disproved` or `lean4_revision` strings. The Goedel headers shared with revision records are row 1824 `lean_workbook_plus_81966` (public completion offset 356, revision offset 6606) and row 1921 `OMR_problem_65411` (629 and 8692). Workbook row 740 `lean_workbook_plus_6482` matches revision offset 2919. These are zero-based offsets in Goedel’s first public shard. The evidence supports zero selected revision prompts and disproves any broader assertion that their theorem texts are absent from the revision subset. The cache omits upstream row IDs, release pins and inherited license evidence. Accordingly **pure row-level Apache-2.0/MIT provenance remains unverified**. [Workbook release](https://huggingface.co/datasets/internlm/Lean-Workbook/tree/2e066e310b2c6d2c27616927ae131f82901c8f1c) · [FineLean license and usage notice](https://huggingface.co/datasets/m-a-p/FineLeanCorpus/blob/e32e721f08698ffc2821af8b8248000b0464318e/README.md) · [FineLean default export](https://huggingface.co/datasets/m-a-p/FineLeanCorpus/tree/e2c94a849e0d0f231a467c2d5bcccdbc83dc068d/default/train) · [Goedel release](https://huggingface.co/datasets/Goedel-LM/RL_dataset_V2/tree/5c99dce377f387bd271d726f205e69380b792a9d) · [Cache builder](/mnt/rsi-lab/work/f01_heavy_train/build_ei1_mega_apache_cache_cpu.py)

The two local public-benchmark exports and two authorized dev inputs are identified by their full-file hashes below. [Local miniF2F prefixes](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15/Base_minif2f_v2s_test.jsonl) · [Local ProofNet prefixes](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15/Base_proofnet_verified.jsonl) · [Clean dev manifest](/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json) · [P2 dev roster](/mnt/rsi-lab/work/path2_pilot/pilot_v3/p2_v3_exclusive_dev_roster.json)

## Reproduction fingerprints

| Input | SHA-256 |
|---|---|
| Lean 4.34.1 executable | `e8baaa71855a616dc351028f3ad2200051b0671f423a1696a100e809302d5550` |
| Mathlib `Data/Fin/Tuple/Basic.olean` | `3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2` |
| all327 dev manifest | `d921b32ac5747accd8ec6bfde77f4133543e0573da2ddb230c42f6dfae9b674e` |
| P2 exclusive dev roster | `bbbf8569a8e1f0c5ecc840b105678176b6e29b5bd151d830b0c4619077173af2` |
| Local miniF2F test export | `686774eaae6fecf425deefce2dfd6e07b8f660dbe418404868a6495597f7b0a0` |
| Local ProofNet export | `b83cd6df5501074f2ce38976b67a0327505db741a60d420174457ef0863ce360` |
| Public v2s JSONL | `c22f9f7fbd72fda095c0284a891d97bd97b3e48ed413ac518de7fca49d5fcaa5` |
| Workbook `wkbk_1009.parquet` | `80275c48d2ec0f989aadb248380f37b9da5131c48a17a7a92898f760c2c663f2` |
| Goedel first parquet shard | `419326d2318a411335d5906408fa837ba2252d1c7c220e3de6530bd66618491a` |

## Appendix · Lean contradiction certificates

The following source was replayed on the pinned Mathlib environment with `lean -j1 --stdin`. The number in each declaration name is its zero-based frozen cache index.

```lean
import Mathlib
set_option autoImplicit false
set_option linter.all false
section
open Real Nat BigOperators
theorem auditCert468 (x y z : ℝ) (h : x ≤ 0 ∧ y ≤ 0 ∧ z ≤ 0 ∧ x * y * z = 1) : False := by
  obtain ⟨hx, hy, hz, hp⟩ := h
  have hh := mul_nonpos_of_nonneg_of_nonpos (mul_nonneg_of_nonpos_of_nonpos hx hy) hz
  linarith
#print axioms auditCert468
end
section
open Real Nat BigOperators
theorem auditCert482 (h : 2 * Real.sqrt 6 + 5 = 10) : False := by
  have hs : (Real.sqrt 6)^2 = 6 := Real.sq_sqrt (by norm_num)
  have he : Real.sqrt 6 = 5 / 2 := by linarith
  rw [he] at hs
  norm_num at hs
#print axioms auditCert482
end
section
open Real Nat BigOperators
theorem auditCert505 (a b c : ℝ) (ha : a > 0) (hb : b > 0) (hc : c > 0) (habc : a * b * c = 1) (h : a^2 + b^2 + c^2 = 1) : False := by
  have below (x y z : ℝ) (hy : 0 < y) (hs : x^2 + y^2 + z^2 = 1) : x < 1 := by
    nlinarith [sq_pos_of_pos hy, sq_nonneg z, sq_nonneg (x-1)]
  have A := below a b c hb h
  have B := below b c a hc (by linarith)
  have C := below c a b ha (by linarith)
  have AB : a*b < 1 := by nlinarith [mul_pos (sub_pos.mpr A) hb]
  nlinarith [mul_pos (sub_pos.mpr AB) hc]
#print axioms auditCert505
end
section
open Real Nat BigOperators
theorem auditCert527 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a * b * c = 1) (hab : a^2 + b^2 + c^2 = 1) : False := by
  have below (x y z : ℝ) (hy : 0 < y) (hs : x^2 + y^2 + z^2 = 1) : x < 1 := by
    nlinarith [sq_pos_of_pos hy, sq_nonneg z, sq_nonneg (x-1)]
  have A := below a b c hb hab
  have B := below b c a hc (by linarith)
  have C := below c a b ha (by linarith)
  have AB : a*b < 1 := by nlinarith [mul_pos (sub_pos.mpr A) hb]
  nlinarith [mul_pos (sub_pos.mpr AB) hc]
#print axioms auditCert527
end
section
open Real Nat BigOperators
theorem auditCert789 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a * b * c = 1) (h : (1 / (a^2 + 1)) + (1 / (b^2 + 1)) + (1 / (c^2 + 1)) = 2) : False := by
  have A : a^2 + 1 ≠ 0 := by positivity
  have B : b^2 + 1 ≠ 0 := by positivity
  have C : c^2 + 1 ≠ 0 := by positivity
  field_simp [A,B,C] at h
  have hp : (a*b*c)^2 = 1 := by rw [habc]; norm_num
  nlinarith [sq_nonneg (a*b), sq_nonneg (a*c), sq_nonneg (b*c)]
#print axioms auditCert789
end
section
open Real Nat BigOperators
theorem auditCert871 (a b c : ℝ) (h : a + b + c = 0) (h' : a * b + b * c + c * a = 3 / 2) : False := by
  have hh : (a + b + c)^2 = 0 := by rw [h]; norm_num
  nlinarith [sq_nonneg a, sq_nonneg b, sq_nonneg c]
#print axioms auditCert871
end
section
open Real Nat BigOperators
theorem auditCert929 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a * b * c = 1) (h : a^2 + b^2 + c^2 = 1) : False := by
  have below (x y z : ℝ) (hy : 0 < y) (hs : x^2 + y^2 + z^2 = 1) : x < 1 := by
    nlinarith [sq_pos_of_pos hy, sq_nonneg z, sq_nonneg (x-1)]
  have A := below a b c hb h
  have B := below b c a hc (by linarith)
  have C := below c a b ha (by linarith)
  have AB : a*b < 1 := by nlinarith [mul_pos (sub_pos.mpr A) hb]
  nlinarith [mul_pos (sub_pos.mpr AB) hc]
#print axioms auditCert929
end
section
open Real Nat BigOperators
theorem auditCert1385 (a b c : ℝ) (h₀ : a > 0) (h₁ : b > 0) (h₂ : c > 0)
    (h₃ : a^2 + b^2 = c^2) (h₄ : a + b + c = 60) (h₅ : (1 / 2) * a * b = 12 * c) : False := by
  have hs : (a+b)^2 = (60-c)^2 := by rw [show a+b = 60-c by linarith]
  have hc : c = 150 / 7 := by nlinarith
  rw [hc] at *
  nlinarith [sq_nonneg (a-b)]
#print axioms auditCert1385
end
section
open BigOperators Real Nat Topology Rat
theorem auditCert1714  (a b c d : ℝ)
  (h₀ : 0 < a ∧ 0 < b ∧ 0 < c ∧ 0 < d)
  (h₁ : a + b + c + d = 1)
  (h₂ : a * b * c * d = 1 / 64) : False := by
  obtain ⟨ha,hb,hc,hd⟩ := h₀
  have ab : 4*(a*b) ≤ (a+b)^2 := by nlinarith [sq_nonneg (a-b)]
  have cd : 4*(c*d) ≤ (c+d)^2 := by nlinarith [sq_nonneg (c-d)]
  have H := mul_le_mul ab cd (by positivity : 0 ≤ 4*(c*d)) (sq_nonneg (a+b))
  have hs : (a+b+(c+d))^2 = 1 := by rw [show a+b+(c+d) = 1 by linarith]; norm_num
  have uv : (a+b)*(c+d) ≤ 1/4 := by nlinarith [sq_nonneg ((a+b)-(c+d))]
  have z : 0 ≤ (1/4 - (a+b)*(c+d)) * (1/4 + (a+b)*(c+d)) :=
    mul_nonneg (sub_nonneg.mpr uv) (by positivity)
  nlinarith only [z, H, h₂]
#print axioms auditCert1714
end
section
open BigOperators Real Nat Topology Rat
theorem auditCert1848  (a b c d : ℤ)
  (h₀ : 0 < d)
  (h₁ : 0 ≤ b)
  (h₂ : 0 ≤ c)
  (h₃ : 0 ≤ a)
  (h₄ : a * d = 4 * Real.sqrt 3)
  (h₅ : b * d = 3 * Real.sqrt 2)
  (h₆ : c * d = 2 * Real.sqrt 2)
  (h₇ : 0 < d) : False := by
  have lo : (4:ℝ)/3 < Real.sqrt 2 := (Real.lt_sqrt (by norm_num)).2 (by norm_num)
  have hi : Real.sqrt 2 < (5:ℝ)/3 := (Real.sqrt_lt' (by norm_num)).2 (by norm_num)
  have hL : (4:ℝ) < (b:ℝ) * (d:ℝ) := by linarith [h₅]
  have hU : (b:ℝ) * (d:ℝ) < 5 := by linarith [h₅]
  have IL : (4:ℤ) < b*d := by exact_mod_cast hL
  have IU : b*d < (5:ℤ) := by exact_mod_cast hU
  omega
#print axioms auditCert1848
end
section
open BigOperators Real Nat Topology Rat
theorem auditCert1876  (a b m n : ℝ)
  (h₀ : 0 < m ∧ 0 < n)
  (h₁ : m + n = 1)
  (h₂ : a ≠ 0 ∧ b ≠ 0)
  (h₃ : a * b ≠ 0)
  (h₄ : (a + b) / 3 = m * a)
  (h₅ : (a + b) / 3 = n * b) : False := by
  have hb : (3*m-1)*a = b := by linarith [h₄]
  have he : (3*n-1)*((3*m-1)*a) = a := by rw [hb]; linarith [h₅]
  have hz : a*(9*m*n-3*m-3*n) = 0 := by nlinarith only [he]
  have hz' := (mul_eq_zero.mp hz).resolve_left h₂.1
  have hs : (m+n)^2 = 1 := by rw [h₁]; norm_num
  nlinarith [sq_nonneg (m-n)]
#print axioms auditCert1876
end
section
open BigOperators Real Nat Topology Rat
theorem auditCert2012 (a b h_a h_b γ : ℝ) (hx: 0 < a ∧ 0 < b ∧ 0 < h_a ∧ 0 < h_b ∧ 0 < γ) (hab: a = h_b / Real.sin γ) (hbc: b = h_a / Real.sin γ) (hγ: γ = Real.arcsin (Real.sqrt (h_a^2 + h_b^2 - a^2 - b^2) / (a * b))) : False := by
  by_cases hs : Real.sin γ = 0
  · simp [hs] at hab
    linarith [hx.1]
  have h1 := (eq_div_iff hs).mp hab
  have h2 := (eq_div_iff hs).mp hbc
  have ss : (Real.sin γ)^2 ≤ 1 := by nlinarith [Real.sin_sq_add_cos_sq γ, sq_nonneg (Real.cos γ)]
  have hh : h_a^2 + h_b^2 - a^2 - b^2 ≤ 0 := by
    rw [← h1, ← h2]
    nlinarith [mul_nonneg (sq_nonneg a) (sub_nonneg.mpr ss), mul_nonneg (sq_nonneg b) (sub_nonneg.mpr ss)]
  rw [Real.sqrt_eq_zero_of_nonpos hh] at hγ
  simp at hγ
  linarith [hx.2.2.2.2]
#print axioms auditCert2012
end
```

Report body SHA-256 (all preceding bytes through the closing code fence and its newline)  `df2f4ecda1cc1354f23bbe57366ebc6cd7a6164ba019ead837d743049e4c0698`.
