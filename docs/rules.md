# Rule registry. Every threshold: source, or "calibrated on training subjects only".

## Frozen rules (as implemented in `src/formcheck/rules.py`, commit `3c8b0b1`)
One rule per exercise was implemented and frozen; the longer v0 candidate list further down was written earlier and
is kept for transparency. "calibrated" = threshold fitted on development persons 1-3 (Youden).

| Exercise | Rule | Score (higher = worse) | Threshold | Cited source | Verification status (2026-12-06) |
|---|---|---|---|---|---|
| Arm abduction | keep_body_still | range of the working-side body line during the rep (deg) | calibrated | S4 | **Not verified.** Common physiotherapy cue; cited leaflet wording could not be verified (see below). |
| Arm VW | full_arm_raise | minus peak wrist height above shoulder / arm length (mean of left and right) | calibrated | S4 | **Not verified.** Common physiotherapy cue; cited leaflet wording could not be verified (see below). |
| Push-up | straight_body_line | 160 deg minus minimum shoulder-hip-ankle angle (mean of left and right) | literature (160 deg) | S5 | Not re-checked in this audit, including whether S5 itself gives the 160 deg number or only "straight line". |
| Leg abduction | no_trunk_lean | range of trunk lean during the rep (deg) | calibrated | S3 | **Verified** (wording below). |
| Lunge | rear_knee_90 | minimum rear-knee angle minus 90 deg | literature (90 deg) | S2 | Not re-checked in this audit. Note: the S2 summary below names the *front* knee at about 90 deg; the rule measures the *rear* knee. |
| Squat | knee_over_ankle | maximum horizontal knee-ankle offset / shank length (mean of left and right) | calibrated | S1/S2 | Not re-checked in this audit. |

### Verification status (2026-12-06)
- **S3 verified.** South Tees Hospitals NHS FT, "Hip abduction in standing",
  https://www.southtees.nhs.uk/resources/hip-abduction-in-standing/ : "Keep the upper body straight and do not lean."
  The leaflet also says to take care not to lift at the hip and to keep the toe pointing forwards.
- **S4 not verified.** The readable part of WWL "Shoulder Exercises Level 1"
  (https://www.wwl.nhs.uk/pdfreader/cnv-wwl-68ca8bcea649c6.21821427) has no trunk-lean or "as far as comfortable"
  instruction; the CUH active shoulder range-of-motion page has no posture cue; other candidate pages could not be read.
  The arm abduction and arm VW rules therefore have no verified source. We describe them as "common physiotherapy cue;
  cited leaflet wording could not be verified". The demo shows an "unverified source" badge for both.
- **S1, S2, S5:** not re-checked in this audit; we do not claim they are verified.
- No physiotherapist or clinician has reviewed these rules, thresholds or the Turkish feedback sentences.

## Original candidate list (v0, written before the rule freeze)

Sources
- [S1] Straub RK, Powers CM. A Biomechanical Review of the Squat Exercise. Int J Sports Phys Ther 2024;19(4):490-501 (PMID 38576836).
  Trunk-tibia angle within ±10° = balanced squat; spine neutral; trunk lean shifts load to hip.
- [S2] Boyd J, Milton K. The Undervalued Lunge. NSCA Personal Training Quarterly 4(4):44-49.
  Front knee ≈90°, knee above ankle not past toes, torso upright, knee and toes point forward; hip/knee/ankle ≥90° at bottom.
- [S3] South Tees NHS, "Hip abduction in standing" leaflet. Upper body straight, no lean, do not hike the hip, toes forward, controlled.
- [S4] NHS shoulder exercise leaflets (e.g. WWL "Shoulder Exercises Level 1"). Arm raise with elbow straight, no shrug/trunk lean. (wording could not be verified, 2026-12-06; see above)
- [S5] FitnessGram 90° push-up protocol. Body straight line head-to-heels, elbows to 90°.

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
look at training-subject videos only, before any test-subject evaluation (logged in .scratch).
