# FormCheck

Home physiotherapy form feedback from a phone camera: off-the-shelf pose estimation (MediaPipe) → joint angles →
repetition counting → guideline rules with cited sources → short feedback in Turkish. No model is trained for the
product; machine learning appears only as an evaluation baseline.

Built for *AI for Medicine: A Global Student Hackathon on the Future of Care* (Dec 2026). Not a medical device.

- **Live demo (no install):** https://canyuzbey.github.io/formcheck/ (sample clip starts with one click; camera optional). Source: `demo/index.html`.
- **Evaluation results:** [results/SUMMARY.md](results/SUMMARY.md) (generated), details in `results/*.json`, `results/e1_angles.md`.
- **Pre-registered protocol:** [docs/prereg.md](docs/prereg.md) (commit `4cb38ae`); rules frozen in commit `3c8b0b1` before any test-person number was computed.
- **Rule registry and sources:** [docs/rules.md](docs/rules.md), [src/formcheck/rules.py](src/formcheck/rules.py).

## Results at a glance

Data: REHAB24-6 (10 healthy adults, 6 exercises, 2 cameras + motion capture, 1,057 usable reps labelled
correct/incorrect). Rules were designed on persons 1–3 and frozen; all numbers below are on held-out persons 4–10
(E1 uses all persons because it fits nothing). Full tables: [results/SUMMARY.md](results/SUMMARY.md).

**E3: does the rule tell correct from incorrect reps?** Within-person AUROC (primary, pre-registered), 95% person-bootstrap CI.

| Exercise (rule) | Mocap 3D | Mocap 2D, cam 17 / 18 | MediaPipe 2D, cam 17 | MediaPipe 2D, cam 18 |
|---|---|---|---|---|
| Push-up (straight body line, literature 160°) | 1.00 | 1.00 / 1.00 | 1.00 [1.00, 1.00] | 0.94 [0.83, 1.00] |
| Squat (knee over ankle) | 0.94 | 0.74 / 0.81 | 0.79 [0.58, 0.94] | 0.80 [0.69, 0.93] |
| Leg abduction (no trunk lean) | 0.86 | 0.85 / 0.85 | 0.84 [0.74, 0.96] | 0.77 [0.71, 0.83] |
| Arm abduction (keep body still) | 0.76 | 0.69 / 0.51 | 0.60 [0.46, 0.71] | 0.65 [0.60, 0.69] |
| Arm VW (full arm raise) | 0.50 | 0.44 / 0.54 | 0.49 [0.38, 0.55] | 0.56 [0.36, 0.76] |
| Lunge (rear knee 90°, literature) | 0.58 | 0.45 / 0.46 | 0.40 [0.25, 0.53] | 0.42 [0.23, 0.56] |
| **Mean of 6** | **0.773** | **0.694 / 0.695** | **0.686** | **0.689** |
| Logistic regression trained on the same 3 dev persons | 0.844 | 0.759 / 0.815 | 0.778 | 0.658 |
| Logistic regression, leave-one-subject-out (more training people) | 0.928 | 0.865 / 0.893 | 0.820 | 0.777 |

What this shows:
- Four of six rules separate correct from incorrect reps on held-out people from MediaPipe video (CI above 0.5 on at
  least one camera): push-up, squat, leg abduction, arm abduction. **Arm VW and lunge do not**; the lunge rule is
  below chance. The demo gives no feedback for those two.
- Going from a phone-like camera to MediaPipe costs almost nothing beyond the 3D→2D projection itself
  (mocap 2D 0.694/0.695 vs MediaPipe 2D 0.686/0.689); the larger drop is 3D → 2D (0.773 → ~0.69).
- A logistic regression on the same three development people is better than the rules on camera 17 (0.778 vs 0.686)
  and worse on camera 18 (0.658 vs 0.689). With more labelled people (LOSO) ML is clearly better. We keep rules for
  explainability and per-patient editing, not because they score higher.
- **Fixed thresholds miss many incorrect reps.** At the deployed thresholds, squat on camera 18 has sensitivity 0.46,
  specificity 0.87. People differ in their baseline score (squat, camera 18: median score of correct reps ranges from
  0.28 to 0.49 across the 9 persons with squat data), so one threshold for everybody fits some people much better than others.

**E1: angle accuracy of MediaPipe vs motion capture projected into the same camera** (all frames inside reps; degrees).

| Angle | Median, cam 17 / 18 | 90th pct, cam 17 / 18 |
|---|---|---|
| Trunk lean | 1.4 / 2.3 | 5.3 / 6.5 |
| Hip | 3.5 / 3.5 | 8.2 / 9.4 |
| Knee | 3.9 / 5.5 | 13.8 / 13.1 |
| Shoulder | 7.0 / 7.0 | 17.2 / 27.1 |
| Elbow | 6.5 / 8.2 | 21.0 / 36.0 |

Overall median 4.8°, MAE 8.4°, 90th percentile 15.7°. Error grows when the camera sees the body from the side
(camera 17: MAE 6.5° front, 7.6° half-profile, 10.4° profile) and with landmarks MediaPipe marks as poorly visible
(14.6% of angle-frames have a landmark with visibility < 0.5). Room lights on/off made no difference on camera 17
(MAE 7.0° both). A pose was detected in every frame. Mocap joint centres and MediaPipe landmarks are not defined
identically (e.g. hip joint centre vs surface landmark), so part of this error is definitional.

