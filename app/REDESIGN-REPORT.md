STATUS: DONE

# FormCheck Care: front-end redesign

## How to open it

- Branch `care-app-redesign`, made from `care-app` at `6b93232`. Worktree:
  `C:\dev\hackathons\med-ai-devops\formcheck-care-app-redesign`. Nothing is pushed or merged.
- Start a static server from the repository root (the app reads `../demo/config.json` and the sample clip):

  ```
  cd C:\dev\hackathons\med-ai-devops\formcheck-care-app-redesign
  python -m http.server 8766
  ```

  Open http://localhost:8766/app/ (add `?lang=tr` or `?lang=en`). Port 8765 is the other chat's server for the
  unchanged `care-app` worktree; keep them apart, since each port has its own localStorage. If you had the old version open on the same
  port, do a hard reload (Ctrl+Shift+R), because the browser caches the modules.
- Patient/Physiotherapist switch and TR/EN switch are top right. The **"Simulation · mock data"** tag top left
  opens a small menu with the full simulation notice, the patient picker ("As:") and **Reset demo data**.
- `git diff care-app -- demo/ src/ tests/` is empty. `PYTHONPATH=src python -m pytest -q`: **82 passed,
  1 skipped**, the same as before.

## The design system

Everything lives in `app/css/app.css` (one file, no build step, no external fonts). The kit files the other
chat had copied in (`app/assets/tokens.css`, `components.css`, the Host Grotesk fonts) are deleted; nothing
in the app uses them any more.

### Colours

| Token | Value | Used for |
|---|---|---|
| `--bg` | `#F2F4F7` | Page background, whitish gray, with a faint 22 px dot grid as the texture |
| `--surface` | `#FFFFFF` | Cards |
| `--surface-2` | `#E9EDF3` | Neutral chips, quiet fills |
| `--line` / `--line-strong` | `#D6DDE7` / `#9AA8BB` | Borders |
| `--ink` | `#0B1F3A` | Primary: dark blue. Text, main buttons, top bar, the hero card |
| `--ink-2` | `#14325C` | Hover on dark blue |
| `--muted` | `#4A5A70` | Secondary text |
| `--cyan` | `#22D3EE` | Accent. Only as a fill, or as text **on dark blue** |
| `--cyan-ink` / `--cyan-tint` | `#0B5F75` / `#E0F7FB` | Cyan-family text and chips on light backgrounds |
| `--orange` | `#F97316` | Dangerous-movement flag only (borders, bars) |
| `--orange-ink` / `--orange-tint` | `#B93D0B` / `#FFF0E5` | Text and fill of the flag |

Contrast (WCAG ratio, computed, not estimated):

| Pair | Ratio |
|---|---|
| ink on bg / on white | 15.0 / 16.5 |
| muted on bg / on white / on surface-2 | 6.4 / 7.0 / 6.0 |
| cyan on dark blue (and dark blue on cyan) | 9.1 |
| cyan-ink on cyan-tint / on white | 6.5 / 7.2 |
| orange-ink on orange-tint / on white / on bg | 5.1 / 5.6 / 5.1 |
| white on orange-ink (flag button) | 5.6 |
| cyan on bg (**not used for text**) | 1.6 |
| orange on bg (**not used for text**) | 2.5 |

Because plain cyan fails on the light background (1.6), it is never used for text or small marks there. On light
backgrounds the cyan family appears only as `--cyan-ink` text on `--cyan-tint` chips, or as a thick bar. The
big cyan "Start/Başla" button sits only on the dark-blue hero card.

### Where orange is used, and why

Orange means one thing: **a physiotherapist flagged a movement as dangerous**. It appears only where that flag
appears:

