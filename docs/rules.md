# Rule registry. Every threshold: source, or "calibrated on training subjects only".

## Frozen rules (as implemented in `src/formcheck/rules.py`, commit `3c8b0b1`)
One rule per exercise was implemented and frozen; the longer v0 candidate list further down was written earlier and
is kept for transparency. "calibrated" = threshold fitted on development persons 1-3 (Youden).

| Exercise | Rule | Score (higher = worse) | Threshold | Cited source | Verification status (2026-12-06) |
|---|---|---|---|---|---|
| Arm abduction | keep_body_still | range of the working-side body line during the rep (deg) | calibrated | none (common physiotherapy cue) | **Not in the cited S4 leaflet.** Project's own rule, a common physiotherapy cue (see below). |
| Arm VW | full_arm_raise | minus peak wrist height above shoulder / arm length (mean of left and right) | calibrated | none (common physiotherapy cue) | **Not in the cited S4 leaflet.** Project's own rule, a common physiotherapy cue (see below). |
| Push-up | straight_body_line | 160 deg minus minimum shoulder-hip-ankle angle (mean of left and right) | project's own (160 deg; coded as kind `literature`) | S5 (straight line only) | **Partly.** S5 says straight line head to toes and elbows to 90 deg; the 160 deg number is not in it. |
| Leg abduction | no_trunk_lean | range of trunk lean during the rep (deg) | calibrated | S3 | **Verified** (wording below). |
| Lunge | rear_knee_90 | minimum rear-knee angle minus 90 deg | literature (90 deg) | S2 | **Supported** (third audit, web pass): S2 says to lower until both knees are at about 90 deg, so the rear-knee rule is covered. |
| Squat | knee_over_ankle | maximum horizontal knee-ankle offset / shank length (mean of left and right) | calibrated | none (common coaching cue) | **Not supported by S1.** S2 states the cue for the lunge, not the squat. See below. |

### Verification status (2026-12-06)
- **S3 verified.** South Tees Hospitals NHS FT, "Hip abduction in standing",
  https://www.southtees.nhs.uk/resources/hip-abduction-in-standing/ : "Keep the upper body straight and do not lean."
  The leaflet also says to take care not to lift at the hip and to keep the toe pointing forwards.
- **S4 not verified.** The readable part of WWL "Shoulder Exercises Level 1"
  (https://www.wwl.nhs.uk/pdfreader/cnv-wwl-68ca8bcea649c6.21821427) has no trunk-lean or "as far as comfortable"
  instruction; the CUH active shoulder range-of-motion page has no posture cue; other candidate pages could not be read.
  The arm abduction and arm VW rules therefore have no verified source. We describe them as "common physiotherapy cue;
  not found in the cited S4 leaflet". The demo shows an "unverified source" badge for both.
- **S1 does not support the squat cue.** Straub and Powers 2024 (PMC full text searched): "toe" occurs only for toe-out
  rotation; forward tibial inclination is treated as a dosing variable (more upright in the acute phase of knee
  conditions, then a deliberate progression to more forward knee travel). The "knee above the ankle, not past the toes"
  wording is in S2 and refers to the lunge. The squat rule is therefore a common coaching cue; current literature does
  not treat forward knee travel as an error in itself. Label in `rules.py`: "common coaching cue; not supported by S1; S2
  states it for the lunge". The demo shows an "unverified source" badge.
- **S2 supports the lunge rule.** It says to lower until both knees are at about 90 deg (earlier versions of this file
  named only the front knee). Page numbers (44-48 or 44-49) not confirmed.
- **S5 gives the straight line, not 160 deg.** FitnessGram (2007 manual reprint): "head to toes" straight line and elbows to
  90 deg. The 160 deg threshold is this project's own choice; `rules.py` marks the source accordingly.
- **S4 does not contain the arm rules.** The WWL "Shoulder Exercises Level 1" leaflet (two versions read) has no standing
  arm raise, no trunk-lean cue and no "as far as comfortable". Levels 2 and 3 were not checked.
- No physiotherapist or clinician has reviewed these rules, thresholds or the Turkish feedback sentences.

## Original candidate list (v0, written before the rule freeze)

Sources
- [S1] Straub RK, Powers CM. A Biomechanical Review of the Squat Exercise. Int J Sports Phys Ther 2024;19(4):490-501 (PMID 38576836).
  Trunk-tibia angle within ±10° = balanced squat; spine neutral; trunk lean shifts load to hip.
- [S2] Boyd J, Milton K. The Undervalued Lunge. NSCA Personal Training Quarterly 4(4):44-49.
  Lower until both knees are ≈90° (checked 2026-12-06), knee above ankle not past toes (stated for the lunge), torso upright, knee and toes point forward; hip/knee/ankle ≥90° at bottom.
- [S3] South Tees NHS, "Hip abduction in standing" leaflet. Upper body straight, no lean, do not hike the hip, toes forward, controlled.
- [S4] NHS shoulder exercise leaflets (e.g. WWL "Shoulder Exercises Level 1"). Arm raise with elbow straight, no shrug/trunk lean. (this wording is NOT in the leaflet read, 2026-12-06; see above)
- [S5] FitnessGram 90° push-up protocol. Body straight line head to toes, elbows to 90°. The 160° threshold is not in it (the project's own choice).

| Exercise | Rule | Measure | Default threshold | Source |
|---|---|---|---|---|
| Squat | depth | min knee angle | ≤ 100° (calibrate) | S1 (no numeric depth) → calibrated |
| Squat | trunk-tibia balance | trunk lean − tibia lean at bottom | within ±10° | S1 |
| Squat | knee valgus | frontal knee-ankle-hip deviation | calibrate | S2 (direction only) |
| Lunge | front knee depth | min front-knee angle | ≈ 90° ± 15° | S2 |
| Lunge | trunk upright | trunk-to-vertical | calibrate | S2 (direction only) |
| Lunge | knee over ankle | horizontal knee–ankle offset / shank length | calibrate | S2 |
| Leg abduction | trunk lean | trunk-to-vertical (frontal) | calibrate | S3 |
| Leg abduction | hip hike | pelvis tilt | calibrate | S3 |
| Arm abduction | elbow straight | elbow angle | ≥ 160° (calibrate) | S4 |
| Arm abduction | trunk lean | trunk-to-vertical | calibrate | S4 |
| Push-up | body line | shoulder-hip-ankle angle | ≥ 160° | S5 |
| Push-up | depth | min elbow angle | ≤ 90°+tol | S5 |
| Arm VW | to define after seeing data | | | |

The REHAB24-6 paper does not state which error was simulated per exercise; rules are frozen after a
look at training-subject videos only, before any test-subject evaluation; this step was not logged (see the 2026-12-07 note in docs/prereg.md).
