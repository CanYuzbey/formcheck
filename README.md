# FormCheck

Home physiotherapy form feedback from a phone camera: off-the-shelf pose estimation (MediaPipe) → joint angles →
repetition counting → guideline rules with cited sources → short feedback in Turkish. No model is trained for the
product; machine learning appears only as an evaluation baseline.

Built for *AI for Medicine: A Global Student Hackathon on the Future of Care* (Dec 2026). Not a medical device.

- **Live demo (no install):** https://canyuzbey.github.io/formcheck/ (sample clip starts with one click; camera optional). Source: `demo/index.html`.
- **Evaluation results:** [results/SUMMARY.md](results/SUMMARY.md) (generated), details in `results/*.json`, `results/e1_angles.md`.
- **Pre-registered protocol:** [docs/prereg.md](docs/prereg.md) (commit `4cb38ae`); rules frozen in commit `3c8b0b1`;
  first test-person result in commit `d5aadc5` (13:18, 13:19 and 13:21 UTC on 2026-12-06; no pre-registration tags exist; the only tag, `landmarks-v1`, marks the landmark release). Commit
  order is our only evidence that the rules were frozen before test results; it cannot prove that test data were not
  looked at earlier.
- **Rule registry and sources:** [docs/rules.md](docs/rules.md), [src/formcheck/rules.py](src/formcheck/rules.py).
  Source check (2026-12-06, details in docs/rules.md): leg abduction (S3) and lunge (S2: both knees about 90°) are
  supported by their sources; the squat cue is a common coaching cue, not supported by S1 (S2 states it for the lunge);
  the push-up line is from S5 but the 160° threshold is our own; the shoulder leaflet (S4) does not contain the arm
  rules. No physiotherapist has reviewed the rules or the Turkish texts.

## Results at a glance

Data: REHAB24-6 (10 healthy adults, 6 exercises, 2 cameras + motion capture, 1,057 usable reps labelled
correct/incorrect). Rules were designed on persons 1–3 and frozen; all numbers below are on held-out persons 4–10
(E1 uses all persons because it fits nothing). Full tables: [results/SUMMARY.md](results/SUMMARY.md). Analyses added
after the first full run are listed in Amendments 2, 3 and 4 of [docs/prereg.md](docs/prereg.md) and marked here.

**E3: does the rule tell correct from incorrect reps?** Within-person AUROC (primary, pre-registered), 95% person-bootstrap CI.

| Exercise (rule) | Mocap 3D | Mocap 2D, cam 17 / 18 | MediaPipe 2D, cam 17 | MediaPipe 2D, cam 18 |
|---|---|---|---|---|
| Push-up (straight body line, literature 160°) | 1.00 | 1.00 / 1.00 | 1.00 [1.00, 1.00]* | 0.94 [0.83, 1.00] |
| Squat (knee over ankle) | 0.94 | 0.74 / 0.81 | 0.79 [0.58, 0.94] | 0.80 [0.69, 0.93] |
| Leg abduction (no trunk lean) | 0.86 | 0.85 / 0.85 | 0.84 [0.74, 0.96] | 0.77 [0.71, 0.83] |
| Arm abduction (keep body still) | 0.76 | 0.69 / 0.51 | 0.60 [0.46, 0.71] | 0.65 [0.60, 0.69] |
| Arm VW (full arm raise) | 0.50 | 0.44 / 0.54 | 0.49 [0.38, 0.55] | 0.56 [0.36, 0.76] |
| Lunge (rear knee 90°, literature) | 0.58 | 0.45 / 0.46 | 0.40 [0.25, 0.53] | 0.42 [0.23, 0.56] |
| **Mean of 6** | **0.773** | **0.694 / 0.695** | **0.686** | **0.689** |
| Logistic regression trained on the same 3 dev persons | 0.844 | 0.759 / 0.815 | 0.778 | 0.658 |
| Logistic regression, leave-one-subject-out (more training people) | 0.928 | 0.865 / 0.893 | 0.820 | 0.777 |

\* Only 5 test persons have both correct and incorrect push-ups (person 5: all 10 reps incorrect; person 7: no push-up
data). All 5 are ranked perfectly, so every bootstrap resample gives 1.00: the CI is degenerate, not a sign of certainty.

**Pre-registered rule-level test** (does a violation at the deployed threshold occur more often in incorrect reps?
two-sided Fisher exact test on the pooled 2×2 table, p < 0.05). Run late, after the first full results. Holm
(across 6 exercises) and a Cochran–Mantel–Haenszel test stratified by person (sensitivity analysis: Fisher ignores
that reps are clustered in persons) are shown alongside. MediaPipe 2D; violation rate in incorrect vs correct reps,
Fisher p; CMH is mentioned where it disagrees or points the other way. All inputs: [results/e3_fisher.md](results/e3_fisher.md).

