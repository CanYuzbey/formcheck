# Pre-registered evaluation protocol (prereg-v1), 2026-12-06

*Correction (2026-12-06, Amendment 3): "prereg-v1" and "rules-frozen" are names, not git tags; pushing the tags failed and
they do not exist. The record is the commit history: this protocol is commit `4cb38ae`, the rule freeze `3c8b0b1`.*

Written after inspecting only the file formats and label counts of REHAB24-6 (Segmentation.csv columns,
joint names, array shapes, per-person rep counts). No angle has been compared with a correctness label yet.

*Note (2026-12-07, added after a third audit; the sentence above is left as written): this statement cannot be verified
from the repository. The protocol (`4cb38ae`), the rule freeze (`3c8b0b1`) and the first test-person result (`d5aadc5`)
were committed 105 s and 73 s apart, so the development-person analysis behind the rules must have been done before the
protocol was committed, or the protocol text was written well before its commit. The order of work before these commits
was not logged, and no script or log of the development-only rule design exists in the repository.*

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

### Amendment 4 (2026-12-06, exploratory accuracy work, after all original test results were known)
Everything in this amendment was designed **after** the test-person results of E1-E3 had been computed, seen and
published in `results/SUMMARY.md`, and with knowledge of them (for example that fixed thresholds have low sensitivity
and that the lunge rule's odds ratio is below 1 on test persons). It is exploratory. The frozen rules, thresholds and
every number in `results/SUMMARY.md` and `results/e*.json` are unchanged; new numbers are written to
`results/amendment4/` and reported next to the frozen ones, never in place of them. Work is on the branch
`accuracy-exploration`. Form checking stays rule-based (landmarks, joint angles, thresholds); no classifier is added.

Procedure: design uses development persons 1-3 only (scripts load only those persons). Each candidate is specified
in this file and committed before its test-person run; the test persons are run once per candidate
(`python eval/a4_calib.py test`, `python eval/a4_lunge.py test`), and the result is appended below whatever it shows.
The raw dataset was not available on the machine used; all work uses the cached per-rep features in `results/cache/`
(the frozen numbers were first reproduced exactly from that cache). What this cannot undo: the candidates were chosen
knowing which frozen rules failed on test persons, so the test persons are no longer an untouched test set for them.

#### 4.1 Candidate A: per-video baseline calibration (specified before the test run)
- **Hypothesis.** Persons differ in their baseline rule score, so one threshold for everyone loses sensitivity or
  specificity. Subtracting a baseline measured on the person's own first reps and thresholding the difference
  improves sensitivity + specificity at the deployed threshold. Within one video the shift cannot change the ranking;
  within-person AUROC can change only when a person has more than one video.
- **Definition.** Unit = one video (one person, one camera placement; a 2D score depends on the view, so a baseline
  must not be carried across videos). Baseline = median frozen rule score of the first k reps of the video. Flag a rep
  when score - baseline > t; t = Youden threshold on dev persons 1-3, fitted per input on the dev reps that were not
  used for a baseline. For push-up and lunge this replaces the literature thresholds (160 deg, 90 deg) by a fitted,
  baseline-relative one. The calibration reps are removed from the evaluation set; "before" is the frozen rule with
  its frozen deployed threshold recomputed on the same reduced set of reps.
- **Two arms.** Primary: first k reps in time, no label used (what an app can do). Secondary: first k reps labelled
  correct (a supervised calibration set; it uses labels and assumes someone confirms the first reps are correct).
- **Dev evidence (`eval/a4_calib_dev.py`, `results/amendment4/calib_dev_lopo.csv`).** In the dev videos the recording
  order is usually a block of about 5 correct reps, then incorrect reps; in 4 of 26 dev videos at least one of the
  first 3 reps is incorrect (in the lunge video of person 3 all reps are). This order limits k to 3 at most: a larger
  k would leave almost no correct reps to evaluate. k was chosen from {1, 2, 3} by leave-one-dev-person-out (threshold
  fitted on two dev persons, applied to the third; common evaluation set without the first 3 reps of each video).
  MediaPipe 2D from the demo's source camera of each exercise, mean Youden J over the 5 exercises that have folds:
  fixed threshold 0.26; baseline with k = 1: 0.36, k = 2: 0.42, k = 3: 0.46. Per exercise at k = 3 (fixed -> baseline):
  arm abduction 0.03 -> 0.30, arm VW -0.04 -> 0.09, push-up 0.85 -> 0.82, leg abduction 0.49 -> 0.54, squat
  -0.05 -> 0.54. The gain is mostly squat. Lunge has no fold (only dev person 2 has both classes). On MediaPipe 3D world
  landmarks from camera 17 the baseline was worse on dev (0.42 -> 0.38). Three dev persons; these numbers are weak.
- **Frozen choice.** k = 3, median, shift only (no scaling).
- **Test run.** All 6 exercises, all 7 inputs. Primary input: MediaPipe 2D from the demo's source camera (camera 17
  for exercises 1-4, camera 18 for 5-6). Metrics: sensitivity and specificity before and after, the difference in
  Youden J, within-person AUROC before and after on the same reps. `results/SUMMARY.md` has no CI for sensitivity and
  specificity; here a person bootstrap (2,000 resamples, seed 0) is added for them and for the paired difference.

#### 4.2 Candidate B: lunge rule `front_knee_over_ankle` (specified before the test run)
- **Why `rear_knee_90` fails, from dev persons (mocap 3D).** (1) The leg is not the problem: the annotated working
  side is the front leg (shank about 20 deg from vertical, hip about 85 deg) and the other leg is the rear leg (shank
  about horizontal), so the rule does read the rear knee. (2) The feature is the problem. Person 2 bends the rear knee
  below 90 deg in correct and incorrect reps alike (median 63 deg correct, 73 deg incorrect), so the rule fires on
  neither. What person 2 does in incorrect reps is let the front knee travel forward: front-shin lean 22 deg in correct
  reps, 50 deg in incorrect reps; within-person AUROC of front-shin lean 1.00 (mocap 3D), 0.99 (mocap 2D camera 18),
  0.85 (mocap 2D camera 17). (3) The incorrect lunges are not one error. Person 3 (all 21 reps incorrect) alternates
  two errors: the same front-knee-forward error (shin lean about 37 deg), and a shallow lunge with an upright shin
  (about 15 deg, front knee about 93 deg, rear knee about 93 deg). `rear_knee_90` catches only part of the second kind.
