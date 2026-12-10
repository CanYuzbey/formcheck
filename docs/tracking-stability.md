# Tracking stability: what we tested and what to ship

Branch `vision-stability`, December 2026. The rules and thresholds stay frozen. Anything below that changes the landmarks the rules see would need re-validation (or a pre-registration amendment) before it ships.

## Short answer

1. **Jiggle: fixed for display only (shipped in `demo/index.html`).**
   - A One Euro filter is applied to the drawn skeleton, the HUD and the displayed angles.
   - Rep counting and the rules still use the raw signal, so no validated number moves.
   - On REHAB24-6 landmarks it removes about 75% of frame-to-frame shiver.
   - The peak angle moves by 0.4° (median; p90 1.7°), and there is no measurable lag at 30 fps.
   - `?smooth=0` turns it off.
2. **Locking onto the background is a second person, not the room.**
   - In MobiPhysio's occlusion clips a passer-by walks in front of a patient lying on a bench. The skeleton jumps onto the passer-by for up to about 1 s, 3–5 times per clip (example: `runs/occl.jpg`).
   - No model setting we tested prevents it.
3. **Model settings don't buy anything worth re-validating.**
   - Presence threshold 0.7/0.8 and the heavy model leave angle error, rep counts and rule AUROC essentially unchanged.
   - Heavy costs about 4× the time per frame.
   - Detecting on every frame (IMAGE mode) is clearly worse.
4. **Camera angle matters far more than the model.**
   - Squats filmed from the front miss most reps.
   - Squats filmed at 45° or more count almost perfectly.
   - This goes into the recording protocol below.

## What was tested

### Variants

All variants use MediaPipe Pose Landmarker (tasks-vision 1.3.0) in the full model unless noted.

| name | change from production |
|---|---|
| base | none (VIDEO mode, thresholds 0.5/0.5/0.5); identical to the published cache |
| pres07 | presence threshold 0.7 |
| pres08 | presence 0.8, detection 0.7 |
| image | IMAGE mode, detector on every frame |
| heavy | heavy model |
| guard | causal plausibility check: reject a frame if trunk length is outside 0.6–1.6× its running median or a core joint jumps > 0.5 trunk; rebuild the tracker after 10 rejected frames |
| base_euro | base plus the display One Euro filter (display only) |

### Datasets

| dataset | licence | used for |
|---|---|---|
| REHAB24-6 (130 videos, mocap) | CC BY-NC | angle error, rep counts, rule AUROC; same splits as the published eval |
| REHAB26-ViewAngles, squat (5 people × 3 cams, people rotate 0–90°) | CC BY-NC | counting and rule performance by viewing angle |
| MobiPhysio, 48 phone clips (E01 standing arm, E08 lying on bench; framing, jitter and occlusion variations) | CC0 | jitter, jumps, lock-on on real phone video |

Both CC BY-NC sets are fine for internal evaluation. The licence question for a commercial product is still the lawyer flag from `vision-model-research.md`.

## Results

### 1. Accuracy on REHAB24-6 (does a setting change what the rules see?)

| variant | E1 angle MAE / median / p90 (°) | E2 count MAE c17 / c18 | E3 mean AUROC c17 / c18 | squat AUROC c18 | leg-abd AUROC c17 |
|---|---|---|---|---|---|
| base (published) | 8.4 / 4.8 / 15.7 | 2.79 / 2.61 | 0.686 / 0.689 | 0.80 | 0.84 |
| pres08 | 8.4 / 4.8 / 15.7 | 2.34 / 2.49 | 0.687 / 0.689 | 0.80 | 0.84 |
| pres07 | 8.4 / 4.8 / 15.7 | 2.79 / 2.61 | 0.686 / 0.689 | 0.80 | 0.84 |

Frozen-rule flags vs base, on each exercise's source camera (`scripts/frozen_flags.py`):

| exercise (validated?) | pres08 flips | sens / spec base → pres08 | pres07 flips |
|---|---|---|---|
| Squat (yes) | 3 / 191 reps (1.6%) | 0.45 / 0.87 → 0.45 / 0.86 | 0 |
| Leg abduction (yes) | 2 / 210 (1.0%) | 0.57 / 0.90 → 0.57 / 0.90 | 0 |

pres07 is identical to base on every metric (it only changes about 5% of frames, by a few pixels). pres08 slightly improves overall counting, mostly on non-validated exercises; leg abduction gets slightly worse (signed error −2.14 → −2.43). Not worth a re-validation on its own.

Heavy was run on the pilot subset and on REHAB26/MobiPhysio only. The full 130-video run was dropped because it costs about 180 ms/frame vs 45 ms and showed no gain anywhere else.

### 2. Viewing angle (REHAB26, squat, all 5 people)

