# Static demo page (MediaPipe JS) + README + Devpost write-up

Blocked by: 07,08

Demo works in first 60 s, no install.

## Comments
- 2026-12-06 (audit): JS↔Python parity on PM_105 cam18 landmarks: signals max diff 8.8e-10, rule scores 2.9e-10, counts and rep frames identical (results/js_parity.json). Sample clip processed frame by frame, 11/11 reps; second run in same page differed by 0.01 in three scores. No rep flagged at squat threshold 0.559 (scores ~0.29–0.54). Added working-side selector, per-exercise camera placement (from rule definitions, not evaluated), calibration note (camera 18 only).
