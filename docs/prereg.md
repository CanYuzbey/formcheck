# Pre-registered evaluation protocol (prereg-v1), 2026-12-06

*Correction (2026-12-06, Amendment 3): "prereg-v1" and "rules-frozen" are names, not git tags; pushing the tags failed and
they do not exist. The record is the commit history: this protocol is commit `4cb38ae`, the rule freeze `3c8b0b1`.*

Written after inspecting only the file formats and label counts of REHAB24-6 (Segmentation.csv columns,
joint names, array shapes, per-person rep counts). No angle has been compared with a correctness label yet.

## Split
- Development persons: 1, 2, 3. Used to look at videos and angles, design rules and fit calibrated thresholds.
- Test persons: 4–10. Untouched until rules are frozen (commit `3c8b0b1`; planned tag `rules-frozen` was never created).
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
Any change after commit `4cb38ae` (originally written as "the `prereg-v1` tag"; the tag does not exist) is listed here with date and reason.

### Amendment 1 (2026-12-06, after rules-frozen, before any MediaPipe result was computed)
- **E3 extra inputs.** Besides mocap 3D and MediaPipe 2D (pre-registered), E3 is also run on mocap joints projected
  into each camera (`mocap2d_c17/c18`). This splits the "phone cost" into a 3D→2D projection part and a pose-estimation
  part. MediaPipe 3D world landmarks (`mpworld_*`) are run as an **exploratory** arm. Rules, literature thresholds and
  the calibration procedure are unchanged; calibrated thresholds are refit on dev persons for each input.
- **E2 details not fixed by v1.** One counting signal per exercise, chosen from the movement (arm abduction: working
  shoulder angle; arm VW: mean shoulder angle; push-up: mean elbow; leg abduction: working thigh–trunk angle; lunge:
  front knee; squat: mean knee). The only fitted parameter, minimum prominence, is chosen on dev persons from
  {10, 15, 20, 25, 30, 40, 50}° (ties → smallest). Primary counting window: 1 s before the first to 1 s after the last
  annotated rep (an app has explicit start/stop); full-video counts are also reported.
- **E2 rep boundaries (changed after seeing test IoU on mocap).** The first version of `segment_reps` cut each rep at
  the half-prominence crossing, which made reps much narrower than annotated reps (mean IoU about 0.2 on mocap test
  sets). Boundaries now sit at the lowest point between consecutive peaks (rest to rest). Peak detection, and therefore
  every count, is unchanged; only IoU is affected. We record that this change was made after seeing test-person IoU.
- **E1 details.** All persons are used (E1 has no fitted parameter). Frames inside annotated reps only. Visibility
  threshold 0.5 on all landmarks that define an angle. The MediaPipe "heavy" model comparison listed in PLAN.md was
  not run (time).

### Amendment 2 (2026-12-06, after the first full run of E1–E3 on test persons)
Everything below was added or changed after test-person results had been computed and seen. Rules, literature
thresholds, calibrated thresholds, the E2 offline counter and its parameters are unchanged; the E3 numbers did not
change.
- **Fisher exact test run late.** The pre-registered rule-level test (above) was missing from the first full run and
  was run afterwards (`eval/e3_fisher.py`), exactly as specified: deployed threshold as in `eval/e3_correctness.py`,
  pooled 2×2 table on test persons, two-sided, supported = p < 0.05 and higher violation rate in incorrect reps. This
  verdict is the primary rule-level result. Added, not pre-registered: Holm adjustment across the 6 exercises of each
  input, and a Cochran–Mantel–Haenszel test stratified by person as a sensitivity analysis (reps are clustered in
  persons, which the pooled test ignores). Pooled and stratified tests disagree for some rules (e.g. push-up,
  MediaPipe camera 17: not supported by pooled Fisher, p < 0.001 by CMH; lunge: stratified odds ratio < 1).
- **Paired input comparison (exploratory).** Person-bootstrap (2,000, seed 0) of the difference in within-person AUROC
  between inputs on the same reps (`eval/e3_paired.py`): MediaPipe − mocap 2D per camera, mocap 2D − mocap 3D. It
  replaces our earlier informal reading of the unpaired means ("MediaPipe adds almost nothing").
