# Next tasks for Can

Written 2026-12-09 by Emir. **This replaces both earlier versions of this file.** The full plan is in
[DEMO-PLAN.md](DEMO-PLAN.md); read that first.

In short: research on the Turkish market says not to build a product until we know whether physiotherapists would
pay. So for the next two weeks we build one demo to show in interviews, and nothing else. The demo is two Android apps
on our own phones (one patient, one physiotherapist) and a physiotherapist page on a computer.

**You take the messaging and communication layer.** Emir takes the vision side (the checker on phone video). You do
not need the REHAB24-6 data for any of this, and you do not touch the rule code.

The starting code is the `care-app-redesign` branch (draft PR #2). It is a web simulation: patient and physiotherapist
views in one browser, sharing one localStorage, with mock data.

## 1. The app shell (days 1-2)

Wrap the care app in an Android shell so it installs as an APK. Capacitor is the suggestion: it runs the same HTML
and JavaScript in the phone's WebView, so nothing is rewritten. Make two builds from the one code base, a patient
app and a physiotherapist app (the view switch is fixed per build), and keep the physiotherapist view working in a
desktop browser.

Give Emir the first shell as early as you can, even empty: he has to check that the camera and MediaPipe run inside
it. If they do not, we fall back to the phone browser, and it is better to know on day 2.

## 2. The shared store (days 1-3)

Today everything lives in one browser. Two phones and a computer need one place to read and write. Suggestion:
Supabase free tier with a `sessions` table, a `messages` table and one bucket for video files, with open demo keys
(we film only ourselves; no real patient data ever goes in).

Done for day 3 means: a fake session created on the patient phone shows up on the physiotherapist phone and on the
computer, and a reply typed on either shows up on the patient phone, without reinstalling anything. Polling every
few seconds is fine; no push notifications.

## 3. Sessions and replies on real data (days 4-8)

Emir's checker hands you one finished session: exercise, per-rep measured values, threshold, flags and the video
file. Agree the exact shape with him on day 3 and do not let it drift. From there:

- the patient sends the session; it appears in the physiotherapist's inbox as unreviewed;
- the review screen plays the video and shows the rep table (measured value, threshold, flagged or not);
- three replies reach the patient's phone: written feedback, swap the exercise (with a note), flag a dangerous
  movement (with a reason, and "stop this exercise until we talk");
- one plain text message thread between the patient and the physiotherapist.

The care app already has all of these screens working on localStorage. The job is to move them onto the store, not
to redesign them.

## 4. The package screen and the computer build (days 9-10)

A mock "7-day supervision package" screen on the computer: the physiotherapist sets a price for their own patient
and sees what the patient would get. A "send offer" button shows the patient's view of the offer and nothing else.
No payment. It must not look like a public list of clinicians and prices; Turkish promotion rules forbid that.

## 5. Together (days 11-12)

A full run on two phones and a computer under five minutes, a recorded backup of that run, and one rehearsal of the
interview script on each other.

## Honesty rules for the demo

- No invented score anywhere. A session's numbers come from the checker or the screen shows none.
- The mocked parts (history, other patients, the package purchase) keep a visible "sample data" label.
- If something is not live (for example a session analysed after recording), the screen says so.

## Not yours, and not now

New rules, thresholds, tracking, anything on the dataset, sign-in, payments, push notifications, an iPhone build,
recurring schedules, the exercise library.
