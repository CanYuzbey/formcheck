# Interview demo: plan

Written 2026-12-09 for Emir and Can. This replaces the earlier backlog (more evaluation, more exercises).

## Why

Desk research (9 Dec) could not answer one question: would Turkish physiotherapists pay for this? Six Turkish
companies already claim camera scoring and none publishes proof of paying clinicians. So we stop building toward a
product and build one thing: a demo we can show in about ten interviews, starting with the physiotherapist we know.

Decisions already made: about two weeks to the first interview; a web app (patient in the phone browser, clinician on
a laptop); interviews both in person and by video call.

## What the physiotherapist sees, in under five minutes

| # | Screen | Device | What happens |
|---|---|---|---|
| 1 | Today's exercise | Phone | One exercise, where to put the camera, one Start button. |
| 2 | Live check | Phone | Skeleton, rep count, the measured angle next to the threshold, the fault named when a rep breaks the rule. Video is recorded. |
| 3 | Result and send | Phone | Reps, how many flagged, Send to my physiotherapist. |
| 4 | Inbox | Laptop | The new session appears, with its score. |
| 5 | Review | Laptop | The video, a rep table (measured angle, threshold, flagged or not), and three replies: write feedback, swap the exercise, flag a dangerous movement. |
| 6 | Reply arrives | Phone | The patient sees the feedback, the swap or the stop notice. |
| 7 | 7-day supervision package | Laptop | The clinician sets a price for their own patient and sees what the patient would get. No payment. |

Screens 1, 3, 4, 5 and 6 exist in the `care-app-redesign` branch as a simulation. Screen 2 exists in `demo/` as the
real checker. The work is to join them and make the session travel between two devices.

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
It needs no dataset, only the live demo page and a phone.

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
3. **Can a session cross devices?** The care app keeps everything in one browser's storage. A phone and a laptop
   need one small shared store for the session record and the video file.

This is a sanity check on four people-sets, not a validation. Say so in interviews.

## Real and mocked

| Real | Mocked |
|---|---|
| Pose tracking, rep counting, the rule, the measured angle, on the phone, on whoever is in front of it | Accounts and sign-in: one fixed patient, one fixed clinician |
| The recorded video and the session record reaching the laptop | Patient history, schedule and other patients in the list (labelled as sample data) |
| The clinician's reply reaching the phone | Payments and the package purchase |
| | Any notification (the page is refreshed or polled) |

Nothing shown as a score is invented, and no recorded analysis is presented as live. The sample-data label stays
visible on the mocked parts.

**Shared store and hosting (the main technical choice).** A hosted database with file storage on a free tier
(Supabase is the suggestion: one `sessions` table, one video bucket, open demo keys) and a static deploy from a
demo branch on a separate host. Not GitHub Pages on `main`: that is the public hackathon demo and stays as it is.
We film only ourselves, so no patient data is stored; for a real product the video would have to stay in Turkey
with consent, which is a question for later.

## Build order and who takes what

Split: **Can takes the patient side on the phone, Emir takes the clinician side and everything between the devices.**

| Days | Can | Emir |
|---|---|---|
| 1-3 | Phone test part 1 on his own phone and room. Part 2: tracking plus recording. | Phone test part 1 on his phone and room. Part 3: shared store and host, with a fake session going phone to laptop. |
| 3 | Together: decide which exercises stay. | |
| 4-8 | Screen 2 inside the care app: the real checker replaces the simulated recording, with the angle and threshold shown and the video recorded. Screens 1 and 3 trimmed to one path. | Screens 4, 5, 6 on real sessions from the store: video playback, rep table, the three replies reaching the phone. |
| 9-10 | Camera placement help and the failure cases found in the phone test (body out of frame, wrong view). | Screen 7, the package screen. |
| 11-12 | Together: full run on two phones and a laptop, timed under five minutes; a recorded backup video of the run; rehearse the interview once on each other. | |
| 13-14 | First interview (the physiotherapist we know), then fix what broke. | |

Before Can can start on day 4, Emir pushes the `care-app-redesign` branch (it exists only on Emir's machine).

For video-call interviews we do the patient side ourselves on camera and the physiotherapist opens the clinician
link on their own computer. In person, they can also try the exercise on our phone.

## The package screen

Shaped by what the regulations allow: it is a clinician pricing follow-up for their own existing patient, not a
public list of clinicians and prices. It shows: seven days, the exercises included, how many video reviews, the
clinician's reply time, and a price field the clinician fills in. A button says "send offer to patient" and does
nothing but show the patient's view of the offer.

## Cut list: deliberately not building

- Sign-in, real accounts, more than one clinician or one live patient.
- Payments of any kind.
- A native app. The patient side on the interviewee's own phone (we bring the phone, or do it on camera).
- More exercises, new rules, threshold tuning, per-person calibration.
- Exercise library editing, recurring schedules, the colleague-cover placeholder, the messaging thread (the reply to
  a session is the only message).
- Notifications.
- Accessibility pass and further visual redesign.
- Anything for real patient data: consent flows, Turkish hosting, retention limits.
- A lawyer. That comes after the interviews, if they are positive.

## Dropped from the old backlog

- Validating the four exercises that give no feedback.
- The heavy MediaPipe model, 3D landmarks, deploying the count fix from Amendment 4.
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
