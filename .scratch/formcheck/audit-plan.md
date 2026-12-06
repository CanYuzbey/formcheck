# Audit work plan (2026-12-06 evening, deadline 2026-12-07 08:00 TR)

Source: self-audit of all project decisions (findings 1-13). Every workstream owns a disjoint set of files so they
can run in parallel. Nobody commits; the coordinator reviews, integrates, re-runs `eval/run_all.py`, commits, pushes.

## Shared rules for every workstream
- Repo: `C:\Users\xxx\Desktop\medSU\formcheck` (Windows 11; Git Bash or PowerShell). Python: `.venv/Scripts/python`.
- Data: `export REHAB_ROOT=C:/Users/xxx/Desktop/medSU/data/rehab24-6`. MediaPipe landmarks cached in
  `results/cache/mp_full/*.npz` (130 files). Per-rep feature tables: `results/cache/features_<input>.pkl`
  (inputs: `mocap_3d` → label `mocap3d`, `mocap2d_c17`, `mocap2d_c18`, `mp_c17`, `mp_c18`, `mpworld_c17`, `mpworld_c18`).
- Protocol: `docs/prereg.md`. Dev persons 1-3, test persons 4-10. Never change rules (`src/formcheck/rules.py`),
  thresholds or parameters after looking at test persons. New analyses not in the prereg are labelled exploratory.
- Never write a number you did not measure. Report numbers exactly as the scripts printed them.
- Edit only the files your workstream owns. If you find a bug elsewhere, report it; do not fix it.
- Write JSON/Markdown with `encoding='utf-8'`. Repo content is English.
- `pytest -q` must pass at the end.

## A. Statistics (findings 1, 5, 6)
Owns: `eval/e3_fisher.py`, `eval/e3_paired.py`, `tests/test_stats_eval.py`, `results/e3_fisher.{json,md}`, `results/e3_paired.{json,md}`.
1. **Fisher (pre-registered, missing).** For each input (mocap3d, mocap2d_c17, mocap2d_c18, mp_c17, mp_c18) and exercise:
   deployed threshold exactly as `eval/e3_correctness.py` (literature value if `kind=='literature'`, else Youden on dev
   persons of that input). On test persons build the 2×2 table violation (score > threshold) × incorrect; two-sided
   `scipy.stats.fisher_exact`; report counts, violation rate in incorrect vs correct reps, odds ratio, p, Holm-adjusted
   p across the 6 exercises of that input, and `supported = p < 0.05 and rate_incorrect > rate_correct` (prereg rule).
   Reps are clustered in persons, which Fisher ignores: also report a Cochran–Mantel–Haenszel test stratified by person
   (implement with numpy/scipy; label it a sensitivity analysis).
2. **Paired comparison (exploratory).** Person-bootstrap (2,000, seed 0) of the difference in within-person AUROC of the
   rule score between inputs on the same reps: mp_c17 − mocap2d_c17, mp_c18 − mocap2d_c18, mocap2d_c17 − mocap3d,
   mocap2d_c18 − mocap3d; per exercise and for the mean of 6. Resample persons once per replicate and use the same
   persons for both inputs. First verify that rows of the two pkl files correspond (match on video, start, end).
3. Tests on synthetic data for both scripts (known 2×2 → known p; identical inputs → difference 0).
Done = both scripts run, outputs written, tests pass, short report of the measured numbers.

## B. Streaming rep counter and JS parity (findings 2, 10)
Owns: `src/formcheck/stream_reps.py`, `eval/e2_stream.py`, `tests/test_stream_reps.py`, `scripts/js_parity.mjs`,
`tests/test_js_parity.py`, `results/e2_stream.{json,md}`, `results/js_parity.json`.
1. Port the demo's streaming counter (`newState`, `step` in `demo/index.html`) to Python **line by line**, same semantics
   (non-finite frames skipped without state change; valley/peak logic; frames kept from valley). API:
   `stream_reps(signal, direction, min_depth) -> [(start_frame, end_frame)]`. Unit tests.
2. `eval/e2_stream.py`: E2 protocol of `eval/e2_reps.py` (import its `counting_signal`, `signals`, `match`, `GRID`) for
   inputs 3d, mp_c17, mp_c18, with (a) the min_depth the demo actually uses (`results/e2_reps.json`, key
   `min_depth_dev`) and (b) its own dev-selected min_depth. Report window and full-video counts, IoU, as e2_reps does.
   The raw per-frame signal at 30 fps, no smoothing (as in the browser). Note that frame drops in the browser are not modelled.
