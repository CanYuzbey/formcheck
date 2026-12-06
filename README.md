# FormCheck

Home physiotherapy form feedback from a phone camera: off-the-shelf pose estimation (MediaPipe) → joint angles →
repetition counting → guideline rules with cited sources → short feedback in Turkish. No model is trained for the
product; machine learning appears only as an evaluation baseline.

Built for *AI for Medicine: A Global Student Hackathon on the Future of Care* (Dec 2026). Not a medical device.

- **Live demo (no install):** `demo/index.html`, served as a static page (see [Demo](#demo)).
- **Evaluation results:** [results/SUMMARY.md](results/SUMMARY.md) (generated), details in `results/*.json`, `results/e1_angles.md`.
- **Pre-registered protocol:** [docs/prereg.md](docs/prereg.md) (commit `4cb38ae`); rules frozen in commit `3c8b0b1` before any test-person number was computed.
- **Rule registry and sources:** [docs/rules.md](docs/rules.md), [src/formcheck/rules.py](src/formcheck/rules.py).

## Results at a glance

RESULTS_PLACEHOLDER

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
everything else is deterministic. MediaPipe was version 1.3.0 (Python) with the `full` float16 model.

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

Serve locally: `python -m http.server -d demo 8000` → http://localhost:8000. Any static host works (GitHub Pages).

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