| Exercise | MediaPipe cam 17 | MediaPipe cam 18 |
|---|---|---|
| Push-up | 0.71 vs 0.48, p = 0.107: **not supported** (CMH p = 3.3e-05) | 0.29 vs 0.00, p = 0.003: supported, also after Holm |
| Squat | 0.50 vs 0.05, p = 1.3e-08: supported, also after Holm | 0.45 vs 0.13, p = 0.00013: supported, also after Holm |
| Leg abduction | 0.57 vs 0.10, p = 6.8e-09: supported, also after Holm | 0.47 vs 0.14, p = 7.8e-05: supported, also after Holm |
| Arm abduction | 0.53 vs 0.36, p = 0.063: not supported (CMH p = 0.008) | 0.71 vs 0.50, p = 0.035: supported, not after Holm (0.104) |
| Arm VW | 0.30 vs 0.41, p = 0.202: not supported | 0.45 vs 0.43, p = 0.862: not supported |
| Lunge | 0.45 vs 0.60, p = 0.084: not supported; CMH OR 0.34, p = 0.017, **wrong direction** | 0.32 vs 0.43, p = 0.283: not supported (CMH OR 0.34) |

What this shows:
- **Validated (CI lower bound > 0.5):** push-up (camera 17 CI degenerate, see \*), squat and leg abduction on both
  cameras; arm abduction on camera 18 only (camera 17: [0.46, 0.71]). Arm VW and lunge are not; on camera 17 the lunge rule
  flags incorrect reps *less* often than correct ones (Fisher, CMH OR 0.34). **Why (exploratory, post hoc; not a bug in
  the code, checked after the test results were seen):** in mocap 3D the incorrect lunges differ in the *front* leg, not
  the rear leg the rule measures. Rear-knee minimum (the rule): dev AUROC 0.77, test 0.585, and per test person from 0.03
  (person 7) to 0.84 (person 8). Front knee over ankle, maximum: dev 1.00, test 0.97; front-knee minimum: 0.06 / 0.06
  (i.e. lower in incorrect reps). In 2D the rear knee is the far leg, probably partly hidden (not tested), and the rule
  falls below 0.5 (0.40-0.46 across the four 2D inputs). Front knee over ankle was in the v0 candidate list
  ([docs/rules.md](docs/rules.md)); on MediaPipe it reaches only 0.68 (camera 18) and 0.67 (camera 17), against 0.93 on mocap 2D camera 18.
  We did not swap the rule and report it as validated. Limitation: the rule was designed on one informative development
  person (person 1 has no lunge data, person 3 did every lunge incorrectly, so only person 2 has both classes). The
  dataset page, as read in the audit, says a physiotherapist suggested different mistakes for each subject, so
  "incorrect" is not one error per exercise, which fits the per-person spread here; one fixed rule per exercise cannot
  capture that. With 7 test persons the bootstrap CIs may be too narrow, so
  "validated" here means "separated reps on these 7 people", not more.
- **What the demo uses (changed after the results, Amendment 3):** each exercise takes its threshold from the lab
  camera that mostly films it from near the recommended view: camera 17 (front) for arm abduction, arm VW and leg
  abduction, camera 17 (side) for push-up, camera 18 (side) for lunge and squat. So the demo gives feedback for leg
  abduction and squat only. It gives none for push-up (camera 17: within-person AUROC 1.00 but the pre-registered Fisher
  test is not supported, p = 0.107, specificity 0.52), arm abduction (camera 17 not validated), arm VW and lunge. The demo's
  "validated" flag now requires both the CI lower bound > 0.5 and the pre-registered Fisher verdict (it required only the
  CI until 2026-12-06; the protocol says feedback text is supported only if the Fisher test passes). Before, every
  threshold came from camera 18, which sees the standing exercises mostly from the side while the demo asked for a front view.
  **Correction (2026-12-06, [Amendment 5](docs/prereg.md)):** "films it from the recommended view" holds for only about half
  of the reps. 35 of the 64 videos contain two body orientations and 462 of the 1,057 reps are labelled half-profile
  (push-up is the exception: all 96 reps are profile). The camera view was measured at the first rep of each video only.
  The per-view table below shows that this matters.