- **Dataset documentation.** The Zenodo record (zenodo.org/records/13305826) defines the lunge as "pushing a knee of
  the back leg down while keeping a right angle on the front knee" and says "the physiotherapist suggested different
  exercise mistakes for each subject". It does not list the mistakes per exercise. `Segmentation.txt` and the full
  SISAP 2024 paper were not read before the run (corrected in 4.3). So no single rule can be expected to cover every
  incorrect lunge.
- **Rule.** Score (higher = worse) = front-shin lean: the smaller of the two legs' maximum shank angle from vertical
  during the rep, in degrees. The rear shank is about horizontal, so the smaller value is the front leg and no
  left/right label is needed. Direction and feature come from dev person 2 and the documentation, not from the test
  odds ratio. Threshold: Youden on dev persons 2 and 3, per input ("calibrated"); no source gives a number.
- **Guideline source.** S6, University Hospitals Bristol NHS Foundation Trust, patient leaflet "Exercises for
  patellofemoral pain syndrome (PFPS)", lunges: "Do not let your knee go over your toes" (wording read on 2026-12-06 at
  bpfsoc.com/wp-content/uploads/exercises-for-patellofemoral-pain-syndrome.pdf). S2 gives the same cue but is still
  not re-checked. The cue is not universal: Kent Community Health NHS FT's "Lower limb strengthening activities" tells
  the patient to bring the front knee over the toes. No physiotherapist has reviewed the rule.
- **Dev evidence is one person.** Only person 2 has correct and incorrect lunges (10 and 10); person 1 has no lunge.
  With MediaPipe the signal is absent on dev: within-person AUROC of front-shin lean for person 2 is 0.58 (camera 17)
  and 0.57 (camera 18) in 2D, 0.57 in 3D world, against 0.99 for the mocap projection into camera 18. MediaPipe's
  maximum front-shin lean in person 2's correct reps on camera 18 is about 37-45 deg where mocap 2D gives 13 deg. Expectation
  before the run: the rule works on mocap and does not work on MediaPipe.
