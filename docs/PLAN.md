# FormCheck: plan skeleton

> **Original plan written before evaluation; kept for transparency. Current method and results: README.md;
> deviations: docs/prereg.md amendments.** Outright errors are marked inline with [not done] or [changed: ...]
> (2026-12-06); everything else is left as originally written.

> Home physiotherapy form feedback from a phone camera. Off-the-shelf pose estimation → joint angles →
> guideline rules. No model is trained for the product. ML appears only as an evaluation baseline.
> Status: plan v1, 2026-12-06. Numbers marked **TBD** are not measured yet [changed: all evaluation numbers are now in README.md / results/]. We do not write a number
> here until code in this repo has produced it.

## 1. Problem and who has it
- **Who:** people sent home with an exercise sheet after an injury, surgery, back pain, stroke, or for age-related weakness. Also their physiotherapists, who see them again only weeks later.
- **Why now (Turkey):**
  - Public-hospital specialist slots are scarce. In a 2026 TTB survey of 1,279 family physicians, 95.7% said they cannot find hospital appointments for their patients, always or sometimes [R1] (TTB says the survey is not nationally representative; we know it through a news report, not the survey page).
  - Physiotherapy (FTR) waits are a complaint category of their own on Şikayetvar [R2].
- **The gap:** between visits, nobody checks whether the squat, lunge or arm raise is done correctly. Wrong form repeated daily means the exercise does not work, or loads the wrong joint [R3, R4].
- **What we do NOT claim:** we do not claim to improve clinical outcomes. We claim to measure exercise form from a phone video, and we report how well that works.

## 2. Product pipeline
```
phone video ──► MediaPipe Pose Landmarker (33 landmarks, 2D + 3D) [R7]
            ──► quality gate (landmark visibility, person in frame) ──► "can't see you well, move back"
            ──► joint angles (knee, hip, elbow, shoulder, trunk lean, body line, knee-over-ankle)
            ──► repetition segmentation (primary angle per exercise)
            ──► per-rep guideline rules  ──► feedback ("bend your front knee to ~90°")
                                         ──► "unsure, ask your physiotherapist" when the margin is small [not done: only a visibility gate exists, and it is not evaluated]
```
Why rules and not a trained classifier:
1. **Data.** Public labelled rehab data is small: 10 subjects in REHAB24-6, 78 in KIMORE. Learned classifiers on such data pick up person-specific shortcuts [R8, R9].
2. **Explainability.** Each rule maps to a sentence a physiotherapist already says, and every threshold cites a source.
3. **Safety and editing.** A physio can change a threshold for one patient (e.g. limited range after knee replacement) without retraining anything. [changed: thresholds are explicit numbers in demo/config.json that a physio could adjust; there is no editing interface]

## 3. Repository layout
```
README.md            how to run the demo and reproduce every number
docs/PLAN.md         this file
docs/spec.md         short product spec
docs/rules.md        rule registry: every threshold with its source
src/formcheck/       angles.py, reps.py, rules.py, metrics.py, data.py (loaders) [changed: also features.py, mp.py, stream_reps.py]
scripts/             extract_pose.py (MediaPipe over videos), download notes
eval/                e1_pose_validity.py, e2_reps.py, e3_correctness.py, e4_kimore.py, run_all.py [changed: E1 is e1_angles.py; e4_kimore.py not written (no KIMORE data); see README for the script list]
results/             tables/figures written by eval/ (committed), raw caches ignored
demo/                static web page (MediaPipe Tasks JS), sample clip, no install
tests/               unit tests (pytest)
.scratch/formcheck/issues/   tickets with blocking relations and measured results in ## Comments
```

## 4. Method details
### 4.1 Pose
- MediaPipe Pose Landmarker "full" (float16) [R7]. "heavy" is used as a sensitivity check. [not done]
- Per frame we store 2D image landmarks, 3D world landmarks and per-landmark visibility.
- We use only the 2D image landmarks for primary angles, because monocular depth is MediaPipe's weakest axis; the REHAB24-6 authors report depth as the main limitation [R5].

