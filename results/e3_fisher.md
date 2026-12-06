# E3 rule-level claims: Fisher exact test (pre-registered) and CMH by person (sensitivity)

Test persons 4-10. Violation = rule score > deployed threshold (literature value, or Youden threshold fitted on dev persons 1-3 of the same input, exactly as eval/e3_correctness.py). Two-sided Fisher exact test on the pooled 2x2 table; Holm adjustment across the 6 exercises of each input. "Supported" = p < 0.05 and violation rate in incorrect reps > in correct reps (pre-registered rule, raw p). CMH = Cochran-Mantel-Haenszel test stratified by person, no continuity correction (sensitivity analysis for clustering of reps in persons; not pre-registered); "by CMH" counts = CMH p < 0.05 and Mantel-Haenszel OR > 1.

## mocap3d

| Exercise | rule (kind) | thr | viol/incorrect | viol/correct | rate inc | rate cor | OR | p | p Holm | supported | CMH OR | CMH p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ex1 arm abduction | keep_body_still (calibrated) | 4.198 | 49/58 | 39/56 | 0.84 | 0.70 | 2.37 | 0.075 | 0.225 | no | 3.02 | 0.034 |
| Ex2 arm VW | full_arm_raise (calibrated) | -0.865 | 43/77 | 40/58 | 0.56 | 0.69 | 0.57 | 0.153 | 0.307 | no | 1.28 | 0.575 |
| Ex3 push-up | straight_body_line (literature) | 0.000 | 30/34 | 13/25 | 0.88 | 0.52 | 6.92 | 0.003 | 0.015 | yes | inf | 4.4e-05 |
| Ex4 leg abduction | no_trunk_lean (calibrated) | 12.566 | 20/49 | 14/83 | 0.41 | 0.17 | 3.40 | 0.004 | 0.015 | yes | 5.71 | 0.00048 |
| Ex5 lunge | rear_knee_90 (literature) | 0.000 | 27/65 | 29/68 | 0.42 | 0.43 | 0.96 | 1.000 | 1.000 | no | 0.87 | 0.758 |
| Ex6 squat | knee_over_ankle (calibrated) | 0.704 | 37/44 | 15/78 | 0.84 | 0.19 | 22.20 | 2e-12 | 1.2e-11 | yes | 24.66 | 4.6e-11 |

Supported: 3/6 (raw p), 3/6 after Holm, 4/6 by CMH.

## mocap2d_c17

| Exercise | rule (kind) | thr | viol/incorrect | viol/correct | rate inc | rate cor | OR | p | p Holm | supported | CMH OR | CMH p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ex1 arm abduction | keep_body_still (calibrated) | 3.583 | 55/58 | 45/56 | 0.95 | 0.80 | 4.48 | 0.023 | 0.069 | yes | 4.79 | 0.013 |
| Ex2 arm VW | full_arm_raise (calibrated) | -0.897 | 27/77 | 24/58 | 0.35 | 0.41 | 0.77 | 0.478 | 0.519 | no | 1.25 | 0.624 |
| Ex3 push-up | straight_body_line (literature) | 0.000 | 28/34 | 7/25 | 0.82 | 0.28 | 12.00 | 4e-05 | 0.0002 | yes | inf | 1.4e-07 |
| Ex4 leg abduction | no_trunk_lean (calibrated) | 14.035 | 13/49 | 6/83 | 0.27 | 0.07 | 4.63 | 0.004 | 0.016 | yes | 11.22 | 0.00025 |
| Ex5 lunge | rear_knee_90 (literature) | 0.000 | 16/65 | 23/68 | 0.25 | 0.34 | 0.64 | 0.260 | 0.519 | no | 0.29 | 0.061 |
| Ex6 squat | knee_over_ankle (calibrated) | 0.555 | 26/44 | 13/78 | 0.59 | 0.17 | 7.22 | 2.3e-06 | 1.4e-05 | yes | 4.78 | 2.9e-05 |

Supported: 4/6 (raw p), 3/6 after Holm, 4/6 by CMH.

## mocap2d_c18