- **Test run.** Lunge only, all 7 inputs; primary input MediaPipe 2D camera 18 (side view, the demo's source camera).
  Primary arm: fixed dev-fitted threshold. Metrics: within-person AUROC with CI for the frozen and the new rule on the
  same reps and their paired difference, sensitivity and specificity, the pre-registered Fisher test and CMH.
  Secondary arm: the new score with the per-video baseline of 4.1 (k = 3, first reps in time).
- **Planned next, not run.** A per-frame statistic that is less sensitive to single bad frames than the maximum (for
  example shin lean at the frame of deepest front-knee flexion) needs the MediaPipe landmarks, which are not in the
  per-rep cache. This was decided from the dev evidence above, before the test run of candidate B.

#### 4.3 Results of the two test-person runs (2026-12-06, one run each, after commit `b8148f6`)
Full tables: `results/amendment4/calib_test.md`, `results/amendment4/lunge_test.md`; summary with the frozen numbers
alongside: `results/amendment4/SUMMARY.md`. No rule, threshold, parameter or script logic was changed after seeing
these numbers; wording edits to 4.1-4.2 are listed at the end of this section.
- **Candidate A, per-video baseline: no reliable gain; one exception.** Primary arm (first 3 reps in time), MediaPipe
  2D from the demo's source camera, mean Youden J over 6 exercises 0.21 -> 0.30. Per camera the change in mean J is
  +0.06 [-0.03, 0.14] (camera 17) and +0.03 [-0.07, 0.12] (camera 18): both intervals include 0. The exception is
  push-up on camera 17: specificity 0.60 -> 1.00 at unchanged sensitivity 0.77 (J +0.40 [0.08, 0.75]); part of that
  comes from dropping the 160 deg literature threshold, because the frozen results already show 0.71 / 0.76 for a
  fixed dev-fitted threshold on the full set. Squat on camera 18, the case the hypothesis was built on: sensitivity
  0.46 -> 0.64, specificity 0.83 -> 0.73, J +0.08 [-0.07, 0.19]; this is a move along the ROC curve, not a clear
  gain, and the dev estimate (J -0.05 -> 0.54) did not replicate. Arm abduction, arm VW and leg abduction: no gain.
  The supervised arm (first 3 correct reps) is no better (mean J 0.27 -> 0.34). On mocap inputs the mean change is
  +0.02 to +0.06 with intervals that include 0.
- **Candidate B, lunge `front_knee_over_ankle`: the ranking is fixed, the MediaPipe threshold is not usable.**
  Within-person AUROC, frozen rule -> new rule on the same reps: mocap 3D 0.58 -> 0.97 [0.93, 1.00]; mocap 2D camera 18
  0.46 -> 0.93 [0.88, 0.97]; MediaPipe 2D camera 18 0.42 -> 0.68 [0.55, 0.82] (paired difference +0.26 [0.04, 0.50]);
  MediaPipe 2D camera 17 0.40 -> 0.67 [0.62, 0.72]. So the simulated error is mainly the front knee travelling
  forward, and MediaPipe keeps part of the signal (more than the dev person suggested). At the dev-fitted threshold
  the rule is useful on mocap 3D (sensitivity 0.58, specificity 0.98) but not on MediaPipe 2D camera 18 (0.98 / 0.15:
  it flags nearly every rep), because the threshold was fitted on one dev person whose MediaPipe scores did not
  separate. The pre-registered Fisher test calls the rule supported on MediaPipe camera 18 (p = 0.009); with
  specificity 0.15 that verdict has no practical value. Adding the per-video baseline to the new rule did not help
  (MediaPipe camera 18: J -0.08 [-0.14, -0.02]).
- **Small numbers.** The push-up specificity gain is 10 correct reps in the evaluation set: 6 of 10 -> 10 of 10 not
  flagged. Removing the first 3 reps of each video also changes the within-person AUROC of the frozen rule (arm VW
  0.49 -> 0.63, lunge 0.42 -> 0.50), so in the test videos the first reps do not score like later correct reps for
  those rules. On dev persons there is no consistent difference between the first 3 reps and later correct reps of the
  same video (checked after the run, dev persons only). Fisher and CMH were not computed for candidate A's calibrated
  decision; they were not in the specification.
- **Documentation, read after the run.** `Segmentation.txt` (Zenodo) describes the CSV columns only; correctness is
  binary and no error type is recorded. The dataset authors' 2026 paper "Real-Time Monitoring and Analysis of
  Rehabilitation Exercises from a Smartphone Camera Video Stream" (doi 10.1145/3805622.3810429) does not describe the
  simulated errors either. The SISAP 2024 dataset paper itself was not read in this work; `docs/rules.md` already
  records the team's note that it does not state the error per exercise.
- **Edits to the pre-run text made in the results commit.** In 4.2 the words "on camera 18" were added to the sentence
  about MediaPipe's front-shin lean in person 2's correct reps (the 37-45 deg figure is camera 18), and the sentence
  about `Segmentation.txt` was reworded as above. No specification, threshold or number was changed.
- **Not changed.** `src/formcheck/rules.py`, `demo/config.json`, the demo and `results/SUMMARY.md` are as before.
  Neither candidate is deployed.

#### 4.4 Candidate C: lunge `front_knee_over_ankle` with a swap-proof bottom-phase statistic (specified before its test run)
Written after the test results of candidates A and B (4.3) were known. The plan to replace the per-rep maximum by a
sturdier per-frame statistic was recorded in 4.2 before candidate B's test run; the choice of the statistic below was
made afterwards, on dev persons only. The test persons have now been used once for the same rule idea (candidate B),
so this run is less independent than B's.
- **Data.** MediaPipe landmarks of the release `landmarks-v1` (`mp_full_landmarks.zip`, SHA-256 checked against
  Amendment 3: `496f624f...3e9d5`). Only the two dev lunge videos were opened for the design. The raw mocap joints are
  still not available, so candidate C is evaluated on the four MediaPipe inputs only.
- **Hypothesis.** On MediaPipe the per-rep maximum of the front-shin lean is corrupted by frames in which the pose
  model swaps the left and right leg (seen in the side view of dev person 2: the two shank angles jump between about
  5 deg and 50 deg from one frame to the next). A statistic that ignores leg identity per frame and is a median over
  the bottom of the lunge recovers the signal that mocap shows.
- **Definition (`eval/a4_lunge_frames.py`, S3).** Per frame: front = the smaller, rear = the larger of the two shank
  angles from vertical. Bottom phase = the frames of the rep in which the rear angle is in its top quartile. Score
  (higher = worse) = median front angle over the bottom phase, in degrees. Threshold: Youden on dev persons 2 and 3,
  per input. Rule meaning and source (S6) are those of candidate B.
- **Dev evidence (41 dev lunge reps, persons 2 and 3).** Three statistics were compared: S1 swap-proof maximum, S2
  90th percentile, S3 bottom-phase median. Agreement with the mocap front-shin lean of the same reps (Spearman, no
  label used), MediaPipe 2D camera 18: candidate B 0.52, S1 0.73, S2 0.87, S3 0.93; camera 17: 0.91, 0.93, 0.97, 0.96.
  Within-person AUROC of person 2, camera 18: B 0.57, S1 0.70, S2 0.75, S3 0.98; camera 17: 0.58, 0.65, 0.75, 0.86.
  S3 was chosen for the 2D inputs, which are the product's input. On the 3D world landmarks S2 agrees with mocap
  slightly better than S3 (0.82 vs 0.84 camera 18, 0.90 vs 0.78 camera 17); S3 is used there too, one statistic for
  all inputs. Dev threshold for MediaPipe 2D camera 18: 10.2 deg (person 2: median 4.9 deg correct, 26.2 deg
  incorrect). The threshold still rests on one person with both classes.
- **Test run.** Lunge only; inputs MediaPipe 2D cameras 17 and 18 and MediaPipe 3D world cameras 17 and 18; primary
  input MediaPipe 2D camera 18. One arm, fixed dev-fitted threshold (no per-video baseline: it did not help candidate
  B). Metrics on the same reps: within-person AUROC with CI for the frozen rule, candidate B and candidate C; paired
  differences C - frozen and C - B; sensitivity and specificity of C with CI; the pre-registered Fisher test and CMH.

#### 4.5 Result of candidate C's test-person run (2026-12-06, one run, after commit `3edee58`)
Full table: `results/amendment4/lunge_c_test.md`. Nothing was changed after seeing these numbers.
- **Side view: the lunge rule now works on MediaPipe.** MediaPipe 2D camera 18 (primary), within-person AUROC on the
  same 133 test reps: frozen `rear_knee_90` 0.42 [0.23, 0.56], candidate B 0.68 [0.55, 0.82], candidate C
  0.92 [0.90, 0.96]; C - frozen +0.50 [0.34, 0.70], C - B +0.24 [0.12, 0.37]. At the dev-fitted threshold (10.2 deg)
  sensitivity 0.91 [0.85, 0.97], specificity 0.65 [0.35, 0.90]; Fisher p < 0.001, supported; CMH odds ratio 49.
  MediaPipe 3D world camera 18: AUROC 0.95 [0.91, 0.97], sensitivity 0.77, specificity 0.93.
- **Front view: no gain over candidate B.** MediaPipe 2D camera 17: 0.69 [0.62, 0.74] (B: 0.67), sensitivity 0.29,
  specificity 1.00. A knee travelling forward is hard to see from the front. 3D world camera 17: 0.78 [0.64, 0.91].
- **Limits.** Exploratory; the test persons had already been used once for candidate B, and the statistic was chosen
  after B's result. The threshold comes from one dev person with both classes, and specificity 0.65 has a wide
  interval. With 6 test persons who have lunge data the bootstrap intervals may be too narrow. Some incorrect lunges
  are a different error (shallow depth, seen in dev person 3) that this rule does not target. Not compared with mocap
  (raw joints not available). No physiotherapist has reviewed the rule, and the "knee over toes" cue is contested (4.2).
- **Not changed.** `src/formcheck/rules.py`, `demo/config.json`, the demo and `results/SUMMARY.md` are as before.
- **Correction to 4.4 (text left as written).** On the 3D world landmarks, S2 agrees with mocap better than S3 only
  on camera 17 (0.90 vs 0.78); on camera 18 S3 is slightly better (0.84 vs 0.82). The sentence in 4.4 says S2 is
  better on both. The specification and the run are not affected.

#### 4.6 Item 3, arm abduction and arm VW: dev analysis only, no test-person run (2026-12-06)
Written after 4.5. No candidate from this analysis was run on test persons. Script `eval/a4_arm_dev.py`, output
`results/amendment4/arm_dev.txt` (dev persons 1-3 only).
- **Documentation.** Arm abduction: "sideway raising of the straightened right arm". Arm VW: "fluent transition of
  arms between V (arms straight up) and W (elbows down, hands up)". The simulated mistakes differed per subject and
  are not listed (4.2, 4.3).
- **What the dev persons did wrong, mocap 3D (median correct -> incorrect).** Arm abduction: person 1 raises the arm
  less (peak shoulder angle 131 -> 121 deg); person 2 bends the elbow (155 -> 136 deg) and moves the other arm;
  person 3 leans the trunk (lean range 1.9 -> 6.3 deg). Arm VW: person 1 stops the V lower (peak shoulder angle
  140 -> 130 deg) and leans; person 2 differs little (in the front video almost nothing separates the classes; in the
  other the hands drop lower in the W); person 3 keeps the elbows bent in the V (170 -> 149 deg), drops the elbows
  in the W and is asymmetric. So even three people show three different errors per exercise.
- **Does the frozen feature measure it?** On dev mocap 3D the frozen scores separate each person (arm abduction body
  sway: 0.91, 0.98, 1.00; arm VW peak wrist height: 0.96, 0.77, 1.00), but these numbers are in-sample: the features
  were chosen on these three people. Body sway is a side effect that all three share, not the error each one
  simulated. On MediaPipe 2D camera 17 body sway drops to 0.57-0.59 per dev person: the difference between correct
  and incorrect reps is 2-5 deg, the size of MediaPipe's angle error.
- **Candidates tried on dev, none good enough to test.** (1) An OR of guideline criteria (arm abduction: body sway,
  elbow bend, trunk lean, other arm moving; arm VW: low V, hands dropping in the W, elbows bent in the V, elbow
  asymmetry, trunk lean), thresholds from two dev persons, applied to the third: specificity fell to 0.00-0.57 on
  mocap 3D and to 0.00-0.50 on MediaPipe 2D camera 17, and within-person AUROC was not better than the frozen rule on
  mocap. (2) For arm abduction, 13 smoothed or robust statistics from the MediaPipe landmarks (body-line range, signed
  trunk lean, shoulder-line tilt, shoulder elevation, peak abduction, elbow bend, other-arm movement). The best on
  camera 17 was shoulder-tilt range (within-person 0.74, one person-view group at 0.44, 0.40 on camera 18), then
  trunk-lean range (0.68). Picking the best of 13 on 64 reps is not evidence, there is no mocap reference to check
  against as there was for the lunge, and the trunk-lean cue is weak even on dev mocap (0.67, 0.69, 1.00). In the side
  view the largest-movement heuristic picked the left arm in 15 of 64 reps although the exercise is right-arm.
- **What the published baselines say.** The dev-trained logistic regression in the frozen results reaches, on test
  persons, 0.96 (mocap 3D) and 0.84 [0.79, 0.89] (MediaPipe 2D camera 17) for arm abduction where the rules reach 0.76
  and 0.60, and 0.83 and 0.78 [0.69, 0.86] for arm VW where the rules reach 0.50 and 0.49. So the dev persons do
  contain information that separates the test persons' incorrect reps, in the cached features and also on MediaPipe.
  A single feature or an OR of a few thresholds did not find it. The regression's coefficients were not inspected:
  using a trained model to design rules is a team decision (ML is allowed only as an evaluation baseline).
- **Conclusion.** No rule change is proposed for arm abduction or arm VW, and the test persons were not touched for
  item 3.

### 4.7 Item 3b: two arm candidates suggested by a dev-trained regression (specification, 2026-12-06, before the test run)

Written after the original test results were known, and after 4.6. **Provenance:** with the user's approval, the
coefficients of the baseline logistic regression were inspected, fitted on dev persons 1-3 only
(`eval/a4_arm_lr_dev.py`, output in `results/amendment4/arm_lr_dev.txt`). The regression was used to point at
features; no model, coefficient or learned weight is part of either candidate, and nothing is deployed. Each
candidate is one hand-written feature with one threshold. Test persons were not used.

**Candidate D, arm abduction, `body_line_max`.**
- *Rule.* Score = maximum of the working-side shoulder-hip-ankle angle within the rep, in degrees
  (`w_bodyline_max`); a rep is flagged when the score is above the threshold. The frozen rule `keep_body_still` uses
  the range (max - min) of the same angle.
- *Hypothesis.* The maximum carries the signal and the minimum adds noise, so the maximum ranks incorrect reps above
  correct reps within a person better than the range does on MediaPipe 2D camera 17.
- *Dev evidence.* Within each dev person, AUROC of the maximum: mocap 3D 0.99, 0.99, 0.99 (medians correct/incorrect
  158.4/161.8, 167.5/170.4, 161.8/165.8 degrees); MediaPipe 2D camera 17 0.76, 0.91, 0.71 (within-person 0.79 against
  0.58 for the frozen rule); camera 18 0.57, 0.86, 0.77 (0.71 against 0.57). It is worse than the frozen rule on dev
  for MediaPipe world landmarks (0.57 against 0.72, and 0.70 against 0.81) and about equal on mocap 2D camera 17.
- *Mechanism is open.* The three dev persons simulated different errors (4.6), yet the maximum separates all three
  on mocap 3D. On dev it does not consistently follow how high the arm goes (Spearman with peak shoulder angle -0.59,
  +0.62, +0.21 on mocap 3D); it follows trunk-lean range in persons 2 and 3 (+0.60, +0.77) but not in person 1
  (+0.34, -0.08 in correct reps). The effect is 3-4 degrees and the persons' own levels differ by about 9 degrees.
  So the name is neutral, and no claim is made that it measures a shoulder hike or a trunk lean.
- *Guideline source: partial.* WWL Teaching Hospitals NHS Foundation Trust, "Shoulder Exercises Level 1" (leaflet
  Tpy 026, v2): "as far as you can without lifting your shoulders". This wording belongs to a different exercise
  (table slides), not to standing arm abduction. No verified wording was found for "do not lean the trunk" in arm
  abduction. The guideline support is therefore weaker than for the frozen rules.
- *Thresholds.* Fixed: Youden on dev persons, per input. Baseline arm: score minus the median score of the first 3
  reps in time of the same video (as in 4.1), threshold by Youden on the dev reps after the calibration reps.
- *Primary comparison.* Input MediaPipe 2D camera 17 (the demo camera for this exercise). (1) Paired difference in
  within-person AUROC, candidate minus frozen rule, same test reps: "helped" if the 95% CI is above 0. (2) Because
  the persons' levels differ by more than the effect, the primary arm for sensitivity and specificity is the
  baseline arm: Youden J of the candidate with baseline minus J of the frozen rule with its frozen threshold, on the
  reps after the calibration reps: "usable" if the 95% CI is above 0. The fixed-threshold arm and the other six
  inputs are secondary.

**Candidate E, arm VW, `not_rushed`.**
- *Rule.* Score = minus the rep duration in seconds; a rep is flagged when it is shorter than the threshold.
- *Not a joint-angle rule.* The team's chain is landmarks -> joint angles -> guideline thresholds. Duration is
  hand-written and has a threshold, but it does not come from a joint angle. Whether it fits the constraint is a
  team decision.
- *Hypothesis.* Incorrect arm VW reps are done faster than correct ones, so minus duration ranks them within a
  person better than the frozen rule `full_arm_raise`.
- *Dev evidence.* In the regression, duration has the largest standardised coefficient on all four inputs inspected
  (-1.6 to -2.0). AUROC of minus duration within each dev person: 0.82, 0.85, 0.83 (median duration correct ->
  incorrect 8.0 -> 6.4 s, 5.9 -> 4.3 s, 5.2 -> 4.4 s).
- *Limits.* (a) Duration comes from the annotated rep boundaries, which are the same for every input, so the
  candidate gives **one** result, not seven; only the frozen-rule side differs by input. (b) It is an upper bound
  for the app, whose rep counter segments arm VW poorly (E2). (c) It may be an artefact of acting: a person
  simulating an error may simply move faster. (d) The persons' tempos differ, so one threshold in seconds is weak.
- *Guideline source.* Same WWL leaflet, general instruction: "Complete each exercise slowly and in a controlled
  manner; you should take your time and not rush." Queen Victoria Hospital NHS Foundation Trust, "Shoulder
  exercises": "Slowly lower your arm." Neither gives a number of seconds.
- *Thresholds.* Fixed: Youden on dev persons. Baseline arm as for D.
- *Primary comparison.* (1) Within-person AUROC of minus duration on test persons, with its person-bootstrap CI,
  and the paired difference to the frozen rule on MediaPipe 2D camera 17: "helped" if the 95% CI of the difference is
  above 0. (2) Sensitivity and specificity with the fixed dev threshold (on dev the baseline arm did not improve J:
  -0.03 [-0.25, 0.29]); the baseline arm is secondary.

**Common.**
- Script `eval/a4_arm.py test`, one invocation for both candidates, run once. Metrics as in `results/SUMMARY.md`:
  within-person AUROC, sensitivity and specificity at the threshold, 95% CI from a person bootstrap (2,000
  resamples, seed 0), Fisher exact test with the pre-registered support rule, CMH by person as sensitivity analysis.
- The frozen rule's threshold is the frozen one: both frozen rules are of kind "calibrated", and the dev Youden
  threshold computed by the script equals the `threshold` field of `results/e3_<input>.json` for all 7 inputs
  (checked before the run). The frozen rule's sensitivity and specificity in the fixed arm should therefore
  reproduce the frozen values; any difference will be explained in 4.8.
- `results/amendment4/arm_de_dev.md` is an in-sample smoke test of the script on dev persons (thresholds fitted and
  scored on the same reps). It is not evidence; the dev evidence is the per-person AUROCs above.
- The frozen results are not changed. `src/formcheck/rules.py` and the demo are not changed.

### 4.8 Item 3b: result of the single test-person run for candidates D and E (2026-12-06)

Exploratory; made after the original test results were known. `eval/a4_arm.py test` was run once, after commit
26107a8 (the specification in 4.7). Full tables: `results/amendment4/arm_de_test.md` and `.json`. The frozen results
are unchanged.

- **Reps.** Only test persons 4-9 have these two exercises (6 persons). Arm abduction: 114 reps (58 incorrect), 96
  (57) after the 3 calibration reps. Arm VW: 135 (77), 117 (76) after calibration. No score was non-finite, and the
  frozen rule's sensitivity and specificity in the fixed arm reproduce the frozen values (arm abduction 0.53 / 0.64,
  arm VW 0.30 / 0.59 on MediaPipe 2D camera 17).
