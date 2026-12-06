# Rule registry (v0). Every threshold: source, or "calibrated on training subjects only".

Sources
- [S1] Straub RK, Powers CM. A Biomechanical Review of the Squat Exercise. Int J Sports Phys Ther 2024;19(4):490-501 (PMID 38576836).
  Trunk-tibia angle within ±10° = balanced squat; spine neutral; trunk lean shifts load to hip.
- [S2] Boyd J, Milton K. The Undervalued Lunge. NSCA Personal Training Quarterly 4(4):44-49.
  Front knee ≈90°, knee above ankle not past toes, torso upright, knee and toes point forward; hip/knee/ankle ≥90° at bottom.
- [S3] South Tees NHS, "Hip abduction in standing" leaflet. Upper body straight, no lean, do not hike the hip, toes forward, controlled.
- [S4] NHS shoulder exercise leaflets (e.g. WWL "Shoulder Exercises Level 1"). Arm raise with elbow straight, no shrug/trunk lean. (to verify wording)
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
