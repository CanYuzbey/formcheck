# Next tasks for Can

Written 2026-12-09 by Emir. **This replaces the first version of this file** (validate four exercises, improve
tracking, source the thresholds). Those tasks are dropped; the reason and the full plan are in
[DEMO-PLAN.md](DEMO-PLAN.md). Read that first.

In short: research on the Turkish market says not to build a product until we know whether physiotherapists would
pay. So for the next two weeks we build one demo to show in interviews, and nothing else. No new rules, no threshold
changes, no more evaluation on the dataset. You do not need the REHAB24-6 data for any of this.

You take the **patient side on the phone**. Emir takes the clinician side and the link between the devices.

## 1. Phone test (days 1-3, before anything else)

Open the live demo (https://canyuzbey.github.io/formcheck/) on your own phone, in a normal room.

- For squat (camera from the side) and for leg abduction (camera from the front): film one set of 10 correct reps
  and one set of 10 reps with the fault done on purpose. Write down, for each set: reps counted, reps flagged, the
  phone model, the distance and anything that went wrong (body out of frame, tracking lost).
- Pass, fixed in advance: count within 1 of 10 in every set, at least 7 of 10 faulty reps flagged, at most 2 of 10
  correct reps flagged. Emir does the same on his phone. An exercise that fails is out of the demo. Do not change a
  threshold to make it pass.
- Then check whether the phone can run the checker and record the camera stream (MediaRecorder) at the same time
  without stuttering. If it cannot, the fallback is record first, analyse the saved video right after the set.

Put the numbers in `docs/handoff/PHONE-TEST.md`, whatever they are.

## 2. The real checker inside the care app (days 4-8)

Emir will push the `care-app-redesign` branch. Its "record" step plays a placeholder clip with a fake counter. Replace
it with the real checker from `demo/index.html`:

- camera, skeleton, rep count and rule verdict on the person in front of the phone;
- the measured value shown next to the threshold, in degrees. For the squat, show the shin tilt as the arcsine of the
  score (threshold 0.559 is about 34 degrees). This is display only;
- the video recorded and handed, with the per-rep scores, to the function Emir provides for sending a session.

Do not change `frameSignals`, `countSignal`, `ruleScore`, `newState` or `step`. Reuse them as they are.

Cut the patient flow to one path: today's exercise, check, result, send.

## 3. Camera help (days 9-10)

Whatever went wrong in the phone test (standing too close, wrong view, feet out of frame): make the screen say so in
one short line before the set starts. Only what the test showed; nothing speculative.

## 4. Together (days 11-12)

A full run on two phones and a laptop under five minutes, a recorded backup of that run, and one rehearsal of the
interview script on each other.

## Honesty rules for the demo

- No invented score anywhere. If the checker did not measure it, the screen does not show a number.
- No recorded analysis presented as live.
- The mocked parts (history, other patients, the package purchase) keep a visible "sample data" label.