- **Candidate D `body_line_max`, arm abduction, MediaPipe 2D camera 17 (primary).**
  (1) Within-person AUROC 0.60 [0.46, 0.71] (frozen rule) -> 0.72 [0.62, 0.81]; paired difference +0.12
  [0.002, 0.26]. The criterion "95% CI above 0" is met, by a margin of 0.002.
  (2) Baseline arm, 96 reps: frozen rule 0.53 / 0.64 (sensitivity / specificity) -> candidate with per-video
  baseline 0.54 [0.32, 0.74] / 0.92 [0.87, 0.98]; difference in Youden J +0.30 [0.10, 0.54]. The criterion is met.
  Fisher OR 14.3, p < 0.001 (supported); CMH OR 13.5, p < 0.001. The gain is in specificity; sensitivity is unchanged.
  With the fixed threshold in degrees the candidate is not usable (0.91 / 0.20), as expected from the dev persons.
- **Candidate D, other inputs (secondary).** Mocap 3D: AUROC 0.76 -> 0.85, difference +0.09 [0.02, 0.16]; baseline
  arm 0.49 / 0.77, J difference +0.11 [-0.01, 0.24]. **Camera 18: no gain** (AUROC 0.65 -> 0.64; baseline arm J
  difference 0.00 [-0.07, 0.07]). MediaPipe world landmarks: no gain (+0.02 and -0.01). Mocap 2D: +0.01 and +0.06,
  CIs include 0. So the gain is specific to the front camera (17), which is the demo camera for this exercise.