- The pre-registered Fisher verdict agrees for squat and leg abduction, but not everywhere: push-up on camera 17 has
  within-person AUROC 1.00 yet pooled Fisher is not significant at the fixed literature threshold: within each person
  incorrect reps score higher, but the fixed threshold also flags 48% of correct reps (stratified by person, CMH p = 3.3e-05). Pooled and stratified tests can disagree in either
  direction. Supported by the pre-registered rule: 2/6 rules (camera 17), 4/6 (camera 18); 2/6 and 3/6 after Holm.
- **Where the accuracy goes (exploratory paired comparison, same reps, person bootstrap).** MediaPipe vs mocap
  projected into the same camera: mean difference −0.009 [−0.073, +0.051] (camera 17) and −0.006 [−0.043, +0.023]
  (camera 18), so no measurable drop on average; per exercise it goes both ways (camera 18: arm abduction +0.136
  [+0.044, +0.257], leg abduction −0.076 [−0.159, −0.004]). Losing depth costs more: mocap 2D − mocap 3D −0.079
  [−0.108, −0.057] on camera 18; on camera 17 −0.079 [−0.149, +0.007], the CI just reaches 0.
- A logistic regression on the same three development people is better than the rules on camera 17 (0.778 vs 0.686)
  and worse on camera 18 (0.658 vs 0.689). With more labelled people (LOSO) ML is clearly better. We keep rules for
  explainability and because each threshold is one explicit number a physiotherapist could adjust (there is no editing
  interface yet), not because they score higher.
- **Fixed thresholds miss many incorrect reps.** At the deployed thresholds, squat on camera 18 has sensitivity 0.45
  (20/44), specificity 0.87. Two causes are both present: (a) people differ in their baseline score (squat, camera 18:
  median score of correct reps ranges from 0.285 to 0.486 across the 9 persons with squat data, 0.285 to 0.427 across the
  test persons; computed from `results/cache/features_mp_c18.pkl`, no results file lists the per-person medians), and (b) the view: the same person scores lower in the half-profile block than in the side-view block
  (correct reps only, all 9 persons including dev persons 1-3: lower in 8 of 9, by 0.03 to 0.21, and higher by 0.05 in person 8). Within the side view alone the
  median score of correct reps still ranges from 0.31 to 0.54 across the 9 persons. So one threshold for everybody
  fits some people, and some views, much better than others.
- **Per-view split (Amendment 5: exploratory, post hoc, no confidence intervals; 61 reps and 6 test persons per row).**
  Test persons 4-10, deployed thresholds. "Side view" = reps the dataset labels `front` on camera 17 (camera 18 sees
  them from the side); "half-profile" = reps labelled half-profile.

  | Rule, camera | Reps | n (incorrect / correct) | Within-person AUROC | Sensitivity | Specificity | Median score, correct / incorrect |
  |---|---|---|---|---|---|---|
  | Squat, camera 18, side view | 61 | 20 / 41 | 1.00 | 0.80 (16/20) | 0.76 (31/41) | 0.43 / 0.63 |
  | Squat, camera 18, half-profile | 61 | 24 / 37 | 0.92 | 0.17 (4/24) | 1.00 (37/37) | 0.32 / 0.44 |
  | Squat, camera 18, both (reported) | 122 | 44 / 78 | 0.80 | 0.45 (20/44) | 0.87 (68/78) | 0.36 / 0.55 |
  | Leg abduction, camera 17, front view | 69 | 27 / 42 | 0.88 | 0.78 (21/27) | 0.86 (36/42) | 8.5 / 16.9 deg |
  | Leg abduction, camera 17, half-profile | 63 | 22 / 41 | 0.95 | 0.32 (7/22) | 0.95 (39/41) | 3.5 / 8.7 deg |
  | Leg abduction, camera 17, both (reported) | 132 | 49 / 83 | 0.84 | 0.57 (28/49) | 0.90 (75/83) | 5.2 / 14.7 deg |

  Within a view the rule separates correct from incorrect reps well; across views the same threshold does not fit.
  Reproduce: `python eval/e3_per_view.py` (needs pandas >= 3 to read the cached tables) -> [results/e3_per_view.md](results/e3_per_view.md).
  The earlier squat clip in the demo was entirely half-profile, which is why it flagged nothing; the current clip (side view, see Demo check) flags 3 of its 5 incorrect reps.

**E1: angle accuracy of MediaPipe vs motion capture projected into the same camera** (all frames inside reps; degrees).

| Angle | Median, cam 17 / 18 | 90th pct, cam 17 / 18 |
|---|---|---|
| Trunk lean | 1.4 / 2.3 | 5.3 / 6.5 |
| Hip | 3.5 / 3.5 | 8.2 / 9.4 |
| Knee | 3.9 / 5.5 | 13.8 / 13.1 |
| Shoulder | 7.0 / 7.0 | 17.2 / 27.1 |
| Elbow | 6.5 / 8.2 | 21.0 / 36.0 |

