# Amendment 4 summary (exploratory, 2026-12-06)

Made after the original test results were known (docs/prereg.md, Amendment 4). The frozen results in
`results/SUMMARY.md` are unchanged and are repeated here in the "frozen" columns. Test persons 4-10, one run per
candidate. 95% CI: person bootstrap, 2,000 resamples, seed 0. J = sensitivity + specificity - 1.

## Candidate A: per-video baseline (median score of the first 3 reps in time), MediaPipe 2D, demo source camera

"frozen" = `results/SUMMARY.md`, all test reps. "before" = same frozen rule and threshold on the reps left after
removing the 3 calibration reps of each video. "after" = baseline-relative threshold fitted on dev persons.

| Exercise | camera | sens / spec frozen (all reps) | sens / spec before | sens / spec after | J before -> after | difference in J [95% CI] | within-person AUROC frozen (all reps) | within-person AUROC before / after (reduced set) |
|---|---|---|---|---|---|---|---|---|
| Ex1 arm abduction | 17 | 0.53 / 0.64 | 0.53 / 0.64 | 0.54 / 0.59 | 0.17 -> 0.13 | -0.03 [-0.24, 0.15] | 0.60 [0.46, 0.71] | 0.56 [0.42, 0.67] / 0.56 [0.42, 0.67] |
| Ex2 arm VW | 17 | 0.30 / 0.59 | 0.30 / 0.71 | 0.13 / 0.88 | 0.01 -> 0.01 | -0.00 [-0.21, 0.28] | 0.49 [0.38, 0.55] | 0.63 [0.52, 0.74] / 0.63 [0.52, 0.74] |
| Ex3 push-up | 17 | 0.71 / 0.52 | 0.77 / 0.60 | 0.77 / 1.00 | 0.37 -> 0.77 | +0.40 [0.08, 0.75] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] / 1.00 [1.00, 1.00] |
| Ex4 leg abduction | 17 | 0.57 / 0.90 | 0.57 / 0.90 | 0.63 / 0.84 | 0.47 -> 0.47 | -0.00 [-0.30, 0.22] | 0.84 [0.74, 0.96] | 0.85 [0.78, 0.95] / 0.86 [0.78, 0.96] |
| Ex5 lunge | 18 | 0.32 / 0.57 | 0.29 / 0.65 | 0.26 / 0.80 | -0.06 -> 0.07 | +0.12 [0.03, 0.23] | 0.42 [0.23, 0.56] | 0.50 [0.30, 0.68] / 0.50 [0.30, 0.68] |
| Ex6 squat | 18 | 0.46 / 0.87 | 0.46 / 0.83 | 0.64 / 0.73 | 0.29 -> 0.37 | +0.08 [-0.07, 0.19] | 0.80 [0.69, 0.93] | 0.81 [0.70, 0.93] / 0.81 [0.70, 0.93] |
| **Mean of 6** | | | | | **0.21 -> 0.30** | camera 17, all 6 exercises: +0.06 [-0.03, 0.14]; camera 18: +0.03 [-0.07, 0.12] | | |

Reading: no reliable gain overall. Push-up specificity is the one improvement whose interval excludes 0, and it rests
on 10 correct push-up reps in the evaluation set: 6 of 10 -> 10 of 10 not flagged, a change of 4 reps. The lunge row is
a rule at chance; its change means nothing. Squat trades specificity for sensitivity.

Notes. (1) The "before" AUROC differs from the frozen one because the first 3 reps of every video are removed (arm VW
0.49 -> 0.63, lunge 0.42 -> 0.50, on fewer reps). So in the test videos the first reps do not score like the later
correct reps for these two rules, which is a problem for any first-reps baseline. On dev persons the first 3 reps and
the later correct reps of the same video show no consistent difference (mixed signs, 1-7 videos per exercise). (2) The
Fisher and CMH tests of results/SUMMARY.md were not computed for the calibrated decision; they were not in the
specification written before the run.

## Candidate B: lunge rule, frozen `rear_knee_90` vs new `front_knee_over_ankle` (front-shin lean), fixed threshold