- **Candidate E `not_rushed`, arm VW: did not help.** Within-person AUROC of minus duration 0.63 [0.47, 0.79]; the CI
  includes 0.5. Paired difference to the frozen rule on MediaPipe 2D camera 17 (0.49): +0.14 [-0.01, 0.34]; the
  criterion is not met. With the fixed dev threshold (4.7 s): sensitivity 0.53 [0.28, 0.81], specificity 0.45
  [0.20, 0.76], Fisher OR 0.93, p = 0.86 (not supported). Baseline arm: 0.18 / 1.00. The dev persons' tempo effect
  (AUROC 0.82-0.85) did not carry over to the test persons. This is one result; it is the same for all 7 inputs.
- **Note on the baseline arm and AUROC.** Each test person has one video per exercise, so a per-video baseline
  shifts all of a person's scores by one constant and cannot change the within-person AUROC (fixed and baseline are
  equal in every row of the secondary tables). On test persons the baseline changes only where the threshold sits.
- **Caveats.** (a) 6 persons; the primary AUROC interval for D touches 0. (b) D was found by inspecting a
  dev-trained regression, and it is one of two candidates run here; no correction for that. (c) D's mechanism is
  open and its guideline wording is from a different exercise (4.7). (d) D with a baseline needs 3 correct reps at
  the start of each session, the same requirement as candidate A. (e) Nothing is deployed; `src/formcheck/rules.py`
  and the demo are unchanged.

