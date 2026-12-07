# FormCheck: checking home physiotherapy exercise form with a phone camera

**Live demo (no install, runs in the browser):** https://canyuzbey.github.io/formcheck/ · **Code and reproducible evaluation:** https://github.com/CanYuzbey/formcheck

## Inspiration: the problem and whose problem it is
In Turkey, getting a hospital appointment is hard: in a 2026 survey of 1,279 family physicians by the Turkish Medical
Association (TTB), 95.7% said they always or sometimes cannot find a hospital appointment for their patients (the
survey covers hospital appointments in general, not physiotherapy specifically; TTB itself says it is not nationally
representative, and we know the survey through a news report, not its own page). Physiotherapy waits are a complaint
category of their own on the Turkish consumer-complaint site Şikayetvar. Meanwhile patients are sent home with a sheet of exercises, and nobody checks whether
the squat, lunge or arm raise is done correctly until the next visit.

FormCheck is for those patients and for their physiotherapists: the patient films the exercise with a phone, and
FormCheck counts the repetitions and says, in Turkish, when the form breaks a rule the physiotherapist would correct.
When it cannot see well enough, it says so and refers the patient to their physiotherapist.

The idea is not new (Kaia Health's Motion Coach, LainaHealth, TİGA MobiThera in Turkey). What we add: open rules
that each cite a source, an evaluation anyone can re-run against motion capture, and a free Turkish tool that runs in
the browser with no install and no upload.

## What it does
Point a phone or laptop camera at yourself, pick the exercise, and exercise. FormCheck:
1. finds 33 body landmarks per frame with MediaPipe Pose (in the browser; the video never leaves the device),
2. turns them into joint angles (knee, hip, elbow, shoulder, trunk lean, body line, knee-over-ankle),
3. counts repetitions from the main angle of the exercise,
4. checks each repetition against one rule with a cited source, and says in Turkish what to fix
   ("Bacağını açarken gövdeni dik tut, yana eğilme" - keep your upper body upright while lifting the leg),
5. says "not sure, ask your physiotherapist" when the body parts the rule needs are not clearly visible (this gate is
   not evaluated), and gives no feedback at all for the four exercises whose rule is not validated (CI lower bound > 0.5 and the pre-registered
   Fisher test) on the camera the demo uses (push-up, arm abduction, arm VW, lunge),
6. tells you where to put the camera for each exercise (side view for squat, lunge, push-up; front view for the
   abduction and arm exercises, from what each rule measures) and lets you pick the working side,
7. shows, for each exercise, the rule, its source with a "verified" or "unverified source" badge, the lab camera the
   threshold comes from, and the test AUROC, sensitivity and specificity at that threshold.

The demo opens with a held-out clip from the dataset (a person the rules never saw), with the dataset's own
correct/incorrect label shown next to FormCheck's verdict for every repetition.

## How we built it
- **Pose:** Google MediaPipe Pose Landmarker (full), 33 landmarks per frame, in Python for evaluation and in the
  browser (WebAssembly/WebGL) for the demo.
- **Angles:** knee, hip, elbow, shoulder, trunk lean, body line, knee-over-ankle offset, wrist height. One definition
  shared by the motion-capture and MediaPipe skeletons, so the comparison is like for like.
- **Reps:** smoothed primary angle per exercise, peak detection with a minimum prominence, rest-to-rest boundaries.
  The browser uses a streaming version of the same idea (causal 0.3 s smoothing, 1 s minimum period).
- **Rules:** one rule per exercise with a cited source (NSCA lunge guide, NHS exercise leaflets, FitnessGram push-up
  protocol, Straub & Powers 2024 squat review). If the source gives a number we use it; if it gives only a direction
  ("do not lean"), the threshold is fitted on three development people only. Source check (2026-12-06): the leg
  abduction leaflet (South Tees NHS, "keep the upper body straight and do not lean") and the lunge source (NSCA: lower
  until both knees are at about 90 degrees) support their rules; the squat "knees not past toes" cue is a common coaching
  cue that Straub & Powers 2024 does not support (the NSCA text states it for the lunge), and current literature does not
  treat forward knee travel as an error in itself; the push-up 160 degree line is our own threshold (FitnessGram gives
  only "straight line"); the arm abduction and arm VW rules are common physiotherapy cues that are not in the cited
  NHS shoulder leaflet. No physiotherapist has reviewed the rules or the Turkish texts yet.
- **No model trained for the product.** With 10 people in the only public labelled dataset with video and motion
  capture, learned classifiers pick up person-specific shortcuts; rules are explainable, and each threshold is an
  explicit number a physiotherapist could adjust for one patient (there is no editing interface yet).
- **Demo thresholds per exercise** come from the lab camera that mostly films the exercise from near the view we recommend
  (camera 17 for arm abduction, arm VW, leg abduction and push-up; camera 18 for lunge and squat), chosen from the
  camera geometry measured at the first rep of each video. We made this change after seeing the results (before, all
  thresholds came from camera 18, which films the standing exercises mostly from the side while the demo asked for a
  front view). Correction (Amendment 5): a camera films the recommended view in only about half of the reps (462 of
  1,057 reps are half-profile; push-up is the exception), and the earlier sample clip was entirely half-profile (the current one is side view; see Demo check).

## Evaluation
Everything below is reproducible with one command (`python eval/run_all.py`) from public data; the protocol was
pre-registered and the rules frozen (commits `4cb38ae`, `3c8b0b1`) before the first held-out result was committed
(`d5aadc5`). The three commits are minutes apart and carry no pre-registration tags; commit order is our only evidence and cannot prove that
test data were not looked at earlier. With the precomputed landmarks from our GitHub release, a fresh clone of commit `e04d893` reproduced
every committed results file byte-identically without the videos (no log of this run is committed). Changes made later are listed as dated amendments in
`docs/prereg.md`, including three made after seeing test metrics (rep boundaries for IoU; smoothing in the demo's
streaming counter; the demo's per-exercise source camera) and the pre-registered Fisher test, which we ran late.

**Data.** REHAB24-6: 10 healthy adults, 6 exercises, 2 RGB cameras and motion capture, 1,057 usable repetitions
labelled correct/incorrect. Development persons 1-3 (rule design, threshold fitting); test persons 4-10.

**E3 - correct vs incorrect reps (primary metric: within-person AUROC, person-bootstrap 95% CI).** Within-person,
because pooled AUROC rewards telling people apart rather than reps.

| Exercise (rule) | Mocap 3D | Mocap 2D cam17 / cam18 | MediaPipe cam17 | MediaPipe cam18 |
|---|---|---|---|---|
| Push-up (straight body line) | 1.00 | 1.00 / 1.00 | 1.00 [1.00, 1.00]* | 0.94 [0.83, 1.00] |
| Squat (knee over ankle) | 0.94 | 0.74 / 0.81 | 0.79 [0.58, 0.94] | 0.80 [0.69, 0.93] |
| Leg abduction (no trunk lean) | 0.86 | 0.85 / 0.85 | 0.84 [0.74, 0.96] | 0.77 [0.71, 0.83] |
| Arm abduction (keep body still) | 0.76 | 0.69 / 0.51 | 0.60 [0.46, 0.71] | 0.65 [0.60, 0.69] |
| Arm VW (full arm raise) | 0.50 | 0.44 / 0.54 | 0.49 [0.38, 0.55] | 0.56 [0.36, 0.76] |
| Lunge (rear knee 90 deg) | 0.58 | 0.45 / 0.46 | 0.40 [0.25, 0.53] | 0.42 [0.23, 0.56] |
| Mean of 6 | 0.773 | 0.694 / 0.695 | 0.686 | 0.689 |
| ML baseline: logistic regression, same 3 dev persons | 0.844 | 0.759 / 0.815 | 0.778 | 0.658 |
| ML baseline: logistic regression, leave-one-subject-out | 0.928 | 0.865 / 0.893 | 0.820 | 0.777 |

\* Only 5 test people have both correct and incorrect push-ups (one did all reps incorrectly, one has no push-up
data); all 5 are ranked perfectly, so the bootstrap CI is degenerate, not a sign of certainty.

- **CI lower bound > 0.5:** push-up (camera 17 CI degenerate, and its pre-registered Fisher test is not supported, so the
  demo gives no push-up feedback), squat, leg abduction on both cameras;
  arm abduction on camera 18 only, so with the camera the demo now uses (17) it is not validated and gets no
  feedback. Arm VW and lunge are not validated; the lunge rule flags incorrect reps less often than correct ones on camera 17.
  Exploratory, post hoc explanation (not a code bug): in motion capture the incorrect lunges differ in the front leg (front
  knee over ankle: test AUROC 0.97), while the rule measures the rear knee (0.585; from 0.03 to 0.84 across test people);
  in 2D the rear knee is the far leg. We did not swap the rule. The rule was designed on one informative development
  person (only person 2 has both correct and incorrect lunges). With 7 test people the bootstrap
  CIs may be too narrow.
- **Pre-registered rule test** (Fisher exact, violation at the deployed threshold more frequent in incorrect reps; run
  late, after the first results): supported for 2/6 rules on camera 17 (squat, leg abduction) and 4/6 on camera 18
  (plus push-up, arm abduction); 2/6 and 3/6 after Holm. Pooled Fisher ignores that reps are clustered in people; a
  person-stratified CMH test (sensitivity analysis) can disagree: push-up on camera 17 has within-person AUROC 1.00
  but pooled Fisher p = 0.107 (CMH p = 3.3e-05); for lunge the stratified odds ratio is 0.34, i.e. the wrong direction.
- **Where accuracy goes (exploratory, paired person bootstrap):** MediaPipe vs a perfect 2D projection of motion
  capture, same reps: −0.009 [−0.073, +0.051] (camera 17), −0.006 [−0.043, +0.023] (camera 18), no measurable drop on
  average, but per exercise it goes both ways (camera 18: arm abduction +0.136, leg abduction −0.076, both CIs exclude
  0). Losing depth (3D → 2D) costs −0.079 on both cameras; CI [−0.108, −0.057] on camera 18, [−0.149, +0.007] on camera 17.
- Rules are not better than ML: logistic regression on the same 3 people wins on one camera and loses on the other,
  and wins clearly with more training people. We use rules for explainability and because their thresholds are
  explicit, adjustable numbers.
- At the deployed thresholds sensitivity is low (squat, camera 18: sensitivity 0.45, specificity 0.87). Two causes:
  baselines differ between people (median score of correct squat reps 0.285 to 0.486 across 9 people), and the view
  matters (exploratory, post hoc, no confidence intervals, 61 reps per row): squat on camera 18 in the side view has
  sensitivity 0.80, specificity 0.76, within-person AUROC 1.00; in the half-profile reps sensitivity 0.17, specificity
  1.00, AUROC 0.92. Leg abduction on camera 17 shows the same pattern (front view sensitivity 0.78, half-profile 0.32).
  So one threshold for everyone and for every view misses incorrect reps.

**E1 - angle accuracy, MediaPipe vs motion capture projected into the same camera (degrees).** Median error: trunk
lean 1.4/2.3, hip 3.5/3.5, knee 3.9/5.5, shoulder 7.0/7.0, elbow 6.5/8.2 (camera 17/18); overall median 4.8, MAE 8.4,
90th percentile 15.7. Error is larger in side views (camera 17 MAE: front 6.5, half-profile 7.6, profile 10.4; profile
sessions are all push-ups, so view and exercise are confounded) and for elbow and shoulder (90th percentile up to 36).
Lights on/off did not change error on camera 17 (MAE 7.0 both) but did on camera 18 (11.0 off, 9.2 on; not adjusted for
exercise or view).

**E2 - repetition counting.** Mean absolute count error per set (~20 reps), counting window derived from the
annotations (optimistic) [full video]: 2.59 [2.85] (camera 17) and 2.99 [3.21] (camera 18) with MediaPipe, 1.62
[2.01] with motion capture. Best: squat on camera 18 (0.33 [1.0]; exact in 5 of 6 sets). Worst: leg abduction and
arm exercises. The demo's streaming counter first had error 8.68 on camera 18; after seeing that, we added causal
0.3 s smoothing and a 1 s minimum period (fixed from the offline method) and re-selected only the prominence on
development people: 2.61 [2.71] on camera 18, 2.79 [3.08] on camera 17 (exploratory, made after seeing test numbers).

**Demo check.** The demo's JavaScript, extracted from the page and run under Node on the same landmarks as the
Python pipeline, matches it to 8.8e-10 (signals) and 2.9e-10 (rule scores) with identical rep counts (re-run on 2026-12-07 with the current demo config and sample clip; until then the committed result described the config before Amendment 3). Current clip: the demo's sample clip was replaced (2026-12-07): it is now frames 10-480 and 2810-3270 of the same video, the two blocks camera 18 films from the side (5 correct + 5 incorrect reps). We chose these blocks after seeing that the earlier, all-half-profile clip (frames 780-1300 and 1690-2380, 11 reps) flagged no error and knowing the person's scores, so the clip is an illustration, not evidence. Run locally in the browser it counts 10 of 10 reps and, at the fixed squat threshold 0.559, flags 3 of the 5 incorrect reps and none of the 5 correct ones; across held-out people the same threshold catches only 0.46 of incorrect squat reps on camera 18, so the clip looks better than the rule does. The parity check was re-run with the current config and clip (identical counts and rep frames). Earlier clip, as reported before the change: in the browser
the sample clip was processed frame by frame and all 11 reps were counted (a second run changed three scores by 0.01; not logged).
At the fixed squat threshold (0.559) it flags none of the 6 incorrect reps (Python scores on the original video
0.29-0.54), even though within the clip the incorrect reps score higher than the correct ones. All 11 clip reps are
half-profile, not the side view the page asks for. We left this visible. The clip is a favourable case (third-highest
of the six AUROC values the demo uses, 0.80, and the same camera as the squat calibration), which is not the same as
flagging errors. After the per-exercise camera change the clip was re-run in the browser: again 11 of 11 reps.

**Accuracy exploration (Amendment 4: exploratory, made after all original test results were known; nothing is deployed).**
Seven candidate changes were each designed on development persons 1–3, written down, and then run once on the test
persons (`results/amendment4/SUMMARY.md`, `docs/prereg.md` sections
4.1–4.12). Rules, thresholds, the demo and every number above are unchanged. A per-session baseline from the first three
reps gave no reliable gain. A lunge rule on the front shin (the leg the dataset's incorrect lunges actually differ in)
raised MediaPipe within-person AUROC on the side camera from 0.42 to 0.92 [0.90, 0.96], but only to 0.69 from the front
camera. MediaPipe 3D world landmarks did not help. A rep-counter threshold relative to the person's own rep size cut the
mean count error on the demo cameras from 1.95 to 1.34 reps per set (difference −0.61 [−1.02, −0.25]), almost all of it
from arm abduction, and it was not a blind prediction. These are leads that need new persons to confirm, not results.

**Not done:** no patient data (KIMORE download failed), no MediaPipe "heavy" comparison, no home or phone videos, no
evaluation of the demo's camera-placement guidance or of the visibility gate, no clinical review of rules, thresholds or
Turkish texts.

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
    the visibility gate catches it (the gate itself is not evaluated). Our placement guidance follows the rule
    definitions and is untested.
  - *Unreviewed advice:* no physiotherapist has reviewed the rules or the Turkish sentences; the arm rules are not in
    their cited leaflet, and the squat cue (knees not past toes) is not supported by the squat review we cite.
  - *False alarms on push-ups:* at the 160 degree line the push-up rule flags 48% of correct reps on camera 17, which
    is why the demo gives no push-up feedback.
  - *Different cameras:* thresholds were calibrated on the two lab cameras, never on a laptop or phone.
- **Mitigations in the demo:** visibility gate with "not sure, ask your physiotherapist"; no feedback at all for
  exercises whose rule failed on held-out people; camera-placement and calibration notes on the page; no diagnosis or
  prescription; video never leaves the device.

## Limitations
- No patient data: REHAB24-6 has 10 healthy adults who simulated errors. The planned check against clinician scores in
  patients (KIMORE) could not be run because the dataset download timed out.
- Seven test people; confidence intervals are wide and the person bootstrap may still make them too narrow.
- Several analyses were added after the first full results (Fisher test run late, paired comparison, streaming-counter
  evaluation); the streaming counter's smoothing was added after seeing its test error, and the demo's per-exercise
  source camera was chosen after the results were known. All listed in Amendments 2 and 3.
- Pre-registration evidence is commit order only (no pre-registration tags, commits minutes apart).
- No physiotherapist or clinician has reviewed the rules, thresholds or Turkish feedback texts.
- Rule sources: leg abduction and lunge are supported by their sources; the squat cue is not supported by S1; the
  push-up 160 degrees is our own threshold; the arm rules are not in the cited shoulder leaflet.
- The visibility gate is not evaluated; the push-up result on camera 17 rests on 5 people.
- Rep-count numbers use a counting window derived from the annotations (optimistic); full-video counts are higher.
- One lab, two fixed cameras, one set of clothes and rooms. No test on Turkish home videos or real phones.
- Two of six rules (arm VW, lunge) did not work on held-out people; arm abduction worked only on camera 18.
- "Validated" in the demo is not an end-to-end result: E3 scores rules on annotated rep boundaries, the demo scores streaming
  windows (mean IoU about 0.47 with the annotations), and no number evaluates rule verdicts on them except the sample clip.
- The arm VW rule was fitted on the development people and does not hold on held-out ones (mocap 3D within-person AUROC
  0.90 on persons 1-3, 0.50 on persons 4-10); arm abduction falls the same way (0.96 to 0.76).
- Rule scores use the raw minimum or maximum over a rep, with no smoothing or low-visibility masking, so one bad landmark
  frame can decide a verdict (read from the code, effect not measured; future work).
- Trunk lean is an unsigned angle to the vertical: in 2D forward and sideways lean mix, yet the feedback says "do not lean sideways".
- Person-bootstrap CIs with 5-7 people can be narrower than the spread across people (arm abduction, camera 18: CI
  [0.60, 0.69], per-person AUROCs 0.44 to 0.74); the per-person AUROCs of the rules the demo gives feedback for are all
  above 0.5 (squat 0.62 to 1.00, leg abduction 0.68 to 1.00).
- Small development set: squat person 2 has 1 incorrect rep of 22; calibrated thresholds are Youden points on at most three people.
- Decisions made after seeing test numbers (rep boundaries, counter smoothing, late Fisher test, per-exercise source camera)
  mean the AUROCs the demo displays for rules switched on or off using them are optimistic, and the rules-versus-logistic-
  regression comparison (0.686 against 0.778 on camera 17) has no interval.
- Not a medical device; not clinically validated.

## What we would do with one more month
1. Record a small Turkish home-video set with a partner physiotherapy clinic (consent, phone placement varied), with
   physiotherapist labels per rep, and re-run E1–E3 on it, including laptop and phone cameras and our camera-placement
   guidance.
2. Run E4 on KIMORE (patients with stroke, Parkinson's disease, low back pain; clinician scores).
3. Have physiotherapists review every rule, threshold and Turkish feedback sentence; replace the failed rules after
   asking them what the errors look like, find a verifiable source for the shoulder rules, and pre-register again.
4. Test per-person baseline calibration (a few reference reps per patient, then a threshold relative to that person) as
   a pre-registered hypothesis: the within-person AUROC is much better than the fixed-threshold sensitivity.
5. Make the browser run reproducible (fresh pose landmarker per run) and evaluate the streaming counter on fresh data.
6. A physiotherapist screen to set per-patient thresholds and see the rep log (today thresholds live in a JSON file).
7. Evaluate the visibility gate (does "not sure" fire when the pose is actually wrong?).

### After the hackathon: a tool for physiotherapists and their patients
The goal is an app that keeps physiotherapists in touch with their patients between visits. The physiotherapist would
see each patient's rep scores and, with the patient's consent, the exercise videos; give feedback; suggest a different
exercise; and tell the patient when a movement looks unsafe. Feedback would then come right after a set, or between
sets, instead of at the next appointment. Clinics could offer closer supervision packages (up to seven days a week) to
patients who want them or who need to be watched while they exercise.

None of this exists yet. Today FormCheck runs only in the browser, stores nothing and sends no video anywhere. A version
that shares videos would need explicit consent, secure storage and a check against health-data law (KVKK in Turkey),
and its benefit (time to feedback, adherence, safety) would have to be measured, not assumed.

## Built with
Python, NumPy, SciPy, pandas, scikit-learn, OpenCV, MediaPipe (Python and Tasks Vision JS), HTML/JavaScript.

## Attribution
- REHAB24-6: Černek A., Sedmidubsky J., Budikova P., Jánošová M., Katzer L., Procházka M. Zenodo 2024,
  doi:10.5281/zenodo.13305826, CC BY-NC 4.0. Paper: Černek, Sedmidubsky, Budikova, "REHAB24-6: Physical Therapy Dataset
  for Analyzing Pose Estimation Methods", SISAP 2024. Demo clip: trimmed, downscaled excerpt, non-commercial use.
- MediaPipe Pose Landmarker (Apache-2.0); Bazarevsky et al., "BlazePose: On-device Real-time Body Pose tracking",
  arXiv:2006.10204, 2020.
- Rule sources and other references: docs/rules.md and docs/PLAN.md in the repository.
- AI assistance: the code and documentation were written largely with AI coding assistants (Anthropic's Claude Code),
  directed and checked by the team; the pre-submission audit was also run with an AI model.