| input | within-person AUROC frozen | within-person AUROC new | difference [95% CI] | sens / spec frozen | sens / spec new | Fisher p, supported |
|---|---|---|---|---|---|---|
| mocap 3D | 0.58 [0.33, 0.79] | 0.97 [0.93, 1.00] | +0.38 [0.19, 0.64] | 0.41 / 0.57 | 0.58 / 0.98 | <0.001, yes |
| mocap 2D cam17 | 0.45 [0.31, 0.58] | 0.79 [0.73, 0.85] | +0.35 [0.22, 0.49] | 0.25 / 0.66 | 0.29 / 1.00 | <0.001, yes |
| mocap 2D cam18 | 0.46 [0.27, 0.64] | 0.93 [0.88, 0.97] | +0.47 [0.29, 0.68] | 0.21 / 0.65 | 0.69 / 0.85 | <0.001, yes |
| MediaPipe 2D cam17 | 0.40 [0.25, 0.53] | 0.67 [0.62, 0.72] | +0.27 [0.16, 0.43] | 0.45 / 0.40 | 0.60 / 0.57 | 0.057, no |
| MediaPipe 2D cam18 (demo camera) | 0.42 [0.23, 0.56] | 0.68 [0.55, 0.82] | +0.26 [0.04, 0.50] | 0.32 / 0.57 | 0.98 / 0.15 | 0.009, yes |
| MediaPipe 3D world cam17 | 0.35 [0.21, 0.47] | 0.64 [0.48, 0.79] | +0.29 [0.07, 0.53] | 0.54 / 0.29 | 0.05 / 0.97 | 0.676, no |
| MediaPipe 3D world cam18 | 0.38 [0.21, 0.52] | 0.72 [0.58, 0.84] | +0.34 [0.11, 0.55] | 0.32 / 0.53 | 0.71 / 0.56 | 0.003, yes |

Reading: the new rule ranks correctly on every input and nearly perfectly on mocap. On MediaPipe 2D from the demo
camera the dev-fitted threshold flags almost every rep (specificity 0.15), so the rule cannot be deployed as it is.
Full tables, the supervised calibration arm and the baseline arm of the new rule: `calib_test.md`, `lunge_test.md`.

## Candidate C: lunge `front_knee_over_ankle`, swap-proof bottom-phase statistic (MediaPipe only)

Score = median front-shin lean over the bottom of the rep, ignoring left/right per frame (docs/prereg.md 4.4). Chosen
on dev persons after candidate B's test result was known; one test-person run. Same 133 test reps for all three rules.

| input | within-person AUROC frozen `rear_knee_90` | candidate B (per-rep max) | candidate C | C - frozen [95% CI] | C - B [95% CI] | sens / spec frozen | sens C | spec C | Fisher p, supported |
|---|---|---|---|---|---|---|---|---|---|
| MediaPipe 2D cam17 | 0.40 [0.25, 0.53] | 0.67 [0.62, 0.72] | 0.69 [0.62, 0.74] | +0.29 [0.15, 0.45] | +0.02 [-0.02, 0.07] | 0.45 / 0.40 | 0.29 [0.13, 0.41] | 1.00 [1.00, 1.00] | <0.001, yes |
| MediaPipe 2D cam18 (demo camera) | 0.42 [0.23, 0.56] | 0.68 [0.55, 0.82] | 0.92 [0.90, 0.96] | +0.50 [0.34, 0.70] | +0.24 [0.12, 0.37] | 0.32 / 0.57 | 0.91 [0.85, 0.97] | 0.65 [0.35, 0.90] | <0.001, yes |
| MediaPipe 3D world cam17 | 0.35 [0.21, 0.47] | 0.64 [0.48, 0.79] | 0.78 [0.64, 0.91] | +0.43 [0.23, 0.64] | +0.14 [0.05, 0.23] | 0.54 / 0.29 | 0.45 [0.27, 0.60] | 0.93 [0.82, 1.00] | <0.001, yes |
| MediaPipe 3D world cam18 | 0.38 [0.21, 0.52] | 0.72 [0.58, 0.84] | 0.95 [0.91, 0.97] | +0.56 [0.45, 0.71] | +0.23 [0.12, 0.37] | 0.32 / 0.53 | 0.77 [0.64, 0.88] | 0.93 [0.79, 1.00] | <0.001, yes |

Reading: from the side view the lunge rule works on MediaPipe (0.42 -> 0.92 on the demo camera). From the front view
it does not improve on candidate B. Exploratory: the test persons had been used once before for this rule idea, the
threshold rests on one dev person, and the rule is not deployed.

## Item 3: arm abduction and arm VW (dev analysis only, no test-person run)

No candidate was good enough on dev persons to justify a test run, so there is no before/after table. The frozen
numbers stand: arm abduction 0.60 [0.46, 0.71] and arm VW 0.49 [0.38, 0.55] (MediaPipe 2D camera 17).

