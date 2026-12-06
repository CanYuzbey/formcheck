# Amendment 4, item 2: lunge rule front_knee_over_ankle (dev persons), EXPLORATORY

Designed after the original test results were known. The frozen results in results/SUMMARY.md are unchanged.
old = frozen rear_knee_90 (literature threshold 90 deg); new = front-shin lean, threshold fitted on dev persons 2 and 3. Same reps for both. 95% CI: person bootstrap, 2,000 resamples, seed 0.

## Fixed threshold (primary arm)

| input | reps (incorrect) | within-person AUROC old | within-person AUROC new | difference [95% CI] | sens / spec old | sens new | spec new | threshold new (deg) | Fisher OR, p | supported | CMH OR, p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| mocap_3d | 41 (31) | 0.77 [0.77, 0.77] | 1.00 [1.00, 1.00] | 0.23 [0.23, 0.23] | 0.58 / 1.00 | 0.61 [0.43, 1.00] | 1.00 [1.00, 1.00] | 31.5 | inf, <0.001 | yes | inf, <0.001 |
| mocap2d_c17 | 41 (31) | 0.52 [0.52, 0.52] | 0.85 [0.85, 0.85] | 0.33 [0.33, 0.33] | 0.29 / 1.00 | 0.32 [0.24, 0.50] | 1.00 [1.00, 1.00] | 30.3 | inf, 0.084 | no | inf, 0.012 |
| mocap2d_c18 | 41 (31) | 0.41 [0.41, 0.41] | 0.99 [0.99, 0.99] | 0.58 [0.58, 0.58] | 0.52 / 1.00 | 0.61 [0.48, 0.90] | 1.00 [1.00, 1.00] | 22.0 | inf, <0.001 | yes | inf, <0.001 |
| mp_c17 | 41 (31) | 0.55 [0.55, 0.55] | 0.58 [0.58, 0.58] | 0.03 [0.03, 0.03] | 0.42 / 0.90 | 0.61 [0.43, 1.00] | 0.50 [0.50, 0.50] | 8.0 | 1.58, 0.714 | no | inf, 0.012 |
| mp_c18 | 41 (31) | 0.56 [0.56, 0.56] | 0.57 [0.57, 0.57] | 0.01 [0.01, 0.01] | 0.77 / 1.00 | 0.84 [0.76, 1.00] | 0.50 [0.50, 0.50] | 9.2 | 5.2, 0.045 | yes | inf, 0.012 |
| mpworld_c17 | 41 (31) | 0.32 [0.32, 0.32] | 0.57 [0.57, 0.57] | 0.25 [0.25, 0.25] | 0.61 / 0.80 | 0.03 [0.00, 0.10] | 1.00 [1.00, 1.00] | 69.2 | inf, 1.000 | no | inf, 0.317 |
| mpworld_c18 | 41 (31) | 0.48 [0.48, 0.48] | 0.57 [0.57, 0.57] | 0.09 [0.09, 0.09] | 0.84 / 0.80 | 0.65 [0.52, 0.90] | 0.50 [0.50, 0.50] | 32.7 | 1.82, 0.472 | no | 9.0, 0.057 |

## New rule with per-video baseline of the first 3 reps (secondary arm)

before = new rule with the fixed threshold; after = new rule minus the per-video baseline. Calibration reps removed from both.

| input | reps (incorrect) | sens / spec before | sens / spec after | delta J [95% CI] | within-person AUROC before / after |
|---|---|---|---|---|---|
| mocap_3d | 35 (28) | 0.68 / 1.00 | 0.71 / 1.00 | 0.04 [0.00, 0.04] | 1.00 / 1.00 |
| mocap2d_c17 | 35 (28) | 0.36 / 1.00 | 0.36 / 1.00 | 0.00 [0.00, 0.00] | 0.79 / 0.79 |
| mocap2d_c18 | 35 (28) | 0.68 / 1.00 | 0.79 / 1.00 | 0.11 [0.10, 0.11] | 1.00 / 1.00 |
| mp_c17 | 35 (28) | 0.68 / 0.29 | 0.96 / 0.14 | 0.14 [-0.14, 0.14] | 0.40 / 0.40 |
| mp_c18 | 35 (28) | 0.82 / 0.71 | 1.00 / 0.71 | 0.18 [0.00, 0.18] | 0.71 / 0.71 |
| mpworld_c17 | 35 (28) | 0.04 / 1.00 | 0.93 / 0.14 | 0.04 [0.04, 0.04] | 0.40 / 0.40 |
| mpworld_c18 | 35 (28) | 0.61 / 0.71 | 0.96 / 0.71 | 0.36 [0.00, 0.36] | 0.70 / 0.70 |