`scripts/rehab26_views.py`; counting uses the production squat stream settings. The rule is the frozen knee-over-ankle check at 0.559.

| view | sets | count MAE | exact-count sets | rule AUROC | sens / spec |
|---|---|---|---|---|---|
| front 0–15° | 45 | 5.78 (undercounts) | 22% | 0.66 | 0.00 / 1.00 |
| 20–40° | 50 | 0.58 | 74% | 0.76 | 0.17 / 1.00 |
| 45–65° | 40 | 0.05 | 95% | 0.78 | 0.40 / 1.00 |
| side 70–90° | 30 | 0.03 | 97% | 0.79 | 0.48 / 0.99 |

- pres07, pres08 and heavy give the same numbers to within 0.1 rep and 0.01 AUROC.
- From the front the knee angle barely changes in 2D, so reps fall below the depth gate and the knee-over-ankle rule cannot see forward travel.
- This is geometry; a better pose model won't fix it.

### 3. Phone video (MobiPhysio, 48 clips)

Means over clips:

| variant | detected | jitter (% trunk) | jumps | drift off patient | ms / frame |
|---|---|---|---|---|---|
| base | 99.8% | 0.38 | 1.17% | 0.65% | ~48 |
| guard | 98.1% | 0.375 | 0.59% | 0.22% | ~62 |
| heavy | 99.8% | 0.35 | similar to base | 1.02% | ~184 |
| image | — | 0.96 | 3.1% | worst | — |
| pres07 / pres08 | ≈ base | ≈ base | ≈ base | ≈ base | ≈ base |

- Jitter is driven by how steady the phone is, not by the model: base jitter is 1.1 on hand-held "high jitter" clips vs 0.09–0.19 on stable framing.
- Occlusion clips (a second person walks past), off-patient drift:
  - base 2.5% of frames;
  - guard 1.1%;
  - heavy 3.8%;
  - pres08 3.1%.
- Episodes per clip:
  - base: 3–5, longest 0.7–1.1 s;
  - guard: 1–5, longest 0.1–0.7 s.
- The guard shortens lock-on but does not prevent it.
- On REHAB24-6 lab video the guard rejected 14% of frames, because 2D trunk length legitimately changes when people bend. It would need per-exercise limits before it could be used.

Synthetic absence clips (`scripts/make_dropout_clips.py`, person inpainted out) never produced a lock-on with any variant, so they don't separate the settings.

## Recommendation

- **Ship:** the display smoothing (done).
- **Don't ship:** presence, heavy, image or guard as pipeline changes. None improves the validated numbers, and all would need re-validation.
- **Product mitigation for lock-on (follow-up, not built):**
  - Pause counting and show "Only the patient should be in view" when the hip centre jumps by more than about 1 trunk length from its recent position.
  - Resume once it is back.
  - This only gates counting; it doesn't change the landmarks the rules see. It should still be checked against the E2 numbers before shipping.
- **Recording protocol** (below), which addresses the two biggest error sources we measured.

## Recording protocol for our own phone clips

1. **Angle:** film squats and lunges from the side or at least 45° to the side. Front-on squats lose about 6 of 10 reps. Arm exercises: front is fine.
2. **Only the patient in frame:** nobody walking behind or in front during the set, including the person filming. A second person is the one cause of lock-on we reproduced.
3. **Steady phone:** a tripod or propped phone. Hand-held shake raises landmark jitter about 6×.
4. **Whole body in frame,** with some margin at the head and feet; portrait is fine.
5. **Light:** the patient lit from the front, no window behind them.
6. **Manifest:** one CSV row per clip, so the clips can go through `scripts/track_metrics.py` and the rep evaluation:

```
clip,exercise,view_deg,phone_steady,others_in_frame,reps,notes
p01_squat_side.mp4,squat,90,yes,no,10,
p01_squat_front.mp4,squat,0,yes,no,10,
```

## How to reproduce

All scripts are in `scripts/`; outputs go to `runs/` (git-ignored). Use the worktree's `.venv`.

```
python scripts/track_variants.py run VIDEO_DIR runs/X --variants base pres07 pres08 heavy guard image --workers 3
python scripts/track_variants.py derive runs/X          # base_euro
python scripts/track_metrics.py runs/X --group-by "_(V\w+)_" --csv runs/X.csv
python scripts/eval_variants.py runs/lm24 pres07 pres08  # REHAB24-6 E1/E2/E3
python scripts/frozen_flags.py mp_full pres07 pres08
python scripts/rehab26_views.py runs/r26 base pres07 pres08 heavy
```

Also fixed in passing: a syntax error in `eval/e2_stream.py` (an unescaped apostrophe, already on main). The published E2 numbers reproduce exactly after the fix.