| Exercise | error of dev person 1 | dev person 2 | dev person 3 | frozen rule on dev mocap 3D (in-sample, per person) | frozen rule on test, mocap 3D / MediaPipe 2D cam17 | dev-trained LR baseline on test (published), mocap 3D / MediaPipe 2D cam17 |
|---|---|---|---|---|---|---|
| Arm abduction | raises the arm less | bends the elbow, moves the other arm | leans the trunk | 0.91, 0.98, 1.00 | 0.76 / 0.60 | 0.96 / 0.84 |
| Arm VW | lower V, leans | little difference | elbows bent in V, elbows drop in W | 0.96, 0.77, 1.00 | 0.50 / 0.49 | 0.83 / 0.78 |

Details and the candidates that failed on dev: docs/prereg.md 4.6, `arm_dev.txt`. Later, two candidates from a regression inspection were run once on test persons: see Item 3b below.

## Item 3b: arm candidates D and E (one test-person run, 2026-12-06)

Both candidates were suggested by inspecting a dev-trained regression on dev persons only (approved by the user); each
is one hand-written feature with one threshold, and no model is deployed. Specification: docs/prereg.md 4.7
(committed before the run); result: 4.8. Test persons 4-9 (6 persons have these exercises). The frozen numbers are in
the "frozen" columns and are unchanged.

### Candidate D, arm abduction: `body_line_max` (maximum shoulder-hip-ankle angle) vs frozen `keep_body_still` (its range)

| input | within-person AUROC frozen | candidate D | D - frozen [95% CI] | sens / spec frozen (96 reps) | sens D with baseline | spec D with baseline | Youden J difference [95% CI] | Fisher p, supported |
|---|---|---|---|---|---|---|---|---|
| MediaPipe 2D cam17 (demo camera, primary) | 0.60 [0.46, 0.71] | 0.72 [0.62, 0.81] | +0.12 [0.002, 0.26] | 0.53 / 0.64 | 0.54 [0.32, 0.74] | 0.92 [0.87, 0.98] | +0.30 [0.10, 0.54] | <0.001, yes |
| MediaPipe 2D cam18 | 0.65 [0.60, 0.69] | 0.64 [0.56, 0.71] | -0.01 [-0.08, 0.08] | 0.70 / 0.51 | 0.81 [0.66, 0.95] | 0.41 [0.25, 0.60] | 0.00 [-0.07, 0.07] | 0.036, yes |
| Mocap 3D | 0.76 [0.64, 0.89] | 0.85 [0.76, 0.93] | +0.09 [0.02, 0.16] | 0.84 / 0.31 | 0.49 [0.22, 0.78] | 0.77 [0.53, 1.00] | +0.11 [-0.01, 0.24] | 0.011, yes |

AUROC columns: all 114 reps (58 incorrect). Sensitivity / specificity columns: the 96 reps (57 incorrect) after the 3
calibration reps of each video; D uses the per-video baseline of those 3 reps, the frozen rule its frozen threshold.
With a fixed threshold in degrees D is not usable (0.91 / 0.20 on camera 17). Post hoc, same 96 reps, camera 17: the frozen rule with the same baseline (candidate A) gives 0.54 / 0.59, so the baseline alone does not explain the gain. The baseline had already been run once on these reps (candidate A). With 6 persons the interval that touches 0 is not robust. Other inputs: no gain
(`arm_de_test.md`).

### Candidate E, arm VW: `not_rushed` (rep duration) vs frozen `full_arm_raise`

| | within-person AUROC frozen (MediaPipe 2D cam17) | candidate E | E - frozen [95% CI] | sens / spec frozen | sens E | spec E | Fisher p, supported |
|---|---|---|---|---|---|---|---|
| 135 reps (77 incorrect) | 0.49 [0.38, 0.55] | 0.63 [0.47, 0.79] | +0.14 [-0.01, 0.34] | 0.30 / 0.59 | 0.53 [0.28, 0.81] | 0.45 [0.20, 0.76] | 0.86, no |

Reading: D helped on the front camera only: the ranking gain is small and its interval touches 0, and the usable
gain is in specificity (0.64 -> 0.92) when a per-session baseline is used. It did not help on the side camera or on
world landmarks. E did not help: the tempo effect seen in the dev persons did not carry over. E is also not a
joint-angle rule and uses annotated rep boundaries.

## Item 4: MediaPipe 3D world landmarks minus MediaPipe 2D (paired re-analysis of frozen test scores, 2026-12-07)

Frozen rules and deployed thresholds; no new rule and no new test-person run. The point estimates are the frozen
ones from `results/SUMMARY.md` and were known beforehand; only the paired intervals are new (docs/prereg.md 4.9,
4.10; full table `world_vs_2d_test.md`). 6 test persons per exercise.

