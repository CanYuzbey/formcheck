# FormCheck: home physiotherapy form feedback from a phone camera (spec v0, 2026-12-06)

> Original spec written before evaluation; kept for transparency. Current method and results: README.md; deviations:
> docs/prereg.md amendments. Errors are marked inline with [not done] / [changed: ...] (2026-12-06).

## Problem
Physiotherapy (FTR) appointments in Turkish public hospitals are months away (Şikayetvar "fizik tedavi"
category; TTB 2026 survey: 95.7% of family physicians cannot find hospital slots for patients). [changed: "months away"
has no source; the TTB survey is about hospital appointments in general, always or sometimes]
Patients are sent home with a printed exercise sheet. Nobody checks whether a squat, lunge or arm raise
is done correctly between visits.

## Product core (no trained model in the product)
1. Off-the-shelf pose estimator (MediaPipe Pose Landmarker) on phone RGB video → 33 landmarks.
2. Joint angles (knee, hip, elbow, shoulder abduction, trunk lean, knee-over-toe, body line).
3. Repetition segmentation from the exercise's primary angle signal.
4. Per-repetition guideline rules (each threshold cites a source or is marked "calibrated on train subjects").
5. Feedback in plain Turkish + an "unsure, ask your physiotherapist" outcome when pose confidence is low. [changed: implemented
   only as a landmark-visibility gate (mean visibility < 0.5), not evaluated; no "unsure" outcome for a small margin]

## Evaluation (the hackathon's one requirement)
- E1 Pose validity: MediaPipe angles vs REHAB24-6 motion-capture ground truth, error in degrees,
  per exercise, camera (horizontal/vertical), view (front/profile), lighting.
- E2 Repetition counting: count error and temporal IoU vs REHAB24-6 Segmentation.csv.
- E3 Correctness: per-repetition correct/incorrect. Subject-disjoint (leave-one-subject-out). [changed: rules use a fixed
  split, dev persons 1-3 / test persons 4-10 (docs/prereg.md); LOSO only for one ML baseline]
  Report within-person AUROC (primary) and pooled AUROC, sensitivity/specificity at the deployed
  threshold, subject-bootstrap 95% CIs. Arms:
  a) guideline rules with literature thresholds (zero training),
  b) same rules, thresholds calibrated on training subjects,
  c) small ML baseline (logistic regression / gradient boosting on the same angle features),
  each on MediaPipe angles and on mocap angles (isolates pose-estimation error).
- E4 (if KIMORE available): Spearman ρ of rule score vs clinician TS (0-50), patients vs healthy. [not done: download failed]
- Known traps (cite arXiv 2610.01188 and rehab-shortcut-audit): pooled AUROC inflated by between-person
  differences; random-control design; seeds.

## Data
- REHAB24-6 (Zenodo 13305826, CC BY-NC 4.0): 10 healthy adults, 6 exercises, 2 RGB cameras, mocap,
  1,072 repetitions with correctness labels. Noncommercial → fine for the hackathon.
- KIMORE (univpm, free download, licence not stated): 78 people incl. 34 patients, clinician scores.

## Demo
Static web page (MediaPipe Tasks JS in the browser): opens the camera or a sample clip, overlays
skeleton + angles, counts reps, says "dizini biraz daha bük" etc. No install.

## Limitations to state
Healthy people simulating errors (REHAB24-6); patient data only for low-back exercises (KIMORE);
no Turkish home-camera validation; not a medical device.
