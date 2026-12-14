# RJ-03B Adaptive Halting and RJ-03C Recurrent Stability

Is the best time to choose a proof branch also the last affordable step? These experiments reuse the six learned scalars and training procedure from [RJ-03](../rj03/README.md). They require Python and NumPy on CPU. A separate mode checks both generated proof scripts for every graph in Lean. No model download, GPU, Mathlib or paid service is needed.

[Measured results](../../research/recur-jepa/2026-12-14/records/RJ03BC-REPORT.md) · [Full evidence archive](../../research/recur-jepa/2026-12-14/records/RJ03BC-Lean-results.zip) · [Session index](../../research/recur-jepa/2026-12-14/README.md)

## Run both locally

From a clone that has the experiment branch, start at the repository root. In an existing clone you can use a new worktree to keep other changes separate.

```sh
git fetch origin recur/rj-03bc-halting-stability
git worktree add --detach ../recur-halting FETCH_HEAD
cd ../recur-halting
```

Use Python 3.12. On Linux or macOS create an environment with the following commands.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r recur_jepa/requirements.txt
```

On Windows PowerShell use the following commands. If activation is unavailable, replace `python` in subsequent commands with `.\.venv\Scripts\python.exe`.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r recur_jepa/requirements.txt
```

The commands below run from the same root on either platform. Choose a fresh output directory for each run. A nonzero exit indicates failure. Read the resulting REPORT.md and manifest.json together.

```sh
python -m recur_jepa.rj03bc smoke --out runs/bc-quick
python -m recur_jepa.rj03bc smoke --full-fixture --out runs/bc-full
python -m recur_jepa.rj03bc check --refit --out runs/bc-full
```

Use one study at a time with `--experiment rj03b` or `--experiment rj03c` on smoke or run. The default is both.

```sh
python -m recur_jepa.rj03bc smoke --experiment rj03b --out runs/halting
python -m recur_jepa.rj03bc smoke --experiment rj03c --out runs/stability
```

### Live Lean replay

Install [elan](https://lean-lang.org/install/) and the pinned compiler once. After setup, no network access is needed. A standalone compiler can be supplied with `--lean PATH`. Version and commit are checked before compilation. The default timeout per invocation is 900 seconds, adjustable with `--timeout`. A missing compiler, diagnostic or unexpected axiom report aborts the live run.

```sh
elan toolchain install leanprover/lean4:v4.34.1
python -m recur_jepa.rj03bc run --out runs/bc-live
python -m recur_jepa.rj03bc check --refit --out runs/bc-live
```

To inspect the generated theorem file before running, use `python -m recur_jepa.rj03bc prepare --out runs/bc-source`. This source preview needs only Python. Live runs regenerate the input from code. They never execute a supplied log or proof file.

### Recheck the archived run

```sh
python -m zipfile -e research/recur-jepa/2026-12-14/records/RJ03BC-Lean-results.zip runs/archive-bc
python -m recur_jepa.rj03bc check --refit --out runs/archive-bc/rj03bc-live
python -m unittest discover -s tests -p test_rj03bc.py -v
```

The exact refit check compares saved floats, choices and fitted weights. Use the pinned NumPy 2.2.6 and the same platform for bitwise comparisons. A different BLAS or platform can change the last digits. For an independent replication on another machine, use a fresh run. The optional compiler unit test uses the RJ03_TEST_LEAN environment variable. Archived checks validate the existing transcript. Only a new run invokes Lean again.

## Protocol

The full run fits the original early and later training stages, 60 updates each, on seeds 17, 29 and 43. It retains the continuation weights for joint, value-only, latent-only and mismatched-target controls, plus a single deterministic fixed rule. The two studies share fitted weights. Joint predictions use float64 and float32. The other arms use float64. Smoke uses seed 17 and the first 32 examples of each panel.

| Test set | Graphs | Families | Construction |
|---|---:|---:|---|
| transfer | 144 | 18 | Original 8–10 edge shorter paths |
| longer | 192 | 24 | 11–13 edges, shared trunks of length 4–6 |
| detour | 1,152 | 18 reused | An additional longer path to the cheaper option at every exclusive insertion point |
| paired | 384 | 12 new | One extra path on either side, with near and far insertions at matched depths |

Each graph has two provable openings. We choose the one with the shorter completion in the restricted grammar. Breadth-first search supplies the shortest witnesses. Independent topological distance calculations check both lengths. Detours must leave both distances unchanged. Lean checks the generated witnesses and axiom reports. This supplies evidence for the scripts, without proving global proof minimality or the halting policy. Repeated graph edits and seeds are correlated.

**RJ-03B.** Each opening starts with unit mass on its goal and follows the same learned transition. At each update, compare the two masses on the known fact. Stop the first time the absolute difference reaches 0.10. Use the last decision at step 16 if the gap never crosses. The online implementation removes completed rows from the active batch and checks every decision and stop time against the full trace. No path distance, budget, witness or correct label enters the halting rule. Report gaps 0.01, 0.25 and 0.50 as sensitivity checks. These settings were explored on the original panels before the paired extension.

**RJ-03C.** At each common depth from 1 to 32 compare the final mass, cumulative mass and a transition with only the fact row made absorbing. Record signed margins, ties, choice changes and adjacent strict sign reversals. The original horizon control reads at budget minus two, which equals the shortest distance by construction. It is labeled budget and has K=0 as a sentinel. The other policies never use that horizon. A right-minus-left score above 1e-8 selects the right opening. Ties go left.

## Output and limits

- curves.csv contains the model, seed, precision, panel, readout, cap, hits, strict losses, ties, margins, mean fact retention, policy steps and fallbacks. A flip involving a tie counts as a choice change only.
- decisions.csv records the target, distances, choices, early exit, first correct preference, first subsequent strict loss and margins at steps 10, 13 and 16 for the relevant studies. A blank first-event field indicates no such event.
- panel.jsonl, Paths.lean, models.json, manifest.json and checksums.json support reconstruction. A live run adds lean.log. The shared archive normalizes only the absolute file path in Lean diagnostics and recomputes its checksum.
- The full audit computes extra traces for comparison. The halting step count is a policy metric. It does not estimate elapsed-time savings. No F02-REC inference or training occurs.

For stronger tests, freeze thresholds, vary branch multiplicity independently of shortest distance, introduce conjunctions, and compare actual verified success under equal wall-time and verification budgets on new families.