- Patient Today: the flag box ("Your physiotherapist found this movement risky", or "Stop: do not do this
  exercise for now" when stop is set), and the stop card's left bar.
- Patient results: the flag status on that session.
- Physiotherapist list: the flagged patient's left bar and the "open danger flag" chip.
- Physiotherapist patient overview: the "Open danger flag" line in Needs attention.
- Review: the "Flag as dangerous movement" form and its button, and the session chips.

Nothing else is orange: not errors, not high pain (dark blue chip), not missed sessions.

### Type

System font stack (Segoe UI Variable on Windows, SF on Apple, Roboto on Android). No web fonts to load.

| | Physiotherapist | Patient |
|---|---|---|
| Body | 16 px | 20 px |
| Small | 15 px | 18 px |
| H1 | 28 px | 32 px |
| H2 / H3 | 20 / 17 px | 26 / 22 px |
| Exercise name on the hero card | – | 38 px |
| Buttons | 16 px | 22 px, main buttons 72 px tall |

Measured with a script on every patient screen: all page text is 18 px or larger. The exceptions are the shared
chrome: the top bar and the tab labels (16 px), the tab badge number (14 px) and the dataset attribution in the
footer (15 px). On the physiotherapist side the smallest text is the small "high" label in the pain chip (13 px)
and the progress chart's axis labels (SVG, 10 units).

### Layout

- **Patient:** one column, max 560 px wide, centred. A bottom tab bar with four tabs and icons (it floats as a
  rounded bar on wider screens). Each screen has one large primary button. Sub-screens have a "‹ back" link at
  the top that goes back exactly one step.
- **Physiotherapist:** a left rail (My patients with an unread count, Exercise pages, the physiotherapist's name),
  and the content to its right. Below 900 px the rail moves above the content.
- Top bar (both roles): dark blue, with brand, simulation tag, role switch and language switch. On a phone it
  wraps to two rows and the role label shortens to "Fzt."/"Physio".

## What changed, screen by screen

Screenshots are in `app/screenshots/before/` and `app/screenshots/after/`, same file names. The patient is
shown in Turkish at 390 px, the physiotherapist in English at 1280 px. Both sets were taken with Chrome
DevTools device emulation at the true width, with the light colour scheme forced for both. Two notes on the
earlier "before" set in commit `1394ae4`. It was taken with plain headless Chrome, which cannot go narrower
than 500 px, so its phone shots looked clipped; the old app has no horizontal scroll at a real 390 px. And it
was dark, because the old app follows the system theme. The current "before" set shows the old app in its light
theme.

### Patient

**Today** (`p-today-phone`, `p-today-phone-long`, `p-today-flag-phone`)
- Before: header, patient picker, reset link and a beige simulation block took the top third of the phone. Then a
  small card with "Kaydet ve gönder", a week grid with a colour legend, five tabs.
- After: "Merhaba, Ayla" and the date, then the screen in a fixed order:
  1. a danger flag, if any (orange box, "Ne oldu? Oku");
  2. programme changes, if any ("Programın değişti" + "Tamam, gördüm");
  3. new feedback, if any;
  4. **the dark-blue hero card**: "Bugünkü egzersiz", the exercise name in 38 px, the dose, the physiotherapist's
     note, a big cyan **Başla** button and a "Nasıl yapılır?" link;
  5. a second exercise card if there are two today;
  6. done / stopped cards;
  7. the week strip (tick = done, cross = missed, ring = today) with "2 of 6 done, 1 missed";
  8. the next appointment.
  On a normal day only the hero and the week are there, so the hero is the first thing on the screen.
- If the exercise is stopped by a flag, the hero shows the stop line and no Start button.

**Recording** (`p-record-phone`): now **five steps** with "Adım n / 5" and a progress bar:
1. Set up the phone (camera placement + the physiotherapist's note) → "Kaydı başlat"
2. Recording (video, rep counter and live verdict *below* the video, not over it) → "Bitir"
3. Result (big rep number, flagged reps, or the "not validated" line) → "Devam"
4. "Nasıl hissettin?" pain 0–10 and difficulty → "Devam"
5. "Fizyoterapistine gönder": video on/off, optional note, the KVKK placeholder → "Gönder"

Then a "Gönderildi" screen with a single "Bugüne dön" button. "‹ Geri" always goes back one step and keeps
what was entered. The main button of each step is pinned above the tab bar, so it is always visible without
scrolling.

**Results** (was "Geri bildirim", `p-feedback-phone`, `p-session-phone`): one card per session with a plain
status: "Yeni not", "Fizyoterapistin baktı", "Henüz bakılmadı", or the orange flag. The session page puts
the physiotherapist's words first, then "Fizyoterapistine yaz", then the rep count, then the rep table
folded under "Ayrıntılar".

**Messages** (`p-messages-phone`): thread with large bubbles, a large composer, the "away" placeholder and the
112 note kept.

**Exercises** (`p-exercises-phone`, `p-programme-phone`, `p-expage-phone`): the old "Program" tab and the
"Egzersiz" tab are one tab now. Current exercises as cards (dose, dates, note, "Nasıl yapılır?"), then the
two-week calendar, then earlier exercises and other exercise pages folded away. The exercise page has a dark
hero with Start (or the stop line), then the how-to sections and "FormCheck ne yapar?".

### Physiotherapist

**My patients** (`t-list-desktop`, `t-list-phone`): grouped instead of one table:
"Look at these first" (open danger flag, pain ≥ 6 in the last 7 days, or an unread message), "Waiting for
review", "Nothing waiting". Each row has the reasons as chips (orange for a flag, dark blue for high pain and
unread, gray for the rest) and the facts (adherence, last pain, next appointment, last session). The sort menu is
kept.

**Patient page** (`t-patient-desktop`, `t-programme-desktop`, `t-sessions-desktop`): same tabs and content,
restyled. Needs attention is the first card on Overview. "Assign exercise" and "Message" are the two buttons
in the header.

**Review** (`t-review-desktop`): video left; FormCheck result, the one rule and the rep table right. The rep
table now scrolls inside its card (max 360 px) so the patient's report and the feedback form are not pushed far
down. The flag form is orange; everything else is dark blue.

**Assign / Change / Replace** (`t-assign-desktop`) and **Exercise pages** (`t-library-desktop`): restyled forms.
Exercise choice is a grid of cards with the "automatic feedback" / "not validated, no automatic feedback" badge.

## Every behaviour or data change

The stored data shape is unchanged: same localStorage key, same fields. A session recorded through the new
five-step flow is stored with exactly the fields the old flow stored (checked: pain, difficulty, comment,
video `'sample'` or `null`, source). `store.js`, `seed.js`, `util.js` and `sample-result.js` are untouched.

Changes in behaviour:

1. **Recording is five steps instead of three.** The old "send" step held the result, pain, difficulty, note
   and the video choice together; these are now steps 3, 4 and 5 with one question each. Same data.
2. **After sending, a "Sent" screen** (`#/me/<pid>/sent/<sid>`) with one button back to Today. Before: a toast and
   a jump to the session page.
3. **Patient tabs: five became four.** "Program" and "Egzersiz" are merged into "Egzersizler". The old route
   `#/me/<pid>/programme` still works and shows the merged page. "Geri bildirim" is renamed "Sonuçlar/Results",
   because it lists all sent sessions, not only ones with feedback.
4. **Patient picker and Reset moved** into the menu behind the "Simulation · mock data" tag. The short tag is
   always visible on every screen. The full simulation notice is one tap away (it was a block on every screen).
5. **"Needs attention first" sort is now tiered:** open danger flag first, then pain ≥ 6 (7 days), then unread
   messages; within a tier, the old score decides. Before, only the weighted score was used. The old note under
   the list already said "open danger flags, unread messages, high pain, …", but with the seed data Ayla (unread,
   high pain, 3 unreviewed) ranked above Mert (open danger flag); see `before/t-list-desktop.png`. The tiers make
   the order match the words. I put high pain before unread messages; the old note had unread first. The new
   note under the list says the new order.
6. **The physiotherapist list is grouped** into three groups when sorted by attention (the other sorts give one
   flat list, as before).
7. **The patient's danger-flag heading** reads "Dur: bu egzersizi şimdilik yapma" when the physiotherapist
   ticked "stop this exercise". It reads "Fizyoterapistin bu hareketi riskli buldu" when they did not.
8. **On the patient side, the "automatic feedback" badge is gone;** only the "not validated, no automatic
   feedback" line shows, and only where it applies. The physiotherapist still sees both badges.
9. **"Nasıl yapılır?" is no longer on the "done today" card.** It is still on the hero card, the Exercises tab
   and the exercise page.
10. **No dark mode.** The old kit followed the system theme. This design is light only.
11. **Review rep table** scrolls inside its card instead of growing the page.
12. **"Try the real checker ↗"** on recording step 1 is now a link inside the small simulation note (with "new tab;
    its results are not carried into this app") instead of a second button. Step 1 keeps a single button.
13. **Pain chip "high/yüksek" label** is new: pain ≥ 6 now shows the word next to the number, in the chip.

Kept on purpose: TR/EN switch, the one-click Patient/Physiotherapist switch (stays on the same patient), the
"simulation with mock data" label on every screen, the "not validated, no automatic feedback" wording on the four
unvalidated exercises (patient result, exercise cards, exercise page, physiotherapist badges and session pages),
the 112 note, the away placeholder, the KVKK placeholder, "Try the real checker ↗", the dataset attribution.

Outside the repository I added one entry, `care-app-redesign` (port 8766), to
`C:\dev\hackathons\med-ai-devops\.claude\launch.json` so the app's preview pane could serve this worktree.
That folder is not in git. Remove the entry if you do not want it.

## What I checked

In the browser pane, at 390 × 844 and at 1280 × 860:

- Patient: find today's exercise; record (Ayla, squat: 10 reps, 3 flagged, the real checker output), go back a
  step and forward again, the error when pain is missing, send, the Sent screen; read the result and the feedback;
  send a message; open an exercise page. Mert with an open flag; Zeynep's "programme changed" card and "Got it".
- Physiotherapist: find the flagged patient first in the list; review Ayla's unreviewed leg abduction, flag it
  with "stop this exercise" and switch to the patient to see the stop card; send feedback and see it as "Yeni
  not" for the patient; assign leg abduction every day to Zeynep and see "seen by patient" after she confirms;
  replace Ayla's squat with arm abduction (the reason is required; the old one closes); Change and Stop on
  Kemal (he sees "Stopped" with the note); messages both ways with the unread counts; edit an exercise page and see
  it on the patient's page; Ece's unvalidated arm abduction recorded with the video off ("Video not shared…" on
  the physiotherapist side); Reset.
- All 11 items in the other chat's "What works end to end" list.
- No horizontal page scroll at 390 px (24 routes: every patient screen, all five recording steps, the Sent
  screen, and every physiotherapist page and tab) or at 1280 px (19 routes, and the screenshot run). The only
  thing wider than the phone is the physiotherapist's patient tab strip, which scrolls sideways on its own, on
  purpose. I also looked at the review and replace pages at 390 px.
- No console errors after a fresh load.
- `node --check` on every module; pytest 82 passed, 1 skipped; the protected-paths diff is empty.

## What I could not check

- Real phones, Safari/iOS and Firefox. Only Chrome (the pane and headless) was used.
- Accessibility (screen readers, keyboard order, ARIA), as the brief said not to do it yet. Readability
  contrast is checked; nothing else is.
- Driven by script in the page (filling the real forms and clicking the real buttons, `confirm` stubbed), not by
  hand: Change, Stop, Reset, review feedback, messages both ways, the exercise-page edit and Ece's recording.
  Clicked through by hand: Ayla's recording and its back/forward and validation, the flag with "stop", assign to
  Zeynep and her "Got it", Replace, and switching roles and languages.
- Seen, not chased: after Change (Kemal, leg abduction 2 × 10 → 2 × 8, starting tomorrow) and then Stop on the new
  assignment, the patient's card says "Before: … 2 × 10". The stored data is right; the wording comes from
  `store.js`/`patient.js` logic I did not change. Worth a look if Change-then-Stop matters.
- The system font stack looks different on each OS. The screenshots show Segoe UI on Windows.
- How a real older patient reads it. The "largest text and largest button" test is my own walk-through.

## Decisions for you to confirm

1. **Merging Program and Egzersiz into one "Egzersizler" tab** (four tabs instead of five), and renaming
   "Geri bildirim" to "Sonuçlar".
2. **Five recording steps.** One question per screen, at the cost of more taps.
3. **The tiered attention sort** (flag, then pain ≥ 6, then unread, then score) and the three groups. In
   particular whether high pain should come before unread messages (the old note had them the other way round).
4. **Orange only for the danger flag.** High pain is dark blue, not orange. If you want high pain orange too,
   that is a one-line change, but orange would then no longer mean one thing.
5. **Cyan button only on dark blue.** On the light background the main button is dark blue with white text.
6. **Patient picker and Reset behind the simulation tag** rather than always on screen.
7. **System fonts instead of Host Grotesk.** Nothing to load, and fine for Turkish. It looks a little different
   on Apple and Android.
8. **Light only, no dark mode.**
