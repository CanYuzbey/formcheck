# Pre-registered evaluation protocol (prereg-v1), 2026-12-06

Written after inspecting only the file formats and label counts of REHAB24-6 (Segmentation.csv columns,
joint names, array shapes, per-person rep counts). No angle has been compared with a correctness label yet.

## Split
- Development persons: 1, 2, 3. Used to look at videos and angles, design rules and fit calibrated thresholds.
- Test persons: 4–10. Untouched until rules are frozen (commit tagged `rules-frozen`).
- Reps with mocap_erroneous = 1 are excluded from everything (15 reps).

## Outcome
Per-repetition label: incorrect = (correctness == 0). Score: higher = more likely incorrect.

## Primary metric
Within-person AUROC on test persons, per exercise and averaged over the 6 exercises, with a 95% CI
from a person-level bootstrap (2,000 resamples, seed 0).

## Secondary metrics
- Pooled AUROC.
- Sensitivity and specificity at the frozen decision threshold.
- Rep-count error and temporal IoU against Segmentation.csv.
- Angle MAE (°) of MediaPipe vs mocap, by exercise, camera (c17/c18), view (front/half-profile/profile) and lights.

## Arms
| Arm | Description | Training data |
|---|---|---|
| A | Literature thresholds, as written in docs/rules.md | none |
| B | Same rules, with thresholds that sources give only as a direction fitted on dev persons | dev |
| C | ML baseline: logistic regression and gradient boosting on the same per-rep angle features | (i) dev persons; (ii) leave-one-subject-out over test persons |

Each arm is run on (1) mocap angles and (2) MediaPipe angles from each camera.

## Rule-level claims
A rule's feedback text is reported as "supported" only if, on test persons, incorrect reps violate it more
often than correct reps (two-sided Fisher exact test, p < 0.05). Exploratory analyses are labelled as such.

## Amendments
Any change after the `prereg-v1` tag is listed here with date and reason.