**Additions to 4.8 after the run (2026-12-06; the text of 4.7 and the results above are unchanged, no further
test-person run).**
- *Overlap with candidate A.* The per-video baseline had already been run once on these same arm-abduction test
  reps with the frozen rule (candidate A, 4.3), and that result was known when the baseline arm was made D's primary
  arm for sensitivity and specificity in 4.7. The test persons have therefore been used twice for the baseline idea
  on this exercise.
- *Feature and baseline separated (post hoc, read from `calib_test.json`, same 96 reps, MediaPipe 2D camera 17).*
  Frozen rule, fixed threshold: 0.53 / 0.64 (J 0.17). Frozen rule with baseline (candidate A): 0.54 / 0.59 (J 0.13).
  Candidate D with baseline: 0.54 / 0.92 (J 0.47). So the baseline alone did not help the frozen rule here; the
  gain comes from the new feature used together with the baseline. No CI was computed for this three-way comparison.
- *Rep counts.* 114 and 135 reps equal `n_test` in the frozen `results/e3_fisher.json`, where the count of
  non-finite scores is 0 for both exercises on all inputs; this is the basis for "no score was non-finite".
- *Dev mechanism check.* The Spearman values and per-person AUROCs quoted in 4.7 came from a script that was not in
  the repository at the time of the specification. It is now `eval/a4_arm_mech_dev.py` (dev persons only), output
  in `results/amendment4/arm_mech_dev.txt`.
- *Two more caveats for D.* (f) A percentile bootstrap over 6 persons tends to give intervals that are too narrow;
  a lower bound of 0.002 meets the criterion as written but is not robust. (g) The baseline threshold is 0.52
  degrees above the person's own first 3 reps, on an effect of 1-3 degrees in MediaPipe 2D; that is fragile to
  camera placement and landmark noise.

### 4.9 Item 4: MediaPipe 3D world landmarks (specification, 2026-12-07, before the paired analysis)

Written after the original test results were known.

- **What already exists.** "Frozen rules on MediaPipe 3D world landmarks" was run on test persons in the original
  evaluation as an exploratory arm (Amendment 1). Its point estimates are in `results/SUMMARY.md` and were known
  before this section was written: squat 0.80 (2D, camera 18) and 0.85 (world, camera 18), against 0.94 on mocap 3D
  and 0.81 on mocap 2D camera 18. So the squat loss is mostly the 3D -> 2D projection, not pose estimation, and world
  landmarks appear to recover part of it. What is missing is a paired comparison with an interval.
- **Dev analysis (dev persons only).** `eval/a4_world_dev.py` (output `results/amendment4/world_dev.txt`): on dev
  persons the frozen rule is better on world landmarks than on 2D for arm abduction (0.72 against 0.58 on camera 17,
  0.81 against 0.57 on camera 18) and for squat on camera 18 (0.92 against 0.81); it is worse for leg abduction
  (0.83 against 0.88, 0.69 against 0.72) and lunge, and about equal elsewhere. `eval/a4_squat_dev.py` (output
  `squat_dev.txt`): the dev persons' squat error is knees forward with a deeper, faster squat and more trunk lean.
  Per-frame variants of the knee-over-ankle signal (smoothed maximum, 90th percentile, bottom-phase median, sagittal
  part only, frontal part only, knee depth) were tried on the four MediaPipe inputs. **None beats the frozen
  feature on dev** on any input (one frontal-part variant ties it on world camera 18 at 0.92). Dev person 2 has one
  incorrect squat rep, so that person's AUROC rests on a single rep.
- **Decision.** No new squat rule is proposed and no test-person run is made for one. A per-exercise mix of inputs
  chosen on dev is not run as a candidate either: every test cell is already known, and the dev margins rest on 3
  persons.
- **Analysis specified here.** A paired re-analysis of the frozen test scores, `eval/a4_world.py`: MediaPipe 3D
  world minus MediaPipe 2D, same camera, same reps (rows matched on video, start, end), frozen rules, deployed
  thresholds (literature value for push-up and lunge, dev Youden per input otherwise, as in `eval/e3_fisher.py`).
  It uses `compare()` from `eval/e3_paired.py` (person bootstrap, 2,000 resamples, seed 0, persons shared across
  exercises) for the difference in within-person AUROC, and the same kind of bootstrap for the difference in Youden
  J. The script asserts that AUROC, threshold, sensitivity and specificity reproduce `results/e3_mp*.json`, and it
  writes only under `results/amendment4/`.
- **Primary comparison.** Squat on its demo camera (18): world minus 2D within-person AUROC; "helped" if the 95% CI
  is above 0. This is not a blind test, because both point estimates were known. The other five exercises, camera
  17, the mean of 6 and Youden J are secondary and descriptive.
- Switching the app's input to world landmarks would be a team decision. Nothing is deployed.

### 4.10 Item 4: result of the paired world-minus-2D re-analysis (2026-12-07)

Exploratory; made after the original test results were known. `eval/a4_world.py` was run once, after commit ac016b2
(the specification in 4.9). Tables: `results/amendment4/world_vs_2d_test.md` and `.json`. The script's assertions
passed: AUROC, thresholds, sensitivity and specificity reproduce the frozen `results/e3_mp*.json`. No rule or
threshold was changed and no frozen file was written. Each exercise has 6 test persons.