### 4.2 Angles (definitions are shared by MediaPipe and mocap skeletons)
| Angle | Points (vertex in the middle) | Used by |
|---|---|---|
| Knee flexion | hip–knee–ankle | squat, lunge |
| Hip flexion | shoulder–hip–knee | squat, lunge |
| Elbow | shoulder–elbow–wrist | push-up, arm abduction |
| Shoulder abduction | hip–shoulder–elbow | arm abduction, arm VW |
| Trunk lean | hip-midpoint→shoulder-midpoint vs vertical | all |
| Tibia lean | ankle→knee vs vertical | squat (trunk–tibia balance [R3]) |
| Body line | shoulder–hip–ankle | push-up [R6] |
| Knee over ankle | horizontal knee–ankle offset / shank length | lunge [R4] |
| Hip abduction | trunk axis vs thigh, frontal | leg abduction [R10] |

### 4.3 Repetitions
- Smooth the primary angle with Savitzky-Golay, then detect dips or peaks with a minimum prominence and a minimum period.
- Each repetition is (start, extreme, end). Rules are evaluated at the extreme frame, or over the whole repetition.

### 4.4 Rules
- See docs/rules.md. A rule has a measure, a direction and a threshold.
- **Arm A (literature):** thresholds taken directly from the sources where they give a number (e.g. front knee ≈90° [R4], trunk–tibia within ±10° [R3], elbow 90° and straight body line [R6]).
- **Arm B (calibrated):** where the sources give only a direction (e.g. "do not lean"), the threshold is fitted on training subjects only, inside each leave-one-subject-out fold. [changed: fitted once on development persons 1-3 (Youden), per prereg]
- **Rep score:** the largest normalised violation across rules. The rep is labelled incorrect if score > 0. [changed: one rule per exercise; the rep score is that rule's score and a rep is flagged when score > threshold; see docs/rules.md]
- **Rule freeze:** rules are frozen after looking only at training subjects' videos. The freeze commit is tagged before any test-subject numbers are computed. [changed: no tag exists (tag push failed); freeze is commit 3c8b0b1, see prereg Amendment 3]

## 5. Evaluation (the hackathon requirement: "a demo is not evidence")
Pre-registration: this section and docs/rules.md are committed and tagged `prereg-v1` before evaluation code runs on test subjects [changed: protocol is docs/prereg.md, commit 4cb38ae; no tag exists]. Any later change is a dated amendment.

| ID | Question | Data | Metric (units) | Baseline / comparison |
|---|---|---|---|---|
| E1 | Can a single RGB camera measure the angles? | REHAB24-6 video vs mocap | Mean absolute angle error (°), median, 90th percentile; by exercise, camera, view, lighting | MediaPipe full vs heavy [heavy not done] |
| E2 | Does it count repetitions? | REHAB24-6 Segmentation | Count error per set; % sets exact; temporal IoU of matched reps | Fixed-threshold counter |
| E3 | Does it tell correct from incorrect reps? | REHAB24-6 labels | **Within-person AUROC (primary)**, pooled AUROC, sensitivity/specificity at the frozen threshold, subject-bootstrap 95% CI | Arm A vs Arm B vs ML baseline (logistic regression and gradient boosting on the same angle features); each on mocap angles and on MediaPipe angles |
| E4 | Does the rule score track a clinician's judgement in patients? | KIMORE | Spearman ρ with clinician total score (0–50), 95% CI; separately for patients | Kinect skeleton vs MediaPipe-from-RGB [E4 not done: KIMORE download failed] |

Design choices and why:
- **Leave-one-subject-out:** no person appears in both train and test.
- **Within-person AUROC:** pooled AUROC can be inflated by differences between people. An audit of REHAB24-6 [R8] reports one learner's (kNN) gain falling from 0.055 (pooled) to 0.020 (within-person), with both intervals including zero; that paper does not recommend within-person AUROC as universally right, so we use it as one defensible choice, not the settled one.
- **Mocap vs MediaPipe arms:** the gap between them is the cost of using a phone instead of a lab, measured directly.
- **Seeds and configs:** fixed seeds and configs are kept in `eval/config.yaml`. `python eval/run_all.py` reproduces every table. [changed: there is no eval/config.yaml; seeds (0) are set in the scripts]
- **Success criteria (pre-registered, honest either way):**
  - E1 median error is reported per angle against the ±5–10° range typical of clinical goniometry [to cite]. [not done: no source was cited, so no such comparison is made]
  - E3: the rules arm is "useful" if its within-person AUROC lower CI is > 0.5. It is "as good as ML" if the CIs overlap.

## 6. Data and licences
| Dataset | Content | Licence | Use |
|---|---|---|---|
| REHAB24-6 [R5] | 10 healthy adults, 6 exercises, 2 RGB cameras + mocap, 1,072 reps (correct/incorrect), rep segmentation | CC BY-NC 4.0 | E1–E3 (noncommercial research) |
| KIMORE [R11] | 78 people (44 healthy, 34 with stroke, Parkinson's or low back pain), RGB-D + Kinect skeleton, clinician scores | free download, licence not stated | E4 |
| UI-PRMD [R12] | 10 healthy, Vicon/Kinect, correct/incorrect | PDDL | optional extra check |
Data is not committed. `scripts/` documents where to download it and the expected folder layout.

## 7. Who benefits and who could be harmed
- **Benefits:**
  - Patients on a waiting list get feedback between visits.
  - Physiotherapists get a repetition and form log instead of "I did them, I think".
- **Harms:**
  - False reassurance ("correct" when the form is wrong) could lead to injury.
  - False alarms could discourage people from exercising.
  - Rules tuned on healthy adults may not fit people with limited range of motion.
- **Mitigations:**
  - An "unsure" outcome when the margin is small. [not done]
  - A visibility gate.
  - Per-patient thresholds set by the physio. [not done: no interface]
  - No diagnosis and no exercise prescription.

## 8. Limitations (to keep in the write-up)
- REHAB24-6 errors are simulated by healthy people.
- Patient data exists only for low-back exercises (KIMORE).
- No validation yet on Turkish home videos.
- Lighting and clothing range is limited.
- Not a medical device.

## 9. Work plan (tickets in .scratch/formcheck/issues)
1. 01 angles ✓, 02 reps ✓, 03 metrics ✓ (unit tests pass).
2. 04 data loader. Blocked by: data download.
3. 05 pose extraction, then 06 E1.
4. 07 rules, then the `prereg-v1` tag. [changed: commits 4cb38ae/3c8b0b1, no tag]
5. 08 E2/E3.
6. 09 E4 (KIMORE). [not done]
7. 10 demo, README, Devpost write-up. Due before the deadline (~08:00 TR, 7 Dec).

## References
- R1. Türk Tabipleri Birliği. Hastaneden alınan randevular: 2026 aile hekimleri anket raporu (n=1,279; 12–18 May 2026).
- R2. Şikayetvar, Sağlık Bakanlığı "fizik tedavi" complaints category (accessed 2026-12-06).
- R3. Straub RK, Powers CM. A Biomechanical Review of the Squat Exercise: Implications for Clinical Practice. Int J Sports Phys Ther. 2024;19(4):490-501. PMID 38576836.
- R4. Boyd J, Milton K. The Undervalued Lunge. NSCA Personal Training Quarterly 4(4):44-49.
- R5. Černek A., Sedmidubsky J., Budikova P. REHAB24-6: Physical Therapy Dataset for Analyzing Pose Estimation Methods. SISAP 2024, LNCS. doi:10.1007/978-3-031-75823-2_2. Data: doi:10.5281/zenodo.13305826 (Zenodo authors: Černek, Sedmidubsky, Budikova, Jánošová, Katzer, Procházka; verified on the Zenodo record).
- R6. FitnessGram 90° push-up test protocol (Cooper Institute).
- R7. Google MediaPipe Pose Landmarker (BlazePose). Bazarevsky V. et al., BlazePose: On-device Real-time Body Pose tracking, arXiv:2006.10204 (2020).
- R8. When Does Exercise-Specific Joint Selection Help? An Audit of Evaluation and Control Design. arXiv:2610.01188 (2026).
- R9. Right for the Wrong Reasons? Hidden Shortcuts in Rehabilitation Exercise Assessment Datasets (unpublished submission to IEEE JBHI, 2026; known to us only from its GitHub README). Code: github.com/Ihtesham-star/rehab-shortcut-audit.
- R10. South Tees Hospitals NHS FT. Hip abduction in standing (patient leaflet).
- R11. Capecci M. et al. The KIMORE dataset: KInematic assessment of MOvement and clinical scores for remote monitoring of physical REhabilitation. IEEE TNSRE 27(7), 2019. doi:10.1109/TNSRE.2019.2923060.
- R12. Vakanski A. et al. (verify) A Data Set of Human Body Movements for Physical Rehabilitation Exercises. Data 3(1):2, 2018 (UI-PRMD).
