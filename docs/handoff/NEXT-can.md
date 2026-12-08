# Next tasks for Can (after the hackathon submission)

Written 2026-12-09 by Emir. Three tasks, in order of value. You are the only one with the REHAB24-6 data and the
landmark cache, so these can only be done on your machine.

Rules that apply to all three (same as before, they are what kept the evaluation honest):

- Design on development persons 1-3 only. Test persons 4-10 are run once per candidate, after the candidate is frozen.
- Write the plan as a new amendment in `docs/prereg.md` and commit it **before** the test run, in a separate commit.
  Last time the protocol, the rule freeze and the first test result were committed within three minutes, and we could
  not show the order. Keep a short dated log this time.
- Do not change `frameSignals`, `countSignal`, `ruleScore`, `newState` or `step` in `demo/index.html` without changing
  the Python side too and re-running `tests/test_js_parity.py` with the landmark cache.
- Report results that did not work. A rule that fails stays "not validated" in the demo.

## 1. Validate the four exercises that give no feedback today

Only squat and leg abduction give feedback. Current test results (within-person AUROC, MediaPipe 2D, camera 17 / 18):

| Exercise | AUROC c17 / c18 | What is wrong |
|---|---|---|
| Push-up | 1.00 / 0.94 | The score separates well, but the feedback text is not supported on camera 17. Find out what the rule really measures there and whether a correct text exists. |
| Arm abduction | 0.60 / 0.65 | Rule is weak. |
| Arm VW | 0.49 / 0.56 | Rule is at chance. |
| Lunge | 0.40 / 0.42 | Not a code bug: the incorrect lunges in the dataset differ in the front leg, and the rule measures something else. Needs a new rule. |

For each one: look at the dataset's own description of the "incorrect" variant, watch development-person reps, and
write one candidate rule that measures that error. Also say what view the rule needs (side or front) and check the
per-view split the way Amendment 5 did for the squat.

Also: `demo/config.json` shows squat sensitivity 0.46, the README says 0.45 (20/44). It is double rounding in
`eval/export_demo_config.py`. Please fix and regenerate.

## 2. Improve the tracking and the skeleton

Today: MediaPipe Pose Landmarker "full", 2D image coordinates. Angle error against mocap (E1): median 4.8 deg,
mean 8.4 deg, 90th percentile 15.7 deg. Rep count error (E2): 2.59 (c17) and 2.99 (c18).

Things to try, each measured with the same E1 and E2 scripts so the numbers are comparable:

- The "heavy" model instead of "full" (accuracy against speed on a phone; report frames per second too).
- Dropping or holding frames where landmark visibility is low, instead of using them.
- World (3D) landmarks instead of 2D for the angles that are measured out of the image plane.
- Candidate G from Amendment 4 cut count error from 1.95 to 1.34 on its subset but was never deployed. Decide whether
  to deploy it, with a new amendment.
- A front-view guard for the squat (audit finding 15, still not built): the rule needs a side view and the demo does
  not stop a user who stands facing the camera.

## 3. Sources for the angle thresholds

Most thresholds are calibrated on three people, and the squat cue is not supported by the paper we cited for it
(Straub and Powers 2024 treat forward tibial inclination as a dosing variable, not an error).

For each of the six exercises, find what the physiotherapy literature gives as the target range or the error to avoid:
the joint, the angle, the plane it is measured in, the population (healthy, post-operative, older adults), and the
full reference. Put it in `docs/rules.md` as a table. Where the literature gives no number, write that; do not fill
the gap with a number from a website or from an AI model without a source you have opened and read.

## Not in this list

Emir is designing the physiotherapist and patient views (mock data, separate folder, not deployed to the live demo).
Nothing here depends on that.