Overall median 4.8°, MAE 8.4°, 90th percentile 15.7°. On camera 17, MAE is 6.5° in front-view sessions, 7.6° in
half-profile and 10.4° in profile; profile sessions are all push-ups, so view and exercise are confounded there
(within arm and leg abduction, half-profile is also worse than front). Error is larger for landmarks MediaPipe marks
as poorly visible (14.6% of angle-frames have a landmark with visibility < 0.5). Room lights on/off made no difference
on camera 17 (MAE 7.0° both), but on camera 18 MAE is 11.0° with lights off against 9.2° with lights on; the comparison is
not adjusted for exercise or view, which are distributed differently between the lighting sessions (e.g. lunge: 20 reps
with lights off, 154 on). A pose was detected in every frame. Mocap joint centres and MediaPipe landmarks are not
defined identically (e.g. hip joint centre vs surface landmark), so part of this error is definitional.

**E2: repetition counting** (one set = one video, held-out persons). The primary counting window (1 s before the first
to 1 s after the last annotated rep) is derived from the annotations and therefore optimistic; full-video numbers in
brackets. MediaPipe 2D: mean absolute count error 2.59 [2.85] (camera 17) and 2.99 [3.21] (camera 18) reps per set of
~20; exact count in 26% / 30% of sets. Squat on camera 18: 0.33 [1.0], exact in 5 of 6 sets. Leg abduction and arm
exercises count worst; arm abduction over-counts on camera 17 and under-counts on camera 18 (signed error +1.67 / −3.5).
On mocap 3D the same counter has error 1.62 [2.01].

**Demo counter (exploratory, after seeing test numbers).** The browser uses a streaming counter, evaluated with the
same protocol through a line-by-line Python port (`results/e2_stream.md`). The first version, on the raw per-frame
signal, had count error 8.68 [9.74] on MediaPipe camera 18 vs 2.99 for the offline counter. After seeing this we added
a causal 0.3 s moving average and a 1.0 s minimum period (both taken from the offline method, not tuned) and
re-selected only the minimum prominence on dev persons: now 2.61 [2.71] (camera 18; 2.79 [3.08] on camera 17, which
the demo now uses for four exercises). This change was made after looking at test-person numbers
([Amendment 2](docs/prereg.md)). Its rep windows match annotated reps less well (mean IoU 0.47 vs
0.57 offline), and the demo's rule score is computed on these streaming windows.

**Demo check.** (1) *Code:* the functions `frameSignals`, `countSignal`, `ruleScore`, `newState`, `step` are extracted
from `demo/index.html` and run under Node on the cached MediaPipe landmarks of the sample person (camera 18); against
the Python pipeline the per-frame signals differ by at most 8.8e-10, rule scores by 2.9e-10, and rep counts and rep
frames are identical for all 6 exercises ([results/js_parity.json](results/js_parity.json); re-run on 2026-12-07 with the current demo config and sample clip; until then the committed result described the config before Amendment 3). (2) *Browser:* the page
processes the sample clip frame by frame (deterministic seeking, not real-time playback). *Current clip (2026-12-07):* the demo's sample clip was replaced (2026-12-07): it is now frames 10-480 and 2810-3270 of the same video, the two blocks camera 18 films from the side (5 correct + 5 incorrect reps). We chose these blocks after seeing that the earlier, all-half-profile clip (frames 780-1300 and 1690-2380, 11 reps) flagged no error and knowing the person's scores, so the clip is an illustration, not evidence. With the current clip the parity check was re-run (`results/js_parity.json`, current config: squat count 10 = annotated 10, rep frames identical) and the page, run locally in the browser, counted 10 of 10 reps and flagged 3 of the 5 incorrect reps (browser scores 0.64, 0.63, 0.67 flagged; 0.50, 0.53 not) and none of the 5 correct reps (0.39-0.42) at the fixed threshold 0.559. Across held-out people this threshold catches only 0.46 of incorrect squat reps on camera 18, so the clip looks better than the rule does. *Earlier clip (until 2026-12-07), kept here as it was reported:* the page counted 11 of 11 reps; a
second run in the same page changed three rep scores by 0.01 (MediaPipe keeps tracking state between runs; not logged). The page
runs MediaPipe on a downscaled copy of the clip, so its scores differ slightly from Python on the original video.
(3) *What the earlier clip showed (frames 780–1300 and 1690–2380, replaced on 2026-12-07; kept here as a record):* at the fixed squat threshold 0.559 no rep of the clip is flagged (Python scores on the original
video 0.29–0.54), although the incorrect reps score higher than the correct ones (within the clip: 5 of the 6 incorrect
reps above every correct rep; across the whole video the first five correct reps, filmed from the side, score 0.39–0.43
and are above four of those six incorrect reps). All 11 clip reps are half-profile, not the side view the page asks the
user to film. This is the sensitivity problem above, shown as it is rather than tuned away. The page
calls the clip a "favourable case" because the squat rule has the third-highest test AUROC (0.80) of the six values
the demo uses and the clip comes from camera 18, the camera the squat threshold was calibrated on, not because the
errors get flagged. After the per-exercise camera change (Amendment 3) the sample clip was re-run in the browser: again 11 of 11
reps, no console errors, and each exercise's rule panel names its source camera (17 for arm abduction, arm VW,
push-up, leg abduction; 18 for lunge and squat).

