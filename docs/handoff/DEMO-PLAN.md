# Interview demo: plan

Written 2026-12-09 for Emir and Can. This replaces the earlier backlog (more evaluation, more exercises).

## Why

Desk research (9 Dec) could not answer one question: would Turkish physiotherapists pay for this? Six Turkish
companies already claim camera scoring and none publishes proof of paying clinicians. So we stop building toward a
product and build one thing: a demo we can show in about ten interviews, starting with the physiotherapist we know.

Decisions already made (changed on 9 Dec, later the same day): about two weeks to the first interview. The demo is
**two Android apps installed on our own phones as APKs**, one for the patient and one for the physiotherapist, plus a
**web interface on a computer** for the physiotherapist. Interviews are both in person and by video call.

## What the physiotherapist sees, in under five minutes

| # | Screen | Device | What happens |
|---|---|---|---|
| 1 | Today's exercise | Patient phone | One exercise, where to put the camera, one Start button. |
| 2 | Live check | Patient phone | Skeleton, rep count, the measured angle next to the threshold, the fault named when a rep breaks the rule. Video is recorded. |
| 3 | Result and send | Patient phone | Reps, how many flagged, Send to my physiotherapist. |
| 4 | Inbox | Physio phone and computer | The new session appears, with its score. |
| 5 | Review | Physio phone and computer | The video, a rep table (measured angle, threshold, flagged or not), and three replies: write feedback, swap the exercise, flag a dangerous movement. |
| 6 | Reply arrives | Patient phone | The patient sees the feedback, the swap or the stop notice. |
| 7 | 7-day supervision package | Computer | The clinician sets a price for their own patient and sees what the patient would get. No payment. |

Screens 1, 3, 4, 5 and 6 exist in the `care-app-redesign` branch as a web simulation. Screen 2 exists in `demo/` as
the real checker. The work is to join them, put them in an app, and make the session travel between devices.

**How the apps are made.** Not a native rewrite. The existing web code is wrapped in an Android shell (Capacitor is
the suggestion), which gives an installable APK that runs the same HTML and JavaScript in the phone's WebView. This
keeps the rule code that is tested against Python. One code base gives three builds: patient APK, physiotherapist
APK, and the same physiotherapist screens opened in a browser on a computer. Nothing is published to a store and no
website needs to be deployed; the APKs are copied to our phones.

## Which exercises

Only squat and leg abduction have a validated rule today (push-up lost its feedback in the 7 Dec corrections; use the
STATUS.md on `main`, the copy in the old `formcheck/` folder is out of date).

| | Squat | Leg abduction (standing) |
|---|---|---|
| Rule | knee travels too far in front of the ankle | trunk leans sideways while the leg lifts |
| Camera | from the side | from the front |
| Threshold | 0.559 of shank length, which is a shin tilted about 34 degrees forward of vertical | trunk lean range 14.0 degrees |
| Lab result at that threshold | sensitivity 0.45, specificity 0.87 (side-view reps only: 0.80 and 0.76) | sensitivity 0.57, specificity 0.90 |
| Source | a coaching cue; the paper we cited does not support it | NHS leaflet, checked |

Squat is the lead exercise and leg abduction the second, each only if it passes the phone test below. The weak source
for the squat rule is something to put in front of the physiotherapist, not to hide: "is 34 degrees a sensible line?"
is one of the interview questions.

**Showing the angle.** The squat score is a ratio, not an angle. On screen it is shown as "shin tilt: 29 degrees
(line at 34 degrees)", computed as the arcsine of the score. This is a display conversion only; the rule, the score
and the threshold do not change, and the five parity-protected functions are not touched. Leg abduction is already in
degrees.

## Riskiest piece first: phone video in a normal room

Nothing has ever been tested outside the lab cameras. Do this in the first three days, before any other build work.
It needs no dataset, only the live demo page and a phone. Part 1 can start today in the phone browser; parts 2 and 4
need the first APK shell.

