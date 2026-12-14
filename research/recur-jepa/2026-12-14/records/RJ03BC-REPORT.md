# RECUR-JEPA · RJ-03B and RJ-03C

Lean replay checked 3744 generated scripts.
Full panel.

Correct shorter openings per seed in float64. Ranges show the minimum and maximum across seeds. Each row reuses the same cases. The fixed rule has no seed variation.

## RJ-03B · Adaptive halting

The primary gap is 0.10 with a 16-step cap. Mean steps use this policy. A missed threshold falls back to the last step.

| Panel | Model | N | Last | 0.01 | 0.10 | 0.25 | 0.50 | Mean steps |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| detour | joint | 1152 | 576–584 | 1152 | 1152 | 1152 | 648–656 | 9.083 |
| detour | latent | 1152 | 592 | 1152 | 1152 | 1152 | 664 | 9.083 |
| detour | mismatch | 1152 | 280–304 | 280–304 | 280–304 | 280–304 | 280–304 | 16.0 |
| detour | rule | 1152 | 488 | 776 | 1152 | 1152 | 488 | 9.083 |
| detour | value | 1152 | 384–408 | 1152 | 1152 | 1152 | 456–480 | 9.083 |
| longer | joint | 192 | 0 | 192 | 192 | 192 | 192 | 11.875 |
| longer | latent | 192 | 0 | 192 | 192 | 192 | 192 | 11.875 |
| longer | mismatch | 192 | 192 | 192 | 192 | 192 | 192 | 16.0 |
| longer | rule | 192 | 96 | 192 | 192 | 192 | 132 | 11.875 |
| longer | value | 192 | 24–152 | 192 | 192 | 192 | 192 | 11.875 |
| paired | joint | 384 | 144 | 384 | 384 | 384 | 272 | 9.0 |
| paired | latent | 384 | 144 | 384 | 384 | 384 | 272 | 9.0 |
| paired | mismatch | 384 | 216–224 | 216–224 | 216–224 | 216–224 | 216–224 | 16.0 |
| paired | rule | 384 | 216 | 288 | 384 | 384 | 272 | 9.0 |
| paired | value | 384 | 120–136 | 384 | 384 | 384 | 232–240 | 9.0 |
| transfer | joint | 144 | 0 | 144 | 144 | 144 | 144 | 9.0 |
| transfer | latent | 144 | 0 | 144 | 144 | 144 | 144 | 9.0 |
| transfer | mismatch | 144 | 144 | 144 | 144 | 144 | 144 | 16.0 |
| transfer | rule | 144 | 72 | 144 | 144 | 144 | 144 | 9.0 |
| transfer | value | 144 | 0–32 | 144 | 144 | 144 | 144 | 9.0 |

## RJ-03C · Recurrent stability

The budget reference uses the known proof horizon. Last reads a fixed step, sum accumulates scores and absorb retains all probability at the fact.

| Panel | Model | N | Budget | Last 10 | Last 13 | Last 16 | Sum 16 | Absorb 13 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| detour | joint | 1152 | 1152 | 800 | 144 | 576–584 | 248 | 72–104 |
| detour | latent | 1152 | 1152 | 800 | 176 | 592 | 248 | 72–88 |
| detour | mismatch | 1152 | 288 | 320–336 | 304–336 | 280–304 | 240–256 | 304–336 |
| detour | rule | 1152 | 1152 | 816 | 200 | 488 | 208 | 96 |
| detour | value | 1152 | 1152 | 816 | 104–120 | 384–408 | 272–280 | 88–112 |
| longer | joint | 192 | 192 | 156–160 | 144 | 0 | 192 | 192 |
| longer | latent | 192 | 192 | 160 | 144 | 0 | 192 | 192 |
| longer | mismatch | 192 | 192 | 192 | 192 | 192 | 192 | 192 |
| longer | rule | 192 | 192 | 96 | 156 | 96 | 192 | 192 |
| longer | value | 192 | 192 | 160–192 | 168 | 24–152 | 192 | 192 |
| paired | joint | 384 | 384 | 272 | 144 | 144 | 240 | 240 |
| paired | latent | 384 | 384 | 272 | 144 | 144 | 240 | 240 |
| paired | mismatch | 384 | 192 | 216–224 | 216–232 | 216–224 | 192 | 216–232 |
| paired | rule | 384 | 384 | 288 | 168 | 216 | 240 | 240 |
| paired | value | 384 | 384 | 288 | 144–152 | 120–136 | 240 | 240 |
| transfer | joint | 144 | 144 | 112 | 0 | 0 | 144 | 144 |
| transfer | latent | 144 | 144 | 112 | 0 | 0 | 144 | 144 |
| transfer | mismatch | 144 | 144 | 144 | 144 | 144 | 144 | 144 |
| transfer | rule | 144 | 144 | 120 | 72 | 72 | 144 | 144 |
| transfer | value | 144 | 144 | 128 | 16–40 | 0–32 | 144 | 144 |

The audit also computes full traces. Step counts describe policy work. No latency, GPU savings or general theorem-proving improvement is inferred.
Both scripts can prove the goal. Only the shorter one fits the generated budget. Lean checks proof validity where enabled. The distance comparison uses graph algorithms.
