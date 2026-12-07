# Devpost submission: paste-ready text

Short version of the project story. The long record with every number is `docs/devpost.md`, which is what the saved
Devpost draft currently holds; the state of the form itself is in `docs/devpost-form.md`. Use one of the two texts, not both.

## Form fields

- **Project name:** FormCheck
- **Tagline:** Home physiotherapy form feedback from a phone camera: open, cited rules on top of pose tracking, evaluated on held-out people against motion capture.
- **Try it out:** https://canyuzbey.github.io/formcheck/ (demo, no install) · https://github.com/CanYuzbey/formcheck (code and evaluation)
- **Video:** TODO link
- **Built with:** python, numpy, scipy, pandas, scikit-learn, opencv, mediapipe, javascript, html, webassembly, github-pages
- **Team:** already set on the draft (see `docs/devpost-form.md`)

## Project story (paste below this line)

## The problem and who has it

Physiotherapy patients are sent home with a sheet of exercises. Nobody sees whether the squat or leg raise is done
correctly until the next appointment, often a week away. In a 2026 survey of 1,279 family physicians by the Turkish
Medical Association, 95.7% said they always or sometimes cannot find a hospital appointment for their patients (the
survey is about hospital appointments in general, is not nationally representative, and we know it through a news
report). The people with this problem are home-exercise patients and the physiotherapists who cannot watch them.

## What it does

The patient films the exercise with a phone or laptop. FormCheck tracks the body, counts repetitions, and checks each
repetition against one explicit rule. It runs entirely in the browser; the video never leaves the device. It gives a
verdict only for exercises whose rule held up on held-out people (squat and leg abduction today) and says "rule not
validated, no feedback" for the other four. The demo opens with a held-out clip and shows the dataset's own
correct/incorrect label next to FormCheck's verdict for every repetition.

## Method

1. **Pose:** Google MediaPipe Pose Landmarker (full), 33 body landmarks per frame with a visibility score.
2. **Angles:** knee, hip, elbow, shoulder, trunk lean, body line, knee-over-ankle offset, computed geometrically from
   the landmarks. The same definitions are applied to the motion-capture skeleton, so comparisons are like for like.
3. **Repetitions:** smoothed main angle of the exercise, peak detection with a minimum prominence and a 1 s minimum
   period.
4. **Rules:** one rule per exercise with an explicit threshold. Where a source gives a number we use it; otherwise the
   threshold is fitted on three development people only.
5. **No model is trained for the product.** Machine learning (logistic regression, gradient boosting) appears only as
   an evaluation baseline. We chose rules because each threshold is one number a physiotherapist can read and adjust.

## Evaluation

**Data.** REHAB24-6: 10 adults, 6 exercises, 2 cameras plus motion capture, 1,057 usable repetitions labelled
correct or incorrect. Rules were designed on persons 1–3 and frozen; every number below is on held-out persons 4–10.
The protocol is in `docs/prereg.md`, with five dated amendments listing everything decided after results were seen.

**What we measured and how.**

- **Angle accuracy (degrees):** MediaPipe against motion capture projected into the same camera. Median error 4.8°,
  mean 8.4°, 90th percentile 15.7°. Trunk lean and hip are best (median 1.4–3.5°); elbow and shoulder are worst
  (median 6.5–8.2°, 90th percentile up to 36°).
- **Correct versus incorrect repetitions (primary metric):** within-person AUROC of the rule score with a 95%
  person-bootstrap interval, MediaPipe input, camera 17 / camera 18:
  - Push-up: 1.00 / 0.94 (but the fixed threshold flags 48% of correct push-ups on camera 17, so the demo gives no push-up feedback)
  - Leg abduction: 0.84 [0.74, 0.96] / 0.77 [0.71, 0.83]
  - Squat: 0.79 [0.58, 0.94] / 0.80 [0.69, 0.93]
  - Arm abduction: 0.60 [0.46, 0.71] / 0.65 [0.60, 0.69]
  - Arm VW: 0.49 / 0.56, at chance
  - Lunge: 0.40 / 0.42, below chance
  - Mean of six: 0.686 / 0.689 (motion capture 3D: 0.773)
- **Pre-registered rule test** (Fisher exact test at the deployed threshold): 2 of 6 rules supported on camera 17, 4 of
  6 on camera 18.
- **Baseline comparison:** a logistic regression trained on the same three development people scores 0.778 on camera
  17 and 0.658 on camera 18; with leave-one-subject-out training, 0.820 and 0.777. The rules do not beat machine
  learning. We keep them for explainability, not accuracy.
- **At the deployed threshold:** squat on camera 18 has sensitivity 0.45 (20 of 44) and specificity 0.87.
- **Repetition counting:** mean absolute error 2.6–3.0 repetitions per set of about 20 with MediaPipe; squat on camera
  18 is 0.33.