1. **Does the rule work on phone video?** Two people, two different phones, two rooms. For each exercise, each person
   films one set of 10 correct reps and one set of 10 reps with the fault done on purpose, camera placed as the app
   says. Pass, decided now, before filming:
   - rep count within 1 of 10 in every set;
   - at least 7 of 10 faulty reps flagged;
   - at most 2 of 10 correct reps flagged.
   If an exercise fails, it is out of the demo. No threshold changes to rescue it. If both fail, stop and talk: the
   demo cannot honestly show scoring, and that is itself a finding.
2. **Can the phone track and record at the same time?** Run the checker and record the camera stream together
   (MediaRecorder) on both phones. If it stutters, fall back to recording first and analysing the saved video right
   after the set. Then the screen must say "analysed after the set", not "live".
3. **Can a session cross devices?** The care app keeps everything in one app's storage. Two phones and a computer
   need one small shared store for the session record, the video file and the replies. Installing APKs removes the
   need to host a website; it does not remove the need for this store.
4. **Does the checker run inside the app?** MediaPipe with the GPU and the camera must work in the Android WebView,
   not only in Chrome. Build an empty shell with the live demo page inside it and repeat one set from part 1. If the
   WebView is too slow or the camera is refused, the fallback is a browser shortcut on the phone instead of an APK.

This is a sanity check on four people-sets, not a validation. Say so in interviews.

## Real and mocked

| Real | Mocked |
|---|---|
| Pose tracking, rep counting, the rule, the measured angle, on the phone, on whoever is in front of it | Accounts and sign-in: one fixed patient, one fixed clinician |
| The recorded video and the session record reaching the physiotherapist's phone and computer | Patient history, schedule and other patients in the list (labelled as sample data) |
| The physiotherapist's reply reaching the patient's phone | Payments and the package purchase |
| | Any notification (the page is refreshed or polled) |

Nothing shown as a score is invented, and no recorded analysis is presented as live. The sample-data label stays
visible on the mocked parts.

**Shared store (the main technical choice).** A hosted database with file storage on a free tier (Supabase is the
suggestion: a `sessions` table, a `messages` table, one video bucket, open demo keys). Both apps and the computer
page read and write it. The computer page can run from a local server on our laptop; for a video call we share the
screen. The public hackathon demo on GitHub Pages stays as it is. We film only ourselves, so no patient data is
stored; for a real product the video would have to stay in Turkey with consent, which is a question for later.

## Build order and who takes what

Split (changed on 9 Dec): **Emir takes the vision side** (the checker on phone video: tracking, counting, the rule
as it stands, the angle display, recording). **Can takes the messaging and communication layer** (the app shell,
the shared store, sessions and replies travelling between the three screens, the message thread).

| Days | Emir (vision) | Can (communication) |
|---|---|---|
| 1-3 | Phone test parts 1 and 2 on two phones and rooms. Part 4 as soon as Can's shell exists. | The APK shell with the care app inside (patient build, physio build). Part 3: the shared store, with a fake session going patient phone to physio phone to computer. |
| 3 | Together: decide which exercises stay, and whether the APK route holds. | |
| 4-8 | Screen 2 inside the app: the real checker replaces the simulated recording, with the angle and threshold shown and the video recorded. Tracking made steadier on phone video where the test showed problems. | Screens 3 to 6 on real sessions: send, inbox, review with video playback and the rep table, the three replies and a message thread reaching the patient's phone. |
| 9-10 | Camera placement help for the failure cases found in the phone test (body out of frame, wrong view). | Screen 7, the package screen. The computer web build. |
| 11-12 | Together: full run on two phones and a computer, timed under five minutes; a recorded backup video of the run; rehearse the interview once on each other. | |
| 13-14 | First interview (the physiotherapist we know), then fix what broke. | |

"Improving the vision" means making the existing check hold up on phone video: steadier tracking, fewer lost frames,
clearer camera guidance, an honest "not sure" when the body is not visible. It does not mean new rules or moved
thresholds; those stay frozen so that what we show is what was evaluated. Anything that changes a number the rule
produces (for example a different MediaPipe model) is written down with before and after results from the phone test.

The contract between the two halves is one function: the checker hands over a finished session (exercise, per-rep
measured values, threshold, flags, the video file), and the communication layer stores and delivers it.

For video-call interviews we do the patient side ourselves on camera, show the physiotherapist app by mirroring the
phone, and share the computer screen. In person, they hold the physiotherapist phone and can try the exercise on the
patient phone.