**E2: repetition counting** (one set = one video, held-out persons). MediaPipe 2D: mean absolute count error 2.6
(cam 17) and 3.0 (cam 18) reps per set of ~20; exact count in 26% / 30% of sets. Squat on camera 18: error 0.33, exact
in 5 of 6 sets. Leg abduction and arm exercises count worst. On mocap 3D the same counter has error 1.6. The
minimum-prominence parameter was chosen on dev persons; for arm abduction every candidate value was exact on dev, the
tie went to the smallest, and it over-counts on test persons (reported, not re-tuned).

**Demo check:** the browser implementation gives the same rule scores as the Python evaluation on the sample clip
(browser vs Python: e.g. 0.32 vs 0.30, 0.48 vs 0.40; the browser uses a 480p copy of the clip). It counts 11 of 11 reps. At the fixed squat threshold it flags none of the 6
incorrect reps, although 5 of the 6 incorrect reps score above every correct rep of the same person; this is the sensitivity
problem above, shown as it is rather than tuned away.

## Reproduce the evaluation

Tested on Windows 11, Python 3.12, CPU only.

```
git clone https://github.com/CanYuzbey/formcheck && cd formcheck
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: . .venv/bin/activate
pip install -e . pytest
pytest -q
```

Data (not redistributed here; CC BY-NC 4.0, non-commercial research use):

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

Run everything:

```
python eval/run_all.py --extract   # MediaPipe over 130 videos (~1-1.5 h on 8 CPU workers), then E1-E3
python eval/run_all.py             # same, reusing cached landmarks in results/cache/mp_full
```

`run_all.py` writes `results/e1_angles.{json,md}`, `results/e2_reps.json`, `results/e3_<input>.json`,
`results/SUMMARY.md` and `demo/config.json`. Randomness: the person bootstrap and gradient boosting use seed 0;
everything else is deterministic (a second run in the same environment gives byte-identical JSON). Exact library
versions are in `requirements-lock.txt` (`pip install -r requirements-lock.txt`). The mocap E3 numbers committed earlier
(`d5aadc5`) were produced with other library versions; rules and logistic regression reproduce exactly, gradient
boosting differs by up to 0.008 AUROC in one exercise. Per-rep feature tables are committed in `results/cache/*.pkl`,
so E3 can be re-run without the videos: `python eval/e3_correctness.py results/cache/features_mp_c17.pkl mp_c17`.

| Step | Script | What it measures |
|---|---|---|
| Pose | `scripts/extract_pose.py` | MediaPipe 2D image landmarks, 3D world landmarks, visibility per frame |
| E1 | `eval/e1_angles.py` | Angle error (°) of MediaPipe 2D vs mocap projected into the same camera |
| E2 | `eval/e2_reps.py` | Rep-count error per set and temporal IoU vs annotated reps |
| E3 | `eval/e3_correctness.py`, `eval/e3_mp.py` | Correct vs incorrect reps: frozen rules vs ML baselines, on mocap 3D, mocap 2D and MediaPipe inputs |

## Method

1. **Pose:** MediaPipe Pose Landmarker (full) on each frame; 33 landmarks with visibility.
2. **Angles:** knee, hip, elbow, shoulder, trunk lean, body line (shoulder–hip–ankle), knee-over-ankle offset,
   wrist height. One definition shared by the mocap and MediaPipe skeletons (`src/formcheck/features.py`).
3. **Repetitions:** Savitzky–Golay smoothing, peak detection with a minimum prominence (chosen on development
   persons) and a 1 s minimum period; a rep runs from rest to rest (`src/formcheck/reps.py`).
4. **Rules:** one frozen rule per exercise, each tied to a source (NSCA, NHS leaflets, FitnessGram, Straub & Powers
   2024). Thresholds are either the literature number or, where the source gives only a direction ("do not lean"),
   fitted on development persons 1–3 only (Youden).
5. **Feedback:** the rule's Turkish sentence; "not sure, ask your physiotherapist" when the landmarks the rule needs
   are not visible (mean visibility < 0.5). Exercises whose rule failed on held-out persons give no feedback.

Why rules instead of a classifier: public labelled rehab data is tiny (10 people here) and learned models pick up
person-specific shortcuts; rules are explainable and a physiotherapist can change a threshold per patient.

## Demo

`demo/index.html` runs MediaPipe Tasks Vision in the browser (WebAssembly; video never leaves the device). It plays a
held-out sample clip (REHAB24-6 person 6, squat, camera 18; 5 correct + 6 incorrect reps by the dataset label) or uses
your camera, draws the skeleton, counts reps and gives the rule feedback, next to the dataset's own label for each rep.
Thresholds come from `demo/config.json`, produced by `eval/export_demo_config.py` from the results.

Serve locally: `python -m http.server -d demo 8000` → http://localhost:8000. Hosted: `.github/workflows/pages.yml` publishes `demo/` to GitHub Pages on every push to `main` (Settings → Pages → Source: GitHub Actions).

## Limitations

- REHAB24-6 has 10 healthy adults who *simulated* the errors; there is no patient data in this evaluation.
- Test set is 7 persons; confidence intervals are wide.
- No validation on Turkish home videos, phones, clothing or rooms other than the dataset lab.
- Two of six rules (arm VW, lunge) do not separate correct from incorrect reps on held-out persons.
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
