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