- **Primary, squat on camera 18: not shown.** Within-person AUROC 0.80 (2D) -> 0.85 (world), difference +0.05
  [-0.01, +0.10]. The interval includes 0, so the criterion is not met. Sensitivity / specificity 0.45 / 0.87 ->
  0.61 / 0.83, Youden J difference +0.12 [-0.03, +0.27].
- **Squat on camera 17:** +0.04 [-0.15, +0.32]; at the threshold world is worse (0.50 / 0.95 -> 0.30 / 0.92, J
  difference -0.23 [-0.59, +0.03]).
- **Mean of 6 exercises.** Camera 18 (side view): 0.689 -> 0.723, +0.034 [+0.007, +0.070]. Camera 17 (front view):
  0.686 -> 0.680, -0.006 [-0.088, +0.082]. So world landmarks give a small ranking gain from the side view and none
  from the front view.
- **Per exercise, camera 18:** push-up +0.05 [0.00, +0.16], arm VW +0.07 [-0.02, +0.15], leg abduction +0.04
  [-0.01, +0.09], arm abduction +0.03 [-0.11, +0.17], lunge -0.04 [-0.07, -0.02] (both are below 0.5 with the frozen
  lunge rule).
- **At the deployed thresholds world landmarks are not better.** Camera 17: push-up specificity falls from 0.52 to
  0.04 (J difference -0.42 [-0.66, -0.15]) because the literature threshold of 160 degrees does not suit the world
  skeleton's body-line angle; arm abduction J difference -0.20 [-0.37, -0.01]. Camera 18: no J difference has an
  interval that excludes 0.
- **Reading.** The 2D projection does lose squat signal (mocap 3D 0.94, mocap 2D 0.74 and 0.81), but MediaPipe's
  world landmarks recover little of it: the estimated depth is too noisy to restore what the projection removed.
  The gain that exists is on the side camera, which is the demo camera only for lunge and squat. The interval for
  the mean on camera 18 is a percentile bootstrap over 6-7 persons and one of two cameras looked at; it is weak
  evidence.
- **Conclusion.** No change is proposed. Switching the input to world landmarks is not supported for the front
  camera, and for the side camera it would need thresholds re-derived for the world skeleton (the push-up
  literature threshold in particular). Nothing is deployed.

### 4.11 Item 5: rep counting, relative threshold for the streaming counter (specification, 2026-12-07, before the test run)

Written after the original test results were known (E2 and E2-stream in `results/SUMMARY.md`).

- **Data available.** `Segmentation.csv` and the mocap joints are not on this machine. The annotated reps were
  rebuilt from the cached MediaPipe feature table (video, exercise, person, first and last frame), and the working
  side of leg abduction and lunge was recovered by matching the cached working-side knee minimum with the left and
  right value recomputed from the landmarks (`eval/a4_reps_lib.py`). With this rebuilt table the frozen E2 and
  E2-stream numbers for both MediaPipe inputs are reproduced exactly (all fields of `results/e2_reps.json` and
  `results/e2_stream.json`). That check re-ran the frozen counters on test persons; it produced no new number. Only
  MediaPipe inputs can be evaluated, and no frozen file was written.
- **What the product does.** The demo uses the streaming counter (`src/formcheck/stream_reps.py`, 0.3 s causal
  smoothing, 1.0 s minimum period) with one fixed threshold in degrees per exercise (`stream_min_depth`), fitted on
  dev persons on the exercise's source camera: 10, 50, 50, 15 (camera 17, exercises 1-4), 25, 20 (camera 18, lunge
  and squat). This is "smoothed, min_depth (b)" in E2-stream.
- **Dev observation (dev persons only, `results/amendment4/reps_dev.txt`).** On dev sets the count error changes
  sharply between neighbouring threshold values for leg abduction and lunge (for example leg abduction on camera 17:
  mean absolute error 3.8, 1.4, 3.6, 7.0 at 10, 15, 20, 25 degrees), so a fixed threshold in degrees fitted on three
  persons is fragile for a new person.
- **Candidate G.** Threshold D = max(floor, 0.3 x median height of the reps counted so far in this set), where
  height = peak minus starting valley of the smoothed signal, and floor = the frozen `stream_min_depth`. Before the
  first rep D = floor. Everything else is the demo counter. In words: after the first reps, a movement counts as a
  rep only if it is at least 30% of the person's typical rep.
- **Hypothesis.** Small movements between reps (noise, repositioning) are counted as reps by the fixed threshold;
  scaling the threshold to the person's own rep size removes some of these over-counts for new persons.
- **Dev evidence.** (a) Leave-one-dev-person-out with both counters treated alike (fixed threshold fitted on two
  dev persons, both counters scored at that value on the third): mean-of-6 count error 2.10 -> 1.90, 1.42 -> 1.42,
  3.25 -> 2.92 on camera 17 and 6.07 -> 5.27, 2.83 -> 2.83, 2.50 -> 2.17 on camera 18; never worse, better in 4 of
  6 folds. (b) In-sample on dev with the frozen thresholds the candidate is neutral (mean of both cameras 1.75 ->
  1.72). (c) Checked on all dev sets and grid values: with f = 0 the re-implementation returns exactly the demo
  counter's reps, and at the same floor the candidate never counts more reps than the fixed counter. So it can only
  correct over-counts; it cannot help where the demo counter under-counts, and it can make an under-count worse.
- **Disclosures.** 16 configurations were tried on dev (f = 0.3, 0.4, 0.5, 0.6; median or maximum of the heights;
  floor = frozen threshold or 10 degrees for all exercises). A floor of 10 degrees for all exercises was clearly
  worse on dev. f = 0.3 was preferred over 0.5 after seeing held-out dev folds in an earlier version of the
  leave-one-out (0.5 was better on camera 17 and much worse on camera 18). The dev evidence is thin: 3 persons, 2-7
  sets per exercise, effects of a fraction of a rep.
- **Test run.** `eval/a4_reps.py test`, once, configuration hard-coded (f = 0.3, median, floor = frozen
  `stream_min_depth` of the input). Protocol of E2-stream: one set = one video, counting window from 1 s before the
  first to 1 s after the last annotated rep, full-video count alongside. The script asserts that the baseline
  reproduces the frozen E2-stream numbers and writes only under `results/amendment4/`.