3. **JS parity.** With Node (`C:/Program Files/nodejs/node`), load the functions `frameSignals`, `countSignal`,
   `ruleScore`, `newState`, `step` from `demo/index.html` (extract their source text; do not copy-paste them into a second
   file), feed them the MediaPipe landmarks of `results/cache/mp_full/PM_105-Camera18-30fps-transposed.npz` (pixel coords,
   visibility) for the squat, and compare per-frame signals, per-rep rule scores and rep counts with the Python
   implementation (`formcheck.features`, `formcheck.rules`, `stream_reps`). Write max absolute differences to
   `results/js_parity.json`; a pytest that skips when node is missing. Workstream C edits `demo/index.html` in parallel;
   it will not change those five functions' logic except that `countSignal`/`ruleScore` read the working side.
Done = counter ported and tested, E2-stream numbers, parity numbers.

## C. Demo correctness and honesty (findings 3, 4, 9, 11)
Owns: `demo/index.html`, `eval/export_demo_config.py`, `demo/config.json` (regenerated by the script).
1. Working-side selector (Sağ/Sol · Right/Left) shown for arm abduction, leg abduction, lunge; `curSide()` reads it;
   arm abduction's `countSignal`/`ruleScore` use the side instead of hard-coded `r` (default stays `r`, matching the
   dataset where every arm-abduction rep is the right arm). Do not change the counter (`newState`, `step`) or the angle
   geometry.
2. Camera placement guidance per exercise, from what each rule measures (not from results): squat and lunge
   (knee-over-ankle / knee angle are sagittal measures) and push-up → side view; leg abduction, arm abduction, arm VW →
   front view. Show it in Turkish + English when an exercise is selected and in camera mode. Put the texts in
   `export_demo_config.py` (`camera_tr`, `camera_en`).
3. State on the page that the sample clip is a favourable case (squat is one of the best-performing rules) and that the
   thresholds were calibrated on camera 18 of the lab dataset, not on a laptop/phone camera.
4. Regenerate `demo/config.json` (`python eval/export_demo_config.py`), check the page in a browser
   (`python -m http.server 8765 -d demo`) — sample clip still counts 11 reps; no console errors.
Done = page works, report what changed.

## D. Unit tests for untested modules (finding 12)
Owns: `tests/test_features.py`, `tests/test_rules.py`, `tests/test_e2_match.py`, `tests/test_mp.py`, `tests/test_features_mocap.py`.
Tests with hand-computed expected values: `features.frame_angles` (2D and 3D: knee/elbow angles, trunk lean,
knee_over_ankle horizontal component in 2D vs 3D, wrist_height sign in image coords), `rep_features`, `working_side`,
`eval/features_mocap.rename_sides`, each rule score in `rules.RULES` on synthetic feature dicts, `youden_threshold`,
`eval/e2_reps.match` (one-to-one, IoU), `mp.load_mp`/`mp_joints` with a temporary npz (world y flipped). Do not edit
non-test files; report suspected bugs with a failing test marked `xfail` and an explanation.

## E. Write-up and integration (findings 5, 6, 7, 8, 11, 13 + results of A and B) — runs after A-D
Owns: `README.md`, `docs/devpost.md`, `docs/prereg.md` (append Amendment 2 only), `docs/handoff/STATUS.md`,
`eval/run_all.py`, `.scratch/formcheck/issues/*`.
- Add A and B to `run_all.py` and to `results/SUMMARY.md`; rename the E1 "frames" column to "angle-frames".
- Wording: "MediaPipe adds no measurable drop on average; per exercise it goes both ways" (use A's paired CI);
  validation statement per camera ("3 rules on both cameras, arm abduction on camera 18 only"); GBM difference "likely
  library versions (not verified)"; E2 window derived from annotations = optimistic, give full-video numbers alongside;
  sample clip = favourable case; Fisher results; demo counter numbers from B; parity numbers.
- Amendment 2 in prereg: what was added after the first full run and why (Fisher run late, paired comparison
  exploratory, streaming counter evaluation, demo side selector / placement guidance).
