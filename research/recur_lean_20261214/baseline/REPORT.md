# RJ-02B · Lean-replayed synthetic panel

128 held-out states in 8 families. Each model saw 36,864 training examples over 48 epochs. Two fixed openings competed for one attempt per state. Seeds were [17, 29, 43].

| Input | Successor ranking | Predictive top-1 | Direct top-1 | Difference, pp [95%] | Both in pair | Patch over sham, pp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| raw | 84.4% | 91.4% | 60.7% | +30.7 [+27.6, +33.3] | 82.8% | +40.7 |
| tokens | 62.8% | 64.3% | 54.9% | +9.4 [+0.8, +16.4] | 37.5% | +15.9 |
| ast | 71.6% | 66.4% | 50.0% | +16.4 [+8.3, +24.7] | 40.6% | +18.8 |
| graph | 62.2% | 68.8% | 91.1% | -22.4 [-27.6, -18.0] | 41.7% | +19.5 |

A constant choice scored 50.0%. Comparing the required premise to the available fact symbolically scored 100.0%.

Top-1 measures the chosen opening followed by assumption using a frozen Lean replay table. The replay file checks each winning proof and the failure of the other candidate.

The interval resamples the eight held-out syntax families after averaging paired differences over seeds. The small, related families limit inference. A patch uses the edited partner state and measures a change in preference for its answer. It is a diagnostic only.

The panel tests two choices in propositional logic. It cannot establish open-ended proving ability, performance on miniF2F or a gain over F02-REC.
