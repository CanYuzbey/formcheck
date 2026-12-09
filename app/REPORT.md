STATUS: DONE

# FormCheck Care: morning report (clickable simulation, physiotherapist and patient)

## How to open it

- Branch `care-app`, worktree `C:\dev\hackathons\med-ai-devops\formcheck-care-app`, branched from `main` at `3673c69`.
  Several commits, nothing pushed, nothing merged. `git diff main -- demo/` is empty.
- The app is in `app/`. It needs a static server started from the **repository root**, because it reads
  `../demo/config.json` and plays `../demo/assets/squat_PM105_c18.mp4`:

  ```
  cd C:\dev\hackathons\med-ai-devops\formcheck-care-app
  python -m http.server 8765
  ```

  Then open http://localhost:8765/app/ (add `?lang=en` or `?lang=tr`). Opening `index.html` as a file does not work,
  because browsers block `fetch` from `file://`.
- Use the **Patient | Physiotherapist** switch at the top. It stays on the same patient: switching from Ayla's
  physiotherapist page opens Ayla's patient app, and the other way round. In the patient view, "As:" picks which
  fictional patient you are.
- **Reset demo data** (top right) rebuilds the mock data. All data lives in this browser's localStorage under
  `formcheck.care.v1`. Two tabs stay in sync: open the patient in one tab and the physiotherapist in another, and a
  message or session sent in one appears in the other without a reload.
- GitHub Pages deploys only `demo/`, so this app is not public anywhere.

## What works end to end (walked in a browser at 375 px and desktop width)

1. **Assigning a recurring exercise.** I opened Zeynep, then Assign exercise: leg abduction, every day, 2 × 10,
   start/end dates and a note. The programme tab showed "not yet seen by patient". One click to Patient showed it
   under "Changes to your programme" with the note and in Today's list. "Got it" marks it seen, and the physiotherapist
   then sees "seen by patient" (checked again after the last fixes).
2. **Recording and sending a session** (Ayla, squat, phone width). Camera placement and the physiotherapist's note,
   then a simulated recording with a live rep counter and verdict, then the result (10 reps, 3 flagged by the rule),
   pain 0–10, difficulty, a note, and "send my video" on or off. On the physiotherapist side it appears as unreviewed in
   the list, the patient page and the session log.
3. **Review** (physiotherapist, desktop). Video, rep-by-rep table with scores and the threshold, what the patient
   reported, and feedback (sent and marked reviewed). "Flag as dangerous movement" takes a reason and an optional "stop
   this exercise until we talk". The patient then sees a red box on Today with the exercise and reason, the exercise card
   says not to do it, and the feedback tab shows the comment as new.
