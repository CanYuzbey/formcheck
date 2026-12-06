# Amendment 4, candidate C: lunge front_knee_over_ankle, bottom-phase statistic (dev persons), EXPLORATORY

Designed after the original test results and after the test run of candidate B were known. The frozen results in results/SUMMARY.md are unchanged. Same reps for all three rules. 95% CI: person bootstrap, 2,000 resamples, seed 0.

| input | reps (incorrect) | AUROC frozen rear_knee_90 | AUROC candidate B (per-rep max) | AUROC candidate C | C - frozen [95% CI] | C - B [95% CI] | sens C | spec C | threshold C (deg) | Fisher OR, p | supported | CMH OR, p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mp_c17 | 41 (31) | 0.55 [0.55, 0.55] | 0.58 [0.58, 0.58] | 0.86 [0.86, 0.86] | 0.31 [0.31, 0.31] | 0.28 [0.28, 0.28] | 0.32 [0.24, 0.50] | 1.00 [1.00, 1.00] | 19.8 | inf, 0.084 | no | inf, 0.012 |
| mp_c18 | 41 (31) | 0.56 [0.56, 0.56] | 0.57 [0.57, 0.57] | 0.98 [0.98, 0.98] | 0.42 [0.42, 0.42] | 0.41 [0.41, 0.41] | 0.58 [0.48, 0.80] | 1.00 [1.00, 1.00] | 10.2 | inf, 0.002 | yes | inf, <0.001 |
| mpworld_c17 | 41 (31) | 0.32 [0.32, 0.32] | 0.57 [0.57, 0.57] | 1.00 [1.00, 1.00] | 0.68 [0.68, 0.68] | 0.43 [0.43, 0.43] | 0.48 [0.24, 1.00] | 1.00 [1.00, 1.00] | 20.5 | inf, 0.007 | yes | inf, <0.001 |
| mpworld_c18 | 41 (31) | 0.48 [0.48, 0.48] | 0.57 [0.57, 0.57] | 0.91 [0.91, 0.91] | 0.43 [0.43, 0.43] | 0.34 [0.34, 0.34] | 0.42 [0.33, 0.60] | 1.00 [1.00, 1.00] | 22.8 | inf, 0.017 | yes | inf, 0.004 |