- **Primary comparison.** Each exercise on its demo source camera; mean over the 6 exercises of the count MAE
  (window), candidate minus frozen counter, paired person bootstrap (2,000 resamples, seed 0): "helped" if the 95%
  CI is below 0. Secondary: the same for the full-video count, for each camera with all 6 exercises, and per
  exercise the count MAE, signed error, exact, within 1, IoU, and the number of sets that improved, worsened or
  stayed the same.
- A JavaScript port in `demo/index.html` and a parity test would be needed before any deployment. Nothing is
  deployed; `src/formcheck/stream_reps.py` and the demo are unchanged.

### 4.12 Item 5: result of the single test-person run for candidate G (2026-12-07)

Exploratory; made after the original test results were known. `eval/a4_reps.py test` was run once, after commit
2b155c7 (the specification in 4.11). Tables: `results/amendment4/reps_test.md` and `.json`. The baseline reproduced
the frozen E2-stream numbers (asserted). 38 sets, 7 test persons. The frozen results are unchanged.

- **Primary (each exercise on its demo camera, mean of 6): criterion met.** Count MAE 1.95 -> 1.34 reps per set,
  difference -0.61 [-1.02, -0.25]. Full-video count: 2.21 -> 1.55, -0.66 [-1.10, -0.28]. 6 sets improved, 0 got
  worse, 32 unchanged.
- **The gain is almost all one exercise.** Arm abduction on camera 17: MAE 4.67 -> 1.17, signed error +4.67 ->
  +1.17, within 1 rep in 0.17 -> 0.83 of sets, 5 of 6 sets improved. Lunge on camera 18: 0.86 -> 0.71 (1 set).
  Arm VW, push-up, leg abduction and squat on their demo cameras: no change in any set.
- **Why arm abduction.** Its frozen threshold is 10 degrees: on dev persons every grid value gave zero error and
  ties went to the smallest. On test persons 10 degrees over-counts. The frozen E2-stream table already shows that
  the same counter with 20 degrees (the offline counter's dev pick) has MAE 2.00 on these sets. So most of the gain
  could also be had by a less extreme tie-break for the fixed threshold; the candidate reaches 1.17 without
  changing the floor, but this run does not show that it beats a better-chosen fixed threshold by a reliable margin.
- **Secondary, all 6 exercises on one camera.** Camera 17: 2.79 -> 2.23, -0.56 [-0.90, -0.24] (5 sets improved, 1
  worse: lunge 4.43 -> 4.57). Camera 18: 2.61 -> 2.65, +0.04 [-0.06, +0.14]: arm abduction from the side got worse
  in 3 of 6 sets (5.33 -> 6.17; it was already under-counting, signed error -1.00 -> -1.83), leg abduction improved
  in 1 set. Camera 18 is not the demo camera for these two exercises.
- **What it does not fix.** The under-counts: push-up (-1.00), leg abduction (-2.14) and squat on camera 17
  (-1.50) are unchanged, as expected from the design. Arm VW boundaries (IoU 0.34) are unchanged.
- **Caveats.** 7 persons and 6-7 sets per exercise; the interval is a percentile bootstrap over persons. The
  configuration was picked from 16 on three dev persons. Only MediaPipe inputs were evaluated, with annotated reps
  rebuilt from the cache (4.11). The counting window is derived from the annotations, as in E2. No JavaScript port
  exists; nothing is deployed.

**Additions to 4.12 after the run (2026-12-07; the text of 4.11 and the results above are unchanged, no further
test-person run).**
- *Where the gain came from, against what dev predicted.* 4.11 motivated G with leg abduction and lunge. On their
  demo cameras leg abduction did not change and lunge changed in one set. The gain is arm abduction on camera 17,
  where the dev error was zero at every threshold, so dev gave no evidence for it. The frozen E2-stream row for this
  exercise (MAE 4.67 at 10 degrees, 2.00 at 20 degrees) had been read before G was designed. The arm-abduction gain
  is therefore not a blind prediction.
- *Fixed-threshold alternative, post hoc, from frozen numbers only (no interval, no new run).* With arm abduction at
  20 degrees and the other five exercises as frozen, the demo-camera mean count MAE is (2.00 + 1.17 + 2.00 + 3.00 +
  0.86 + 0.00) / 6 = 1.51, against 1.95 frozen and 1.34 for G. Both this tie-break change and G are informed by the
  test persons and would need fresh persons to confirm.
- *Dev error script.* The per-threshold dev grid quoted in 4.11 (leg abduction 3.8, 1.4, 3.6, 7.0) and "every grid
  value gave zero error" for arm abduction came from a script that was not in the repository. It is now
  `eval/a4_reps_errors_dev.py`, output in `results/amendment4/reps_errors_dev.txt`; the pointer to `reps_dev.txt`
  in 4.11 for that grid should read `reps_errors_dev.txt`.
- *Dev runs restricted to dev videos.* The first version of the dev grid in `eval/a4_reps.py` computed the 16
  configurations on every video and kept only dev persons afterwards; no test number was printed or read. It now
  computes on dev videos only, and `reps_dev.txt` is identical after the change.
- *Test suite.* `pytest`: 82 passed, 1 skipped, after all Amendment 4 files were added.

### Amendment 5 (2026-12-06, exploratory and post hoc: made after all test-person results were seen)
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

- **Demo sample clip replaced (2026-12-07, demo only; no result changes).** The clip is now frames 10-480 and 2810-3270 of
  PM_105 camera 18 (reps 1-5 correct, 17-21 incorrect), the two blocks that camera 18 films from the side
  (`cam17_orientation` "front"). It replaces frames 780-1300 and 1690-2380 (11 reps, all half-profile). We chose the new blocks
  after seeing that the old clip flagged no error and with the person's scores known (Python, MediaPipe camera 18:
  correct 0.392-0.428, incorrect 0.505-0.670; threshold 0.559), so the clip illustrates the demo and is not evidence.
  In a local browser run it counted 10 of 10 reps and flagged 3 of the 5 incorrect reps and none of the 5 correct ones.
  The squat rule's held-out sensitivity on camera 18 is still 0.46. `results/js_parity.json` was re-run with the current
  config and clip.