- **Streaming counter evaluation (exploratory).** The demo's browser counter was ported to Python
  (`src/formcheck/stream_reps.py`) and evaluated with the E2 protocol (`eval/e2_stream.py`). **Changed after seeing
  test-person numbers:** the first browser counter used the raw per-frame signal and had count MAE 8.68 on MediaPipe
  camera 18 (offline counter: 2.99). We then added a causal 0.3 s moving average and a 1.0 s minimum period (values
  fixed a priori from the offline method, not tuned) and re-selected only the minimum prominence on dev persons, from
  the same grid; the result is 2.61. Because the change was motivated by test numbers, the streaming counter's test
  error is optimistic.
- **JS↔Python parity check** (`tests/test_js_parity.py`): the demo's functions are run under Node on cached MediaPipe
  landmarks and compared with the Python pipeline. A verification of the code, not a new metric.
- **Demo changes (not evaluated).** Working-side selector (arm abduction, leg abduction, lunge); camera-placement
  guidance per exercise derived from what each rule measures (side view: squat, lunge, push-up; front view: leg
  abduction, arm abduction, arm VW); a note that thresholds were calibrated on camera 18 of the lab dataset and not
  tested on laptop or phone cameras; the sample clip labelled a favourable case. The browser now processes the sample
  clip frame by frame.
- **Reporting.** E2 full-video counts are shown next to the window counts in the summary, because the counting window
  is derived from the annotations. The E1 count column is renamed "angle-frames" (frames × angles).

### Amendment 3 (2026-12-06, after the first full results and a second audit)
Everything below was decided after all test-person results had been computed and seen. Rules, literature thresholds,
the calibration procedure and every E1-E3 number are unchanged.
- **Demo thresholds per exercise from the camera that matches the recommended view.** Until now the demo took every
  threshold, validation flag and counter parameter from camera 18. That was a mismatch: the demo told users to film arm
  abduction, arm VW and leg abduction from the front, but camera 18 sees the standing exercises from the side. We
  measured the view of each camera geometrically, from the ratio of image shoulder width to torso length in the mocap 2D
  projections (no correctness label used): camera 17 sees the standing exercises from the front (about 0.68-0.82) and
  the push-up from the side (0.29); camera 18 sees the standing exercises from the side (0.13-0.21) and the push-up
  head-on (0.95). The demo now uses camera 17 for arm abduction, arm VW, leg abduction and push-up, and camera 18 for
  lunge and squat (`eval/export_demo_config.py`, `SOURCE_CAMERA`). The mapping follows from the geometry and the
  recommended views, but we chose to make this change knowing the per-camera results, so it is not blind. Consequences:
  arm abduction is no longer validated (camera 17 within-person AUROC 0.60 [0.46, 0.71]) and gets no feedback in the
  demo; push-up is validated on camera 17 (1.00 [1.00, 1.00]) and now gets feedback.
- **Push-up camera 17 CI is degenerate.** The AUROC of 1.00 rests on 5 test persons with both classes (person 5: all 10
  push-up reps incorrect; person 7: no push-up data). Every one of the 5 is ranked perfectly, so every bootstrap resample
  gives 1.00 and the CI [1.00, 1.00] says nothing about uncertainty. At the literature threshold the rule flags 48% of
  correct push-up reps on camera 17 (sensitivity 0.71, specificity 0.52).
- **Rule source verification.** S3 (leg abduction, South Tees NHS "Hip abduction in standing") was checked: it says to
  keep the upper body straight and not lean. S4 (NHS shoulder leaflets; arm abduction "keep body still" and arm VW
  "full arm raise") could not be verified: the readable part of the cited WWL leaflet has no trunk-lean or "as far as
  comfortable" instruction, and the other pages checked have no matching cue. Both S4 rules are therefore labelled
  "common physiotherapy cue; cited leaflet wording could not be verified". S1, S2 and S5 were not re-checked. Details:
  `docs/rules.md`. The rules themselves are unchanged.
- **Pre-registration evidence.** The git tags `prereg-v1` and `rules-frozen` were never created (the tag push failed).
  The evidence is the commit order: `4cb38ae` (this protocol, 13:18:05 UTC), `3c8b0b1` (rules frozen, 13:19:50 UTC),
  `d5aadc5` (first test-person result, 13:21:03 UTC), all on 2026-12-06, minutes apart. Commit order shows the rules were
  committed before the first test result was committed; it cannot independently prove that test-person data were not
  inspected before the freeze.
