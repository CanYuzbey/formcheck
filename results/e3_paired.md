# E3 paired input comparison (EXPLORATORY, not pre-registered)

Difference in within-person AUROC of the rule score between two inputs on the same test reps (persons 4-10; rows matched on video, start, end). 95% CI: person bootstrap, 2,000 resamples, seed 0; persons resampled once per replicate and shared by both inputs and all 6 exercises. "boot <0 / >0" = share of replicates with difference below / above 0 (descriptive, not a test).

## mp_c17 - mocap2d_c17  (695 matched test reps)

| Exercise | AUROC mp_c17 | AUROC mocap2d_c17 | difference | 95% CI | boot <0 / >0 |
|---|---|---|---|---|---|
| Ex1 arm abduction | 0.599 | 0.687 | -0.088 | [-0.297, +0.064] | 0.850 / 0.146 |
| Ex2 arm VW | 0.486 | 0.443 | +0.043 | [-0.014, +0.103] | 0.096 / 0.902 |
| Ex3 push-up | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | 0.000 / 0.000 |
| Ex4 leg abduction | 0.840 | 0.849 | -0.010 | [-0.076, +0.047] | 0.578 / 0.407 |
| Ex5 lunge | 0.398 | 0.446 | -0.048 | [-0.243, +0.109] | 0.693 / 0.304 |
| Ex6 squat | 0.791 | 0.740 | +0.050 | [-0.018, +0.134] | 0.089 / 0.898 |
| **Mean of 6** | 0.686 | 0.694 | -0.009 | [-0.073, +0.051] | 0.623 / 0.378 |

## mp_c18 - mocap2d_c18  (695 matched test reps)

| Exercise | AUROC mp_c18 | AUROC mocap2d_c18 | difference | 95% CI | boot <0 / >0 |
|---|---|---|---|---|---|
| Ex1 arm abduction | 0.645 | 0.509 | +0.136 | [+0.044, +0.257] | 0.000 / 0.999 |
| Ex2 arm VW | 0.557 | 0.543 | +0.013 | [-0.035, +0.069] | 0.284 / 0.694 |
| Ex3 push-up | 0.942 | 1.000 | -0.058 | [-0.170, +0.000] | 0.900 / 0.000 |
| Ex4 leg abduction | 0.771 | 0.848 | -0.076 | [-0.159, -0.004] | 0.978 / 0.021 |
| Ex5 lunge | 0.419 | 0.462 | -0.043 | [-0.105, +0.036] | 0.870 / 0.122 |
| Ex6 squat | 0.800 | 0.806 | -0.006 | [-0.044, +0.038] | 0.592 / 0.406 |
| **Mean of 6** | 0.689 | 0.695 | -0.006 | [-0.043, +0.023] | 0.588 / 0.412 |

## mocap2d_c17 - mocap3d  (695 matched test reps)

| Exercise | AUROC mocap2d_c17 | AUROC mocap3d | difference | 95% CI | boot <0 / >0 |
|---|---|---|---|---|---|
| Ex1 arm abduction | 0.687 | 0.758 | -0.071 | [-0.157, +0.000] | 0.971 / 0.025 |
| Ex2 arm VW | 0.443 | 0.501 | -0.057 | [-0.216, +0.089] | 0.751 / 0.247 |
| Ex3 push-up | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | 0.000 / 0.000 |
| Ex4 leg abduction | 0.849 | 0.859 | -0.010 | [-0.051, +0.031] | 0.658 / 0.312 |
| Ex5 lunge | 0.446 | 0.585 | -0.138 | [-0.314, +0.051] | 0.923 / 0.075 |
| Ex6 squat | 0.740 | 0.938 | -0.198 | [-0.475, +0.008] | 0.965 / 0.035 |
| **Mean of 6** | 0.694 | 0.773 | -0.079 | [-0.149, +0.007] | 0.968 / 0.033 |

## mocap2d_c18 - mocap3d  (695 matched test reps)

| Exercise | AUROC mocap2d_c18 | AUROC mocap3d | difference | 95% CI | boot <0 / >0 |
|---|---|---|---|---|---|
| Ex1 arm abduction | 0.509 | 0.758 | -0.249 | [-0.487, -0.080] | 0.999 / 0.002 |
| Ex2 arm VW | 0.543 | 0.501 | +0.043 | [-0.041, +0.101] | 0.128 / 0.863 |
| Ex3 push-up | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | 0.000 / 0.000 |
| Ex4 leg abduction | 0.848 | 0.859 | -0.011 | [-0.090, +0.059] | 0.591 / 0.394 |
| Ex5 lunge | 0.462 | 0.585 | -0.122 | [-0.206, -0.031] | 0.998 / 0.003 |
| Ex6 squat | 0.806 | 0.938 | -0.132 | [-0.214, -0.035] | 0.999 / 0.002 |
| **Mean of 6** | 0.695 | 0.773 | -0.079 | [-0.108, -0.057] | 1.000 / 0.000 |