| Exercise | rule (kind) | thr | viol/incorrect | viol/correct | rate inc | rate cor | OR | p | p Holm | supported | CMH OR | CMH p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ex1 arm abduction | keep_body_still (calibrated) | 3.758 | 19/58 | 18/56 | 0.33 | 0.32 | 1.03 | 1.000 | 1.000 | no | 1.02 | 0.953 |
| Ex2 arm VW | full_arm_raise (calibrated) | -0.955 | 44/77 | 31/58 | 0.57 | 0.53 | 1.16 | 0.728 | 1.000 | no | 2.50 | 0.016 |
| Ex3 push-up | straight_body_line (literature) | 0.000 | 19/34 | 0/25 | 0.56 | 0.00 | inf | 1.8e-06 | 7.1e-06 | yes | inf | 2.7e-08 |
| Ex4 leg abduction | no_trunk_lean (calibrated) | 5.454 | 42/49 | 35/83 | 0.86 | 0.42 | 8.23 | 5.9e-07 | 3e-06 | yes | 34.35 | 1.1e-08 |
| Ex5 lunge | rear_knee_90 (literature) | 0.000 | 14/65 | 24/68 | 0.22 | 0.35 | 0.50 | 0.088 | 0.263 | no | 0.31 | 0.019 |
| Ex6 squat | knee_over_ankle (calibrated) | 0.633 | 29/44 | 11/78 | 0.66 | 0.14 | 11.78 | 1.2e-08 | 7.5e-08 | yes | 7.17 | 7.3e-07 |

Supported: 3/6 (raw p), 3/6 after Holm, 4/6 by CMH.

## mp_c17

| Exercise | rule (kind) | thr | viol/incorrect | viol/correct | rate inc | rate cor | OR | p | p Holm | supported | CMH OR | CMH p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ex1 arm abduction | keep_body_still (calibrated) | 5.242 | 31/58 | 20/56 | 0.53 | 0.36 | 2.07 | 0.063 | 0.251 | no | 4.31 | 0.008 |
| Ex2 arm VW | full_arm_raise (calibrated) | -0.901 | 23/77 | 24/58 | 0.30 | 0.41 | 0.60 | 0.202 | 0.251 | no | 0.86 | 0.714 |
| Ex3 push-up | straight_body_line (literature) | 0.000 | 24/34 | 12/25 | 0.71 | 0.48 | 2.60 | 0.107 | 0.251 | no | inf | 3.3e-05 |
| Ex4 leg abduction | no_trunk_lean (calibrated) | 13.980 | 28/49 | 8/83 | 0.57 | 0.10 | 12.50 | 6.8e-09 | 4.1e-08 | yes | 16.65 | 2.1e-09 |
| Ex5 lunge | rear_knee_90 (literature) | 0.000 | 29/65 | 41/68 | 0.45 | 0.60 | 0.53 | 0.084 | 0.251 | no | 0.34 | 0.017 |
| Ex6 squat | knee_over_ankle (calibrated) | 0.457 | 22/44 | 4/78 | 0.50 | 0.05 | 18.50 | 1.3e-08 | 6.4e-08 | yes | 16.62 | 1.2e-08 |

Supported: 2/6 (raw p), 2/6 after Holm, 4/6 by CMH.

## mp_c18

| Exercise | rule (kind) | thr | viol/incorrect | viol/correct | rate inc | rate cor | OR | p | p Holm | supported | CMH OR | CMH p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ex1 arm abduction | keep_body_still (calibrated) | 2.209 | 41/58 | 28/56 | 0.71 | 0.50 | 2.41 | 0.035 | 0.104 | yes | 2.62 | 0.020 |
| Ex2 arm VW | full_arm_raise (calibrated) | -0.944 | 35/77 | 25/58 | 0.45 | 0.43 | 1.10 | 0.862 | 0.862 | no | 1.70 | 0.110 |
| Ex3 push-up | straight_body_line (literature) | 0.000 | 10/34 | 0/25 | 0.29 | 0.00 | inf | 0.003 | 0.013 | yes | inf | 9.4e-05 |
| Ex4 leg abduction | no_trunk_lean (calibrated) | 12.101 | 23/49 | 12/83 | 0.47 | 0.14 | 5.23 | 7.8e-05 | 0.00047 | yes | 7.10 | 4.4e-05 |
| Ex5 lunge | rear_knee_90 (literature) | 0.000 | 21/65 | 29/68 | 0.32 | 0.43 | 0.64 | 0.283 | 0.565 | no | 0.34 | 0.057 |
| Ex6 squat | knee_over_ankle (calibrated) | 0.559 | 20/44 | 10/78 | 0.45 | 0.13 | 5.67 | 0.00013 | 0.00065 | yes | 10.02 | 5.2e-06 |

Supported: 4/6 (raw p), 3/6 after Holm, 4/6 by CMH.