4. **Replace before the appointment.** Squat → leg abduction with a required note. The old assignment closes the day
   before the new one starts and past sessions stay. The new one starts tomorrow, because the squat was already done
   today. The patient sees "squat → leg abduction", the before/after dose and the note. "Change" (same exercise,
   3 × 8 → 3 × 6) and "Stop" (with a note) were driven by script in the page (filling the form and clicking, with the
   browser's `confirm` dialog stubbed to "yes"), not by hand; both show up on the patient's Today screen.
5. **Messages both ways**, with unread counts on each side, "read / not read yet" on the physiotherapist's messages,
   and the away placeholder on both sides.
6. **Exercise pages.** The physiotherapist edits how-to, camera placement, what it works, benefits and when to stop.
   The patient's exercise page showed the edited text with "written by …, today HH:MM".
7. **Unvalidated exercise** (Ece, arm abduction, Turkish UI, video not sent): rep count only, "Rule not validated,
   no automatic feedback", and on the physiotherapist side "Video not shared: the patient sent the results only".
8. The **Reset** control works (also script-driven with `confirm` stubbed).
9. Turkish and English switching works.
10. There are no console errors after the last fix. The errors I hit were a detached video firing events after
    leaving the record page (fixed), and once a stale cached `store.js` after an edit: `python -m http.server` lets
    the browser cache modules, so after pulling changes do a hard reload (Ctrl+Shift+R).
11. `PYTHONPATH=src python -m pytest -q` gives **82 passed, 1 skipped**, the same as `main` before I started.

## What is simulated or a placeholder

The UI marks each of these where it appears. A yellow "Simulation … mock data" bar is on every screen.

- **Every person, condition, message and number in the mock data is invented.** The names are deliberately
  fictional ("Örnek", "Deneme", "Taslak", "Kurmaca", "Hayal"), and none come from the dataset.
- **Past sessions (history):** rep counts and rule scores are random numbers drawn around each rule's threshold
  (`app/js/seed.js`). Each review page says "Mock data: … generated at random".
- **Recording:** no camera opens and nothing is uploaded. The demo's sample clip plays as "the recording".
  - **Squat:** the per-rep scores and verdicts are the **real checker output on that clip**. I captured them by running
    `demo/index.html?autoplay` unchanged and reading its rep table: 10 reps, 3 flagged (reps 8–10), which matches the
    README. They are stored in `app/js/sample-result.js`. The physiotherapist also sees the dataset's correct/incorrect
    label per rep for these sessions only.
  - **Leg abduction** (the other validated exercise): the scores are made-up numbers, labelled as such.
  - **The four unvalidated exercises:** a rep count only (the target), with no score and no verdict.
  - The clip is always the squat. On other exercises it is labelled "placeholder video", and the live counter is
    simulated. Pressing "Finish" early still returns the full simulated count.
- **"Try the real checker ↗"** opens `../demo/` in a new tab. Its results are **not** carried back into the app. I did
  not embed or change the checker, so `frameSignals`, `countSignal`, `ruleScore`, `newState` and `step` are untouched.
- **Videos** in the session log and grid all show the same sample clip.
- **Placeholders, not working:**
  - "Your physiotherapist is away, a colleague will answer" (patient messages)
  - The disabled "Away → covered by" switch (physiotherapist messages)
  - The KVKK notice and consent (patient overview and the send form)
- There is no sign-in, payment, supervision package, server or notification.

## Decisions I made on your behalf

- **The schedule is derived, never stored.** Only assignments (exercise, weekdays, sets, reps, start, end, note) and
  sessions are stored. One function (`occurrences()` in `app/js/store.js`) works out done, missed, today and upcoming,
  and the patient's week, the adherence figures and the "missed" counts all use it.
  - A session counts for the day and assignment it was recorded on.
  - One session = one recording of the whole dose (sets × reps), and the video is one clip per session.
- **Change and replace never edit an assignment in place.** The old one gets an end date (the day before the new
  start) and a link to the new one, so history and adherence stay correct. The note is required for both. Change keeps
  the exercise; Replace must pick a different one. The new start defaults to today, or to tomorrow if the patient
  already did the old exercise today.
- **Stop** ends the assignment yesterday, so today drops off, and requires a note.
- **Two separate flags, kept apart in the data and the UI:** the rule's automatic per-rep flag, and the
  physiotherapist's per-session "dangerous movement" flag. The second is shown to the patient, can say "stop this
  exercise until we talk" and can be resolved. While a stop flag is open, every way to record is blocked: the
  Record button is gone from Today and the exercise page, and the `#/me/<patient>/record/<id>` route shows the stop
  notice instead of the recorder. I checked all three in the browser.
- **Known side effect:** the assignment is not paused while a stop flag is open, so those days count as **missed**
  (`occurrences()` in `app/js/store.js`). Adherence drops and the patient moves up the triage list for following the
  instruction. I left it as is; see question 4.
- **Exercise names, validated status, thresholds, feedback text and camera text come from `../demo/config.json`.**
  Nothing about validation is hard-coded, so if the config changes, the app follows.
- **Scores:** a session shows "n of m reps flagged by the rule". The progress chart plots the flagged share per session
  and says "only one rule is checked; this is not an accuracy or quality score". Unvalidated exercises get no score, no
  verdict and no score chart.
- **Exercise pages are one library per physiotherapist**, shown to all their patients. Patient-specific instructions go
  in the assignment's "note to the patient".
  - The editor edits the text of the current UI language; switch TR/EN to edit the other.
  - Camera text was seeded from the config's camera placement.
  - The seeded how-to texts are my own plain examples and have not been reviewed by a physiotherapist.
- **Language:** seeded text is bilingual `{tr, en}`; anything typed in the app is stored as typed, in one language,
  and shown in both UIs.
- **"Who to open first"** sorts the patient list by:
  - open danger flags ×100
  - unread messages ×30
  - sessions with pain ≥ 6 in the last 7 days ×25
  - unreviewed sessions ×10
  - rule-flagged reps in unreviewed sessions ×2
  - missed sessions in the last 7 days ×5

  The weights are my guess; the list can also be sorted by next appointment or name.
- **Technical:**
  - Hash routes (`#/pt/...`, `#/me/<patient>/...`), so Back works and screens can be linked.
  - Plain ES modules, no framework and no build step.
  - Styling is only in `app/css/app.css` plus copies of `tokens.css`, `components.css` and the fonts in `app/assets/`.
    The JS relies only on class names, `.tr`/`.en` and `[hidden]`.
  - Copying `tokens.css` brought its dark-mode rules along, so the app follows the system theme. I took screenshots
    in dark mode.
- I added a `care-app` entry to `C:\dev\hackathons\med-ai-devops\.claude\launch.json` (that folder is not a git repository, so neither main nor this branch sees it) so the browser
  pane could serve this worktree on port 8765. There is also `.claude/launch.json` in the branch for the same purpose.

## Added beyond the brief

- **Patient list:** each card shows open danger flags, unread messages, high-pain sessions, unreviewed sessions,
  rule-flagged reps not yet reviewed, missed sessions (7 days), adherence over 14 days, last pain and the next
  appointment with "in N days".
- **Patient page:**
  - **Needs attention:** a block with links to each item.
  - **Personal data:** occupation, goals, precautions, the number of appointments held, and when consent was given.
  - **Adherence:** over 14 days and since start, plus a weekly adherence chart and a pain-after-session chart.
  - **Clinical notes:** private notes the patient never sees.
  - **Session log:** missed sessions shown inline, filters (unreviewed, with rule flags, dangerous), and a video-grid
    view.
- **Review page:** "Next unreviewed →", and feedback marks the session reviewed by default.
- **Patient side:**
  - A week strip on Today (done, missed, today, planned).
  - A two-week day list in the programme.
  - A "new" marker on feedback, and an unread count on chat.
  - The option to send results without the video, with a warning for unvalidated exercises.
  - A "call 112 in an emergency, not the app" line under chat.
- **Two-tab live sync** through the `storage` event.
- **Draft protection:** marking reviewed, flagging or resolving a flag keeps any unsent feedback text in the box. The
  exercise-page editor warns that switching language before saving loses the edit.
- **Attribution footer** on every screen for the sample clip: the REHAB24-6 dataset citation and its CC BY-NC 4.0
  licence.

## What I could not verify

- **Real devices:** I tested in the desktop app's browser pane at 375 × 812 and at desktop width, not on a real
  phone or in Safari.
- **Light mode:** spot-checked at phone width (patient list with the danger chip, review page with the flag form,
  patient Today), and the same screens in dark mode after the colour change. All were readable. Not every screen was
  checked in light mode.
- **Accessibility:** the accessibility tree shows some buttons whose only content is a hidden `.tr`/`.en` pair as
  unnamed. This may be a limit of the tool, but it is worth an `aria-label` check during the redesign. I did not run a
  screen reader or a contrast checker.
- **Clinical text:** no physiotherapist has read the mock exercise texts, precautions or the triage weights.
- **Real checker results:** the hand-back from the real checker into the app is not built, so a live camera session
  never produces a stored session.

## Questions before a real backend

1. **Video:** do we store the patient's video at all, or only the pose landmarks plus scores, with video upload only
   on request? This decides most of the KVKK work, storage cost and what "consent" covers. Who may see a video (only the
   treating physiotherapist, the covering colleague, the clinic)?
2. **One session:** is it one recording per scheduled day (my assumption), one per set, or free practice? Should extra
   sessions on unscheduled days count towards adherence?
3. **The covering colleague:** do they get the full patient page, or only messages? Who decides cover, and when does it
   end?
4. **Danger flags:** should "stop this exercise" also pause the assignment automatically? It does not now, so the
   stopped days count as missed. Should the patient get a push notification?
5. **Response time:** what same-day promise (if any) do we show the patient? There is a placeholder line saying "aims
   to look the same day (simulation)".
6. **Exercise pages:** per physiotherapist (my assumption), per clinic, or one shared library? Do physiotherapists
   write both TR and EN?
7. **Assigning other exercises:** may physiotherapists assign exercises the checker does not know (no rule, rep count
   only, or nothing)? Today only the six dataset exercises exist.
8. **Thresholds:** should a physiotherapist be able to adjust a rule's threshold per patient? The README presents that
   as the reason for keeping rules, but it would need its own validation story and is not in this app.
9. **Patient list ranking:** which signals should rank it (the weights above are guesses), and should a pain rating at
   or above some level alert the physiotherapist immediately?
10. **Accounts and devices:** how does a patient get linked to a physiotherapist (invite code, clinic onboarding)? Can
    one patient have two physiotherapists?