**Accuracy exploration (Amendment 4: exploratory, made after all original test results were known; nothing is deployed).**
Seven candidate changes were each designed on development persons 1–3, written down, and then run once on the test
persons ([results/amendment4/SUMMARY.md](results/amendment4/SUMMARY.md), [docs/prereg.md](docs/prereg.md) sections
4.1–4.12). Rules, thresholds, the demo and every number above are unchanged. A per-session baseline from the first three
reps gave no reliable gain. A lunge rule on the front shin (the leg the dataset's incorrect lunges actually differ in)
raised MediaPipe within-person AUROC on the side camera from 0.42 to 0.92 [0.90, 0.96], but only to 0.69 from the front
camera. MediaPipe 3D world landmarks did not help. A rep-counter threshold relative to the person's own rep size cut the
mean count error on the demo cameras from 1.95 to 1.34 reps per set (difference −0.61 [−1.02, −0.25]), almost all of it
from arm abduction, and it was not a blind prediction. These are leads that need new persons to confirm, not results.

## Reproduce the evaluation

Tested on Windows 11, Python 3.12, CPU only. Requires Python >= 3.12 (`requirements-lock.txt` pins numpy 2.5.5, which
needs it).

```
git clone https://github.com/CanYuzbey/formcheck && cd formcheck
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: . .venv/bin/activate
pip install -e . pytest
pytest -q                         # the JS parity test needs Node.js and the cached landmarks; it skips otherwise
```

Data (the raw dataset is not included; CC BY-NC 4.0, non-commercial research use. The committed feature tables
`results/cache/*.pkl`, the demo clip and the landmark release are derived from REHAB24-6 and are CC BY-NC 4.0 derivatives):

1. Download REHAB24-6 from Zenodo, doi:[10.5281/zenodo.13305826](https://doi.org/10.5281/zenodo.13305826):
   `Segmentation.csv`, the 30 fps `2d_joints` and `3d_joints` folders, and `videos.zip`.
2. Arrange as
   ```
   <REHAB_ROOT>/Segmentation.csv
   <REHAB_ROOT>/2d_joints/Ex1..Ex6/PM_xxx-c17-30fps.npy, PM_xxx-c18-30fps.npy
   <REHAB_ROOT>/3d_joints/Ex1..Ex6/PM_xxx-30fps.npy
   <REHAB_ROOT>/videos/Ex1..Ex6/PM_xxx-Camera17-30fps.mp4, PM_xxx-Camera18-30fps-transposed.mp4
   ```
   and set `REHAB_ROOT` (default: `data/rehab24-6` inside the repo).
3. Download the pose model:
   `models/pose_landmarker_full.task` from
   `https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task`

**Recommended path: precomputed landmarks, no videos, no MediaPipe run.** The MediaPipe landmarks of all 130 videos
are a release asset: https://github.com/CanYuzbey/formcheck/releases/tag/landmarks-v1 , file `mp_full_landmarks.zip`
(247 MB, SHA-256 `496f624f9d0305ec5765fb8c2aea7feb53027d19d33cefe501c4e85426f3e9d5`; derived from REHAB24-6, CC BY-NC
4.0). You still need `Segmentation.csv` and the `2d_joints`/`3d_joints` folders from Zenodo (steps 1-2), but not
`videos.zip` or the pose model.

```
# unzip mp_full_landmarks.zip in the repo root (creates results/cache/mp_full/, 130 files)
python eval/run_all.py             # E1-E3 from the cached landmarks
```

Tested on a fresh clone of commit `e04d893` (Windows 11, Python 3.12, CPU; no log of this run is committed): `pip install -r requirements-lock.txt -e .`,
asset downloaded and SHA-256 checked, `python eval/run_all.py` exited 0 and `git diff` was empty afterwards, i.e. every
committed results file, `results/SUMMARY.md` and `demo/config.json` was reproduced byte-identically. A separate fresh
clone with the lock file gave `pytest`: 82 passed, 1 skipped (JS parity skips without the landmark cache). Changes made
after `e04d893` (per-exercise demo cameras, Amendment 3) were not part of that check.

**Full path: run MediaPipe yourself** (needs `videos.zip` and the pose model, steps 1-3):

```
python eval/run_all.py --extract   # MediaPipe over 130 videos (~1-1.5 h on 8 CPU workers), then E1-E3
```

`run_all.py` writes `results/e1_angles.{json,md}`, `results/e2_reps.json`, `results/e2_stream.{json,md}`,
`results/e3_<input>.json`, `results/e3_fisher.{json,md}`, `results/e3_paired.{json,md}`, `demo/config.json`,
`results/js_parity.json` (only if Node.js is installed; otherwise it says so and keeps the existing file) and
`results/SUMMARY.md`. Randomness: the person bootstrap and gradient boosting use seed 0;
everything else is deterministic (a second run in the same environment gives byte-identical JSON). Exact library
versions are in `requirements-lock.txt` (`pip install -r requirements-lock.txt`). Against the mocap E3 numbers committed earlier
(`d5aadc5`), rules and logistic regression reproduce exactly; gradient boosting differs by up to 0.008 AUROC in one
exercise (arm abduction, LOSO). The cause is likely different library versions; this was not verified. Per-rep feature tables are committed in `results/cache/*.pkl` (they need **pandas >= 3** to load; `pd.read_pickle`
fails on pandas 2.x), so E3 can be re-run without the videos: `python eval/e3_correctness.py results/cache/features_mp_c17.pkl mp_c17`.

| Step | Script | What it measures |
|---|---|---|
| Pose | `scripts/extract_pose.py` | MediaPipe 2D image landmarks, 3D world landmarks, visibility per frame |
| E1 | `eval/e1_angles.py` | Angle error (°) of MediaPipe 2D vs mocap projected into the same camera |
| E2 | `eval/e2_reps.py` | Rep-count error per set and temporal IoU vs annotated reps |
| E2-stream | `eval/e2_stream.py` | The demo's streaming counter (Python port, `src/formcheck/stream_reps.py`) under the E2 protocol (exploratory) |
| E3 | `eval/e3_correctness.py`, `eval/e3_mp.py` | Correct vs incorrect reps: frozen rules vs ML baselines, on mocap 3D, mocap 2D and MediaPipe inputs |
| E3 rule test | `eval/e3_fisher.py` | Pre-registered Fisher exact test per rule, Holm, CMH by person (sensitivity) |
| E3 paired | `eval/e3_paired.py` | Paired person-bootstrap difference in AUROC between inputs (exploratory) |
| Demo config | `eval/export_demo_config.py` | Thresholds, validation flags, counter parameters, camera guidance → `demo/config.json` |
| Parity | `tests/test_js_parity.py` | Demo JavaScript vs Python on the same landmarks (needs Node.js) |

## Method

1. **Pose:** MediaPipe Pose Landmarker (full) on each frame; 33 landmarks with visibility.
2. **Angles:** knee, hip, elbow, shoulder, trunk lean, body line (shoulder–hip–ankle), knee-over-ankle offset,
   wrist height. One definition shared by the mocap and MediaPipe skeletons (`src/formcheck/features.py`).
3. **Repetitions:** Savitzky–Golay smoothing, peak detection with a minimum prominence (chosen on development
   persons) and a 1 s minimum period; a rep runs from rest to rest (`src/formcheck/reps.py`). The browser cannot look
   ahead, so the demo uses a streaming version (causal 0.3 s moving average, same 1 s minimum period, its own
   dev-selected prominence; `src/formcheck/stream_reps.py` is its Python port).
4. **Rules:** one frozen rule per exercise, each tied to a cited source (NSCA, NHS leaflets, FitnessGram, Straub &
   Powers 2024). Verification (2026-12-06): the leg abduction source (South Tees NHS) and the lunge source (S2, both
   knees about 90°) support their rules; arm abduction and arm VW are common physiotherapy cues that are not in the cited
   leaflet; the squat cue is a common coaching cue that S1 does not support (S2 states it for the lunge) and current
   literature does not treat forward knee travel as an error in itself; the push-up 160° is our own threshold
   (S5 gives only "straight line") ([docs/rules.md](docs/rules.md)). Thresholds are either the
   literature number or, where the source gives only a direction ("do not lean"), fitted on development persons 1–3
   only (Youden).
5. **Feedback:** the rule's Turkish sentence; "not sure, ask your physiotherapist" when the landmarks the rule needs
   are not visible (mean visibility < 0.5; this gate is not evaluated). Exercises whose rule failed on held-out persons
   give no feedback.

Why rules instead of a classifier: public labelled rehab data is tiny (10 people here) and learned models pick up
person-specific shortcuts; rules are explainable, and each threshold is an explicit number in `demo/config.json` that a
physiotherapist could adjust for one patient (no editing interface exists yet).

## Demo

`demo/index.html` runs MediaPipe Tasks Vision in the browser (WebAssembly; video never leaves the device). It plays a
held-out sample clip (REHAB24-6 person 6, squat, camera 18, side view; 5 correct + 5 incorrect reps by the dataset label; chosen knowing the scores, see Demo check) or uses
your camera, draws the skeleton, counts reps and gives the rule feedback, next to the dataset's own label for each rep.
Thresholds come from `demo/config.json`, produced by `eval/export_demo_config.py` from the results.

- **Per-exercise source camera:** each exercise's threshold, validation flag and counter parameter come from the lab
  camera that mostly films it from near the recommended view (camera 17: arm abduction, arm VW, leg abduction, push-up; camera 18:
  lunge, squat), decided from measured camera geometry (taken at the first rep of each video) but after the results were
  known (Amendment 3). That camera films the recommended view in only about half of the reps (Amendment 5). Feedback is
  given for leg abduction and squat; push-up, arm abduction, arm VW and lunge show "rule not validated, no feedback".
- **Rule panel:** shows the rule, its source with a "source verified" or "unverified source" badge (arm abduction, arm
  VW and squat), the source camera, the threshold, test AUROC with CI, and sensitivity/specificity at that threshold. (right/left) can be chosen for arm abduction, leg abduction and lunge; default right, as in the dataset.
- **Camera placement** is shown per exercise: side view for squat, lunge and push-up, because those rules measure
  sagittal quantities (knee over ankle, knee angle, body line); front view for leg abduction, arm abduction and arm VW
  (sideways trunk lean, arm height). This guidance comes from the rule definitions, not from our evaluation, and it has
  a cost: E1 suggests larger MediaPipe angle error in profile views (confounded with exercise, see above), but the
  squat and lunge rules only measure what they claim from the side.
- **Calibration note:** the thresholds come from the lab cameras of the dataset; none was tested on a laptop or phone
  camera.
- **Live overlay (camera and sample clip):** thin green lines with small red dots on the tracked joints when MediaPipe's
  visibility is at least 0.5, amber and dashed below; the live value of what the current rule measures next to its
  joint; the rep count as a number; and the rule's verdict as outlined text when a rep ends. Drawing only: the five
  parity-checked functions are unchanged and the sample clip is still counted in full (10 of 10 on the current clip). A fullscreen button enlarges the video.
- **Frame outline and movement check (live camera only, not evaluated):** the outline is green when shoulders, hips,
  knees and ankles are inside the image (1% margin) and at least one side of each pair is visible (visibility at least
  0.5). After 0.7 s outside it turns red ("BODY OUTSIDE FRAME"). It turns amber ("TOO MUCH MOVEMENT") for 1 s whenever
  both ankle landmarks travel more than 0.25 trunk lengths within 0.6 s (walking, jumping, dancing). No reps are
  counted while it is red or amber; the rep in progress is dropped. Both were set by looking at one phone recording of
  one person (Galaxy A55 front camera, about 9 fps; the movement limit sits above the 0.19 seen during its 5 squats)
  and checked only by replaying that same recording, so the result is optimistic: the count went from 45 to 5, exactly
  the 5 real squats; 2 squats done with the feet out of frame and 38 counts that were not squats were no longer
  counted. The recording contains walking and furniture moving but no jumping or dancing, and it is not in the
  repository, so this figure cannot be reproduced from it. Exercises that move both feet at once would be paused by
  the movement check. For exercises marked not validated the live value is shown without a target. A green outline
  does not mean the measurement is correct.

Serve locally: `python -m http.server -d demo 8000` → http://localhost:8000. Hosted: `.github/workflows/pages.yml` publishes `demo/` to GitHub Pages on every push to `main` (Settings → Pages → Source: GitHub Actions).

## Limitations

- REHAB24-6 has 10 healthy adults who *simulated* the errors; there is no patient data in this evaluation.
- Test set is 7 persons; confidence intervals are wide, and person-bootstrap CIs with 7 persons may still be too
  narrow. Reps are clustered in persons; the pre-registered pooled Fisher test ignores this (CMH shown as sensitivity).
- The pre-registered Fisher test, the paired comparison and the streaming-counter evaluation were added after the
  first full results; the demo counter's smoothing was added after seeing its test-person error (Amendment 2); the
  demo's per-exercise source camera was chosen after the results were known (Amendment 3).
- Pre-registration rests on commit order only (no pre-registration tags; commits minutes apart).
- No physiotherapist or clinician has reviewed the rules, thresholds or Turkish feedback texts.
- Rule sources: S3 (leg abduction) and S2 (lunge) support their rules; the squat cue is not supported by S1; the
  push-up 160° is our own threshold; the arm rules are not in the cited S4 leaflet (levels 2 and 3 not checked).
- Push-up on camera 17: AUROC 1.00 from 5 test persons, degenerate CI; at the fixed 160° line it flags 48% of
  correct push-up reps (specificity 0.52) and the pre-registered Fisher test is not supported, so the demo gives no
  push-up feedback. The fixed line is arbitrary per person (all five correct reps of person 9 are flagged; none of
  person 5's ten incorrect reps is).
- The visibility gate ("not sure, ask your physiotherapist") is not evaluated.
- E2's primary counting window is derived from the annotations (optimistic); full-video counts are reported too.
- Camera-placement guidance and the working-side selector in the demo are not evaluated.
- The live-camera frame outline and movement check (both pause counting) are not evaluated; they were set on one phone
  recording of one person. Movements that keep the feet in place but are not the exercise can still be counted.
- No validation on Turkish home videos, phones, clothing or rooms other than the dataset lab.
- Two of six rules (arm VW, lunge) do not separate correct from incorrect reps on held-out persons.
- "Validated" in the demo is not an end-to-end result: E3 scores the rules on the annotated rep boundaries, whereas the demo
  scores streaming windows that match the annotated reps with mean IoU about 0.47; no number here evaluates rule verdicts
  on streaming windows except the single sample clip.
- The arm VW rule was fitted on the development persons and does not hold on held-out ones (mocap 3D within-person AUROC
  0.90 on persons 1-3, 0.50 on persons 4-10); arm abduction falls the same way (0.96 to 0.76).
- Every rule score uses the raw minimum or maximum over the rep, with no smoothing and no masking of low-visibility frames,
  so one bad landmark frame can decide a verdict (read from the code, effect not measured; future work).
- Trunk lean is an unsigned angle to the vertical, so in 2D forward and sideways lean mix and a sway through vertical
  folds at zero; the feedback says "do not lean sideways" for any lean the camera sees.
- Person-bootstrap CIs with 5-7 persons can be narrower than the spread across persons (arm abduction, camera 18: CI
  [0.60, 0.69], per-person AUROCs 0.44 to 0.74); the per-person AUROCs of the two rules the demo gives feedback for are all
  above 0.5 (squat, camera 18: 0.62 to 1.00; leg abduction, camera 17: 0.68 to 1.00).
- The development set is small: squat person 2 has 1 incorrect rep of 22, and the calibrated thresholds are Youden points
  fitted on at most three people.
- Several decisions were made after seeing test numbers (rep boundaries for IoU, streaming-counter smoothing, the late Fisher
  test, the per-exercise source camera): the demo displays test AUROCs for rules that were switched on or off using those
  same AUROCs, so the displayed values are optimistic, and the rules-versus-logistic-regression comparison has no interval
  (0.686 against 0.778 on camera 17 is not a tested difference).
- Not a medical device; it does not diagnose or prescribe.

## Attribution

- Data: REHAB24-6, Černek A., Sedmidubsky J., Budikova P., Jánošová M., Katzer L., Procházka M., Zenodo 2024,
  doi:10.5281/zenodo.13305826, CC BY-NC 4.0. Paper: Černek, Sedmidubsky, Budikova, "REHAB24-6: Physical Therapy
  Dataset for Analyzing Pose Estimation Methods", SISAP 2024 (Springer). The demo clip is a trimmed, downscaled
  excerpt used non-commercially with attribution.
- Pose model: Google MediaPipe Pose Landmarker (Apache-2.0); Bazarevsky V., Grishchenko I., Raveendran K., Zhu T.,
  Zhang F., Grundmann M., "BlazePose: On-device Real-time Body Pose tracking", arXiv:2006.10204 (2020).
- Libraries: NumPy, SciPy, pandas, scikit-learn, OpenCV, MediaPipe Tasks Vision (JS).
- Rule sources: see [docs/rules.md](docs/rules.md).
- Code: MIT licence ([LICENSE](LICENSE)). The licence covers the code only; REHAB24-6 data and the demo clip stay under CC BY-NC 4.0.
