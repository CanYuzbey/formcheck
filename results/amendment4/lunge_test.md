# Amendment 4, item 2: lunge rule front_knee_over_ankle (test persons), EXPLORATORY

Designed after the original test results were known. The frozen results in results/SUMMARY.md are unchanged.
old = frozen rear_knee_90 (literature threshold 90 deg); new = front-shin lean, threshold fitted on dev persons 2 and 3. Same reps for both. 95% CI: person bootstrap, 2,000 resamples, seed 0.

## Fixed threshold (primary arm)

| input | reps (incorrect) | within-person AUROC old | within-person AUROC new | difference [95% CI] | sens / spec old | sens new | spec new | threshold new (deg) | Fisher OR, p | supported | CMH OR, p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| mocap_3d | 133 (65) | 0.58 [0.33, 0.79] | 0.97 [0.93, 1.00] | 0.38 [0.19, 0.64] | 0.41 / 0.57 | 0.58 [0.23, 0.87] | 0.98 [0.96, 1.00] | 31.5 | 94.3, <0.001 | yes | 475.04, <0.001 |
| mocap2d_c17 | 133 (65) | 0.45 [0.31, 0.58] | 0.79 [0.73, 0.85] | 0.35 [0.22, 0.49] | 0.25 / 0.66 | 0.29 [0.10, 0.44] | 1.00 [1.00, 1.00] | 30.3 | inf, <0.001 | yes | inf, <0.001 |
| mocap2d_c18 | 133 (65) | 0.46 [0.27, 0.64] | 0.93 [0.88, 0.97] | 0.47 [0.29, 0.68] | 0.21 / 0.65 | 0.69 [0.50, 0.86] | 0.85 [0.64, 1.00] | 22.0 | 13.05, <0.001 | yes | 37.59, <0.001 |
| mp_c17 | 133 (65) | 0.40 [0.25, 0.53] | 0.67 [0.62, 0.72] | 0.27 [0.16, 0.43] | 0.45 / 0.40 | 0.60 [0.51, 0.73] | 0.57 [0.42, 0.75] | 8.0 | 2.02, 0.057 | no | 2.19, 0.035 |
| mp_c18 | 133 (65) | 0.42 [0.23, 0.56] | 0.68 [0.55, 0.82] | 0.26 [0.04, 0.50] | 0.32 / 0.57 | 0.98 [0.95, 1.00] | 0.15 [0.04, 0.26] | 9.2 | 11.03, 0.009 | yes | 11.83, 0.005 |
| mpworld_c17 | 133 (65) | 0.35 [0.21, 0.47] | 0.64 [0.48, 0.79] | 0.29 [0.07, 0.53] | 0.54 / 0.29 | 0.05 [0.00, 0.10] | 0.97 [0.94, 1.00] | 69.2 | 1.6, 0.676 | no | 1.62, 0.607 |
| mpworld_c18 | 133 (65) | 0.38 [0.21, 0.52] | 0.72 [0.58, 0.84] | 0.34 [0.11, 0.55] | 0.32 / 0.53 | 0.71 [0.57, 0.84] | 0.56 [0.46, 0.73] | 32.7 | 3.07, 0.003 | yes | 3.37, 0.001 |

## New rule with per-video baseline of the first 3 reps (secondary arm)

before = new rule with the fixed threshold; after = new rule minus the per-video baseline. Calibration reps removed from both.

| input | reps (incorrect) | sens / spec before | sens / spec after | delta J [95% CI] | within-person AUROC before / after |
|---|---|---|---|---|---|
| mocap_3d | 112 (61) | 0.62 / 0.98 | 0.85 / 0.96 | 0.21 [-0.00, 0.50] | 0.96 / 0.96 |
| mocap2d_c17 | 112 (61) | 0.31 / 1.00 | 0.34 / 0.96 | -0.01 [-0.11, 0.07] | 0.79 / 0.82 |
| mocap2d_c18 | 112 (61) | 0.69 / 0.84 | 0.84 / 0.37 | -0.32 [-0.55, -0.09] | 0.94 / 0.92 |
| mp_c17 | 112 (61) | 0.62 / 0.49 | 0.84 / 0.31 | 0.04 [-0.07, 0.14] | 0.62 / 0.65 |
| mp_c18 | 112 (61) | 0.98 / 0.10 | 1.00 / 0.00 | -0.08 [-0.14, -0.02] | 0.71 / 0.71 |
| mpworld_c17 | 112 (61) | 0.05 / 0.96 | 0.57 / 0.37 | -0.06 [-0.24, 0.16] | 0.67 / 0.67 |
| mpworld_c18 | 112 (61) | 0.70 / 0.59 | 0.98 / 0.04 | -0.27 [-0.47, -0.04] | 0.75 / 0.75 |