## The package screen

Shaped by what the regulations allow: it is a clinician pricing follow-up for their own existing patient, not a
public list of clinicians and prices. It shows: seven days, the exercises included, how many video reviews, the
clinician's reply time, and a price field the clinician fills in. A button says "send offer to patient" and does
nothing but show the patient's view of the offer.

## Cut list: deliberately not building

- Sign-in, real accounts, more than one clinician or one live patient.
- Payments of any kind.
- A native rewrite, an iPhone build, a store listing. Installing on the interviewee's own phone (we bring both phones).
- More exercises, new rules, threshold tuning, per-person calibration.
- Exercise library editing, recurring schedules, the colleague-cover placeholder. The message thread stays, but as
  plain text between one patient and one physiotherapist.
- Push notifications (the apps refresh or poll).
- Accessibility pass and further visual redesign.
- Anything for real patient data: consent flows, Turkish hosting, retention limits.
- A lawyer. That comes after the interviews, if they are positive.

## Dropped from the old backlog

- Validating the four exercises that give no feedback.
- Evaluating tracking changes on the lab dataset. Tracking is now improved against phone video only (Emir's side).
- New prereg amendments and further evaluation on REHAB24-6.
- A literature search for all six exercises. For the two demo exercises we ask physiotherapists instead.
- The `demo/config.json` rounding fix (0.46 against 0.45): cosmetic, needs the dataset, and the demo will show
  measured values.
- The front-view guard for the squat: we set up the camera ourselves in the demo.
- KIMORE or other patient datasets.
- Wiring the full care app (schedule, programme, library) to anything real.

## Interview script

About 30 minutes. One of us talks, the other writes down what was said, in their words. Ask about what they do today
**before** showing anything; ask about price **after**. Tell them at the start which parts are mock.

Before the demo:

1. Kendi ruhsatlı birimin var mı, yoksa başkasının kliniğinde mi çalışıyorsun? Yazılım alırken kim karar veriyor?
2. Hastalara ev egzersizini şu an nasıl veriyorsun (kağıt, WhatsApp videosu, uygulama)? En çok ne ters gidiyor?
3. Hastalar sana WhatsApp'tan video atıyor mu? Cevap veriyor musun? Bunun için para alıyor musun?
4. Fiziu, Fizyo Takip, Mobithera gibi bir şey denedin mi? Neden devam ettin ya da bıraktın?

Show the demo (five minutes), then:

5. Hastanın telefonundan gelen bu skor senin verdiğin herhangi bir kararı değiştirir mi? Hangisini?
6. Squat için çizgiyi kaval kemiği 34 derecede, bacak açmada gövde 14 derecede çektik. Sence mantıklı mı? Hastaya göre
   değiştirmek ister miydin?
7. Egzersizi değiştirme kısmı: bunu doktorun planına danışmadan yapabilir misin, yoksa sınırın nerede?
8. Bunun için ayda ne öderdin? (wait for their number first) 1.500 TL? 500 TL? Ödemen için ne yapması lazım?
9. Hastaların bir haftalık uzaktan takip için para öder mi? Ne kadar? Sen ne isterdin?
10. Şu an hazır olsa, kendi hastalarınla denemek için ön kayıt yaptırır mıydın? (a named commitment: a date to start a
    pilot, or a deposit)
11. Bunu kime göstermeliyiz? (ask for two introductions to unit owners)

What counts:

- **Worth building:** ten or more physiotherapists who own a licensed unit say they would pay about 1,500 TL a month,
  and a few pre-commit under question 10. Count unit owners separately from everyone else; an employed
  physiotherapist's "yes" is useful for the product, not for the bar.
- **Not worth building:** most say patients already send WhatsApp videos and they answer for free; the score would
  not change a decision they make; the price they name is 500 TL or less; nobody pre-commits.
- **Stop early:** if the first five, including at least three unit owners, all land on "not worth building", stop
  and write it up.

One gap to plan for: about ten interviews will not contain ten unit owners. Either recruit unit owners on purpose
through question 11 and keep going past ten, or treat the first ten as a first read and decide then whether to
continue.