- **Demo code check:** the browser's JavaScript, run under Node on the same landmarks as the Python pipeline, matches
  it to 1e-9 with identical repetition counts.

**What the result means.** Off-the-shelf pose tracking is accurate enough for trunk and leg angles, and a simple cited
rule can separate correct from incorrect squats and leg abductions on people it has never seen. It cannot yet do so
for lunge and arm exercises, and one fixed threshold for everybody misses about half of the incorrect squats.

**When it stops being useful.**

- **Wrong camera view.** Post hoc split (exploratory, 61 repetitions per row, no intervals): squat from a true side
  view has sensitivity 0.80 and specificity 0.76; from half-profile, sensitivity 0.17.
- **Lunge.** The dataset's incorrect lunges differ in the front leg; our rule measures the rear knee, and was designed
  on one informative person.
- **Occluded joints,** people unlike healthy adults, and any camera other than the two lab cameras: untested.

**Exploratory follow-up (Amendment 4, nothing deployed).** Seven candidate improvements were each designed on the
development people and run once on the test people. Per-session baselines gave no reliable gain; a front-shin lunge
rule reached 0.92 from the side camera but 0.69 from the front; a person-relative counting threshold cut count error
from 1.95 to 1.34, almost all from one exercise. These are leads, not results.

**The sample clip** in the demo is a side-view excerpt chosen after we knew its scores, so it is an illustration, not
evidence: 10 of 10 repetitions counted, 3 of 5 incorrect ones flagged, none of the 5 correct ones.

**Reproduce it.** `python eval/run_all.py` regenerates every results file from the published landmarks (seed 0);
instructions and a lock file are in the README.

## Who benefits, and who could be harmed

- **Benefits:** patients between visits get a repetition count and a form hint at home; their physiotherapist gets a
  log instead of "I did them, I think".
- **False reassurance:** about half of incorrect squats pass at the fixed threshold. FormCheck must not be presented as
  a safety check, and the page says a pass covers one rule only.
- **False alarms** may discourage people from exercising.
- **People unlike our data:** older adults and people after surgery or stroke may move differently; a rule may flag a
  movement their physiotherapist wants.
- **Unreviewed advice:** no physiotherapist has reviewed the rules or the Turkish feedback. The squat cue (knees not
  past toes) is a common coaching cue that the squat review we cite does not support.
- **Mitigations:** no feedback for unvalidated exercises, a "not sure, ask your physiotherapist" state, camera
  guidance, and no upload of video.

## Limitations

- Ten healthy adults who simulated errors; no patient data.
- Seven test people; intervals are wide and may still be too narrow.
- One lab, two fixed cameras. No test on phones, laptops or home videos.
- Several analyses and demo choices were made after results were known; all are listed in the amendments.
- Pre-registration rests on commit order only; the order of work before those commits was not logged.
- Rule verdicts in the live demo use streaming repetition windows that were not evaluated end to end.
- Not a medical device; not clinically validated.

## What we would do with another month

1. **A physiotherapist view.** The clinician sees each patient's scores and clips, sends feedback right after or
   between sets, suggests a different exercise, flags dangerous movement, and sets per-patient thresholds. This cuts
   the feedback delay from the next appointment to minutes, and lets clinics offer supervised home programmes. None of
   this exists yet: today nothing is stored or uploaded, and sharing video would need explicit consent, secure storage
   and a check against health-data law (KVKK in Turkey).
2. **Our own data.** Record home videos on phones with a partner clinic, with consent and physiotherapist labels per
   repetition. REHAB24-6 is licensed for non-commercial research, so any paid service needs thresholds from our own data.
3. **Clinical review** of every rule, threshold and feedback sentence, and replacement of the two failed rules.
4. **A view check and per-patient calibration,** pre-registered and tested on new people.
5. **Patient data:** repeat the evaluation on a dataset with clinician scores (KIMORE).

## Attribution

- **Data:** REHAB24-6, Černek A., Sedmidubsky J., Budikova P., Jánošová M., Katzer L., Procházka M., Zenodo 2024,
  doi:10.5281/zenodo.13305826, CC BY-NC 4.0. The demo clip is a trimmed, downscaled excerpt used non-commercially.
- **Pose model:** Google MediaPipe Pose Landmarker (BlazePose; Bazarevsky et al., arXiv:2006.10204), Apache-2.0.
- **Libraries:** NumPy, SciPy, pandas, scikit-learn, OpenCV, MediaPipe Tasks Vision.
- **Rule sources:** NSCA (Boyd & Milton), South Tees NHS leaflet, FitnessGram, Straub & Powers 2024; what each does
  and does not support is in `docs/rules.md`.
- **AI assistance:** TODO state how AI coding assistants were used.
- **Code:** ours, MIT licence.