- **Reproducibility.** The MediaPipe landmarks of all 130 videos are published as a GitHub release asset
  (`landmarks-v1`, `mp_full_landmarks.zip`, SHA-256 `496f624f9d0305ec5765fb8c2aea7feb53027d19d33cefe501c4e85426f3e9d5`,
  derived from REHAB24-6, CC BY-NC 4.0), so E1-E3 can be re-run without the videos and without running MediaPipe.

### Correction to Amendment 3 (2026-12-06, added after a third audit; Amendment 3 above is left as written)
Amendment 3 says camera 17 "sees the standing exercises from the front" and camera 18 "from the side", and the demo text,
README and Devpost text repeated that the source camera films each exercise from the recommended view. This is true for
only about half of the reps. The ratios were measured at the first rep of each video; 35 of the 64 videos contain two body
orientations, and 462 of the 1,057 reps are labelled half-profile in the dataset (`cam17_orientation`; the dataset page
says camera 18 is orthogonal to camera 17 and that half-profile is half-profile on both). Push-up is the exception (all 96
reps are profile). The geometry ratios quoted in Amendment 3 (0.68-0.82, 0.13-0.21, 0.29, 0.95) have no script or results
file in this repository. The sample clip (PM_105, squat, camera 18) consists of 11 reps that are all half-profile, not the
side view the demo asks users to film. The comment in `eval/export_demo_config.py` and the user-facing texts were corrected.
The choice of source camera itself is unchanged and, as Amendment 3 says, was made knowing the results.

### Amendment 4 (2026-12-06, exploratory and post hoc: made after all test-person results were seen)
Numbering note: the `demo-live` and `accuracy-exploration` work may add its own amendment; renumber when merging.
- **E3 split by view (`eval/e3_per_view.py`, `results/e3_per_view.md`).** Squat on MediaPipe camera 18 and leg abduction
  on camera 17 (the two standing-exercise rules the demo gives feedback for), test
  persons 4-10, deployed thresholds, split by the dataset's orientation label. No confidence intervals are claimed
  (61-69 reps per row, 6 persons per row); no primary number is replaced.

  | Rule, camera | View | Reps | Within-person AUROC | Sensitivity | Specificity |
  |---|---|---|---|---|---|
  | Squat, 18 | side view | 61 | 1.00 | 0.80 (16/20) | 0.76 (31/41) |
  | Squat, 18 | half-profile | 61 | 0.92 | 0.17 (4/24) | 1.00 (37/37) |
  | Squat, 18 | both (reported) | 122 | 0.80 | 0.45 (20/44) | 0.87 (68/78) |
  | Leg abduction, 17 | front view | 69 | 0.88 | 0.78 (21/27) | 0.86 (36/42) |
  | Leg abduction, 17 | half-profile | 63 | 0.95 | 0.32 (7/22) | 0.95 (39/41) |
  | Leg abduction, 17 | both (reported) | 132 | 0.84 | 0.57 (28/49) | 0.90 (75/83) |
- **Reading.** The low sensitivity at a fixed threshold has two causes, not one. People differ in baseline (squat, camera 18:
  median score of correct reps 0.285-0.486 across the 9 persons, 0.31-0.54 within the side view alone), and the view shifts
  scores (the median score of correct reps is lower in the half-profile block than in the side-view block in 8 of 9 persons,
  by 0.03-0.21; higher by 0.05 in person 8; all 9 persons including development persons 1-3).
- **Within-person AUROC is high inside each view** (0.88-1.00): the rule ranks reps well when the view is held fixed;
  the fixed threshold does not transfer between views.
- **Clip.** "5 of the 6 incorrect reps above every correct rep" holds inside the 11-rep demo clip only. The video's first five
  correct reps (side block, scores 0.39-0.43) score above four of those six incorrect reps (0.29, 0.36, 0.37, 0.37).
- **Demo gating (2026-12-06, a change toward the pre-registered protocol).** "Rule-level claims" says feedback text is
  supported only if the Fisher test passes, but the demo's `validated` flag used only the AUROC CI lower bound > 0.5.
  `eval/export_demo_config.py` now requires both. Effect: push-up (camera 17: Fisher p = 0.107, specificity 0.52) loses its
  feedback in the demo; the other five flags are unchanged. No result changes.
