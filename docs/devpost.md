# FormCheck: checking home physiotherapy exercise form with a phone camera

## Inspiration: the problem and whose problem it is
In Turkey, a physiotherapy appointment at a public hospital is often weeks to months away. In a 2026 survey of 1,279
family physicians by the Turkish Medical Association (TTB), 95.7% said they always or sometimes cannot find a hospital
appointment for their patients. Physiotherapy waits are a complaint category of their own on Şikayetvar, the country's
largest consumer-complaint site. Meanwhile patients are sent home with a sheet of exercises, and nobody checks whether
the squat, lunge or arm raise is done correctly until the next visit.

FormCheck is for those patients and for their physiotherapists: the patient films the exercise with a phone, and
FormCheck counts the repetitions and says, in Turkish, when the form breaks a rule the physiotherapist would correct.
When it cannot see well enough, it says so and refers the patient to their physiotherapist.

The idea is not new (Kaia Health's Motion Coach, LainaHealth, TİGA MobiThera in Turkey). What we add: open rules
that each cite a source, an evaluation anyone can re-run against motion capture, and a free Turkish tool that runs in
the browser with no install and no upload.

## What it does
METHOD_PLACEHOLDER

## How we built it
- **Pose:** Google MediaPipe Pose Landmarker (full), 33 landmarks per frame, in Python for evaluation and in the
  browser (WebAssembly/WebGL) for the demo.
- **Angles:** knee, hip, elbow, shoulder, trunk lean, body line, knee-over-ankle offset, wrist height. One definition
  shared by the motion-capture and MediaPipe skeletons, so the comparison is like for like.
- **Reps:** smoothed primary angle per exercise, peak detection with a minimum prominence, rest-to-rest boundaries.
- **Rules:** one rule per exercise with a cited source (NSCA lunge guide, NHS exercise leaflets, FitnessGram push-up
  protocol, Straub & Powers 2024 squat review). If the source gives a number we use it; if it gives only a direction
  ("do not lean"), the threshold is fitted on three development people only.
- **No model trained for the product.** With 10 people in the only public labelled dataset with video and motion
  capture, learned classifiers pick up person-specific shortcuts; rules are explainable and a physiotherapist can
  change a threshold for one patient.

## Evaluation
EVAL_PLACEHOLDER

## Who benefits, and who could be harmed
- **Benefits:** patients waiting for or between physiotherapy visits get a rep count and form hints at home; their
  physiotherapist can get a log instead of "I did them, I think".
- **Harms:**
  - *False reassurance:* a rep called fine when it is not. At the deployed thresholds a meaningful share of
    incorrect reps is missed (see sensitivity above), so FormCheck must not be presented as a safety check.
  - *False alarms* may discourage people from exercising.
  - *People unlike our data:* the rules and thresholds come from healthy adults simulating errors. Older adults,
    people after surgery or stroke, or with limited range of motion may move differently; a rule may flag a movement
    their physiotherapist wants.
  - *Camera angle:* accuracy depends on where the phone is placed (E1); a bad angle silently degrades results unless
    the visibility gate catches it.
- **Mitigations in the demo:** visibility gate with "not sure, ask your physiotherapist"; no feedback at all for
  exercises whose rule failed on held-out people; no diagnosis or prescription; video never leaves the device.

## Limitations
- No patient data: REHAB24-6 has 10 healthy adults who simulated errors. The planned check against clinician scores in
  patients (KIMORE) could not be run because the dataset download timed out.
- Seven test people; confidence intervals are wide.
- One lab, two fixed cameras, one set of clothes and rooms. No test on Turkish home videos or real phones.
- Two of six rules (arm VW, lunge) did not work on held-out people.
- Not a medical device; not clinically validated.

## What we would do with one more month
1. Record a small Turkish home-video set with a partner physiotherapy clinic (consent, phone placement varied), with
   physiotherapist labels per rep, and re-run E1–E3 on it.
2. Run E4 on KIMORE (patients with stroke, Parkinson's disease, low back pain; clinician scores).
3. Replace the two failed rules after asking physiotherapists what the errors look like, and pre-register again.
4. Camera-placement guidance and a calibration pose, since E1 shows that view angle drives the error.
5. A physiotherapist screen to set per-patient thresholds and see the rep log.

## Built with
Python, NumPy, SciPy, pandas, scikit-learn, OpenCV, MediaPipe (Python and Tasks Vision JS), HTML/JavaScript.

## Attribution
- REHAB24-6: Černek A., Sedmidubsky J., Budikova P., Jánošová M., Katzer L., Procházka M. Zenodo 2024,
  doi:10.5281/zenodo.13305826, CC BY-NC 4.0. Paper: Černek, Sedmidubsky, Budikova, "REHAB24-6: Physical Therapy Dataset
  for Analyzing Pose Estimation Methods", SISAP 2024. Demo clip: trimmed, downscaled excerpt, non-commercial use.
- MediaPipe Pose Landmarker (Apache-2.0); Bazarevsky et al., "BlazePose: On-device Real-time Body Pose tracking",
  arXiv:2006.10204, 2020.
- Rule sources and other references: docs/rules.md and docs/PLAN.md in the repository.
