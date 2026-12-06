# Amendment 4, candidate C: lunge front_knee_over_ankle, bottom-phase statistic (test persons), EXPLORATORY

Designed after the original test results and after the test run of candidate B were known. The frozen results in results/SUMMARY.md are unchanged. Same reps for all three rules. 95% CI: person bootstrap, 2,000 resamples, seed 0.

| input | reps (incorrect) | AUROC frozen rear_knee_90 | AUROC candidate B (per-rep max) | AUROC candidate C | C - frozen [95% CI] | C - B [95% CI] | sens C | spec C | threshold C (deg) | Fisher OR, p | supported | CMH OR, p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mp_c17 | 133 (65) | 0.40 [0.25, 0.53] | 0.67 [0.62, 0.72] | 0.69 [0.62, 0.74] | 0.29 [0.15, 0.45] | 0.02 [-0.02, 0.07] | 0.29 [0.13, 0.41] | 1.00 [1.00, 1.00] | 19.8 | inf, <0.001 | yes | inf, <0.001 |
| mp_c18 | 133 (65) | 0.42 [0.23, 0.56] | 0.68 [0.55, 0.82] | 0.92 [0.90, 0.96] | 0.50 [0.34, 0.70] | 0.24 [0.12, 0.37] | 0.91 [0.85, 0.97] | 0.65 [0.35, 0.90] | 10.2 | 18.03, <0.001 | yes | 49.24, <0.001 |
| mpworld_c17 | 133 (65) | 0.35 [0.21, 0.47] | 0.64 [0.48, 0.79] | 0.78 [0.64, 0.91] | 0.43 [0.23, 0.64] | 0.14 [0.05, 0.23] | 0.45 [0.27, 0.60] | 0.93 [0.82, 1.00] | 20.5 | 10.15, <0.001 | yes | 11.25, <0.001 |
| mpworld_c18 | 133 (65) | 0.38 [0.21, 0.52] | 0.72 [0.58, 0.84] | 0.95 [0.91, 0.97] | 0.56 [0.45, 0.71] | 0.23 [0.12, 0.37] | 0.77 [0.64, 0.88] | 0.93 [0.79, 1.00] | 22.8 | 42.0, <0.001 | yes | inf, <0.001 |