| Comparison | AUROC 2D (frozen) | AUROC world (frozen) | world - 2D [95% CI] | sens / spec 2D | sens / spec world | Youden J difference [95% CI] |
|---|---|---|---|---|---|---|
| Squat, camera 18 (demo camera, primary) | 0.80 | 0.85 | +0.05 [-0.01, +0.10] | 0.45 / 0.87 | 0.61 / 0.83 | +0.12 [-0.03, +0.27] |
| Squat, camera 17 | 0.79 | 0.83 | +0.04 [-0.15, +0.32] | 0.50 / 0.95 | 0.30 / 0.92 | -0.23 [-0.59, +0.03] |
| Mean of 6, camera 18 | 0.689 | 0.723 | +0.034 [+0.007, +0.070] | | | |
| Mean of 6, camera 17 | 0.686 | 0.680 | -0.006 [-0.088, +0.082] | | | |

Reading: world landmarks did not reliably help squat (interval includes 0). From the side camera there is a small
ranking gain over the 6 exercises; from the front camera none, and at the deployed thresholds world landmarks are
worse there (push-up specificity 0.52 -> 0.04, arm abduction J -0.20). On dev persons no per-frame variant of the
squat signal beat the frozen feature (`squat_dev.txt`), so no new squat rule was proposed.

## Item 5: rep counting, candidate G (relative threshold for the streaming counter; one test-person run, 2026-12-07)

Candidate: a movement counts as a rep if it exceeds max(frozen threshold, 0.3 x median height of the reps counted so
far in the set). frozen = the demo's streaming counter with its fixed threshold per exercise; these columns reproduce
`results/e2_stream.json` ("smoothed, min_depth (b)"). MediaPipe 2D, 38 sets, 7 test persons. docs/prereg.md 4.11,
4.12; full table `reps_test.md`.

| | count MAE frozen | candidate G | difference [95% CI] | full-video MAE frozen | candidate G | difference [95% CI] | sets improved / worse / same |
|---|---|---|---|---|---|---|---|
| Mean of 6, each exercise on its demo camera (primary) | 1.95 | 1.34 | -0.61 [-1.02, -0.25] | 2.21 | 1.55 | -0.66 [-1.10, -0.28] | 6 / 0 / 32 |
| Mean of 6, camera 17 | 2.79 | 2.23 | -0.56 [-0.90, -0.24] | 3.08 | 2.47 | -0.62 [-1.00, -0.27] | 5 / 1 / 32 |
| Mean of 6, camera 18 | 2.61 | 2.65 | +0.04 [-0.06, +0.14] | 2.71 | 2.75 | +0.04 [-0.06, +0.14] | 2 / 3 / 33 |

| Exercise on its demo camera | frozen threshold (deg) | count MAE frozen -> G | signed error | within 1 rep | sets improved / worse / same |
|---|---|---|---|---|---|
| Arm abduction (cam17) | 10 | 4.67 -> 1.17 | +4.67 -> +1.17 | 0.17 -> 0.83 | 5 / 0 / 1 |
| Arm VW (cam17) | 50 | 1.17 -> 1.17 | +1.17 -> +1.17 | 0.67 -> 0.67 | 0 / 0 / 6 |
| Push-up (cam17) | 50 | 2.00 -> 2.00 | -1.00 -> -1.00 | 0.50 -> 0.50 | 0 / 0 / 6 |
| Leg abduction (cam17) | 15 | 3.00 -> 3.00 | -2.14 -> -2.14 | 0.43 -> 0.43 | 0 / 0 / 7 |
| Lunge (cam18) | 25 | 0.86 -> 0.71 | +0.29 -> +0.14 | 0.86 -> 0.86 | 1 / 0 / 6 |
| Squat (cam18) | 20 | 0.00 -> 0.00 | 0.00 -> 0.00 | 1.00 -> 1.00 | 0 / 0 / 6 |

Reading: G helped on the demo cameras, and the gain is almost all arm abduction, where the frozen threshold of 10
degrees over-counts on new persons. The frozen table already shows 2.00 for the same counter at 20 degrees, so a
better-chosen fixed threshold would recover most of it. Post hoc from frozen numbers: arm abduction at 20 degrees and the rest as frozen gives a mean of 1.51 (frozen 1.95, G 1.34). Dev gave no evidence for the arm-abduction gain, and the frozen row was known before G was designed. G cannot fix under-counts (push-up, leg abduction) and made
arm abduction from the side camera slightly worse.
