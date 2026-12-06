# Static demo page (MediaPipe JS) + README + Devpost write-up

Blocked by: 07,08

Demo works in first 60 s, no install.

## Comments
- 2026-12-06 (audit): JS↔Python parity on PM_105 cam18 landmarks: signals max diff 8.8e-10, rule scores 2.9e-10, counts and rep frames identical (results/js_parity.json). Sample clip processed frame by frame, 11/11 reps; second run in same page differed by 0.01 in three scores. No rep flagged at squat threshold 0.559 (scores ~0.29–0.54). Added working-side selector, per-exercise camera placement (from rule definitions, not evaluated), calibration note (camera 18 only).
- 2026-12-06 (second audit, prereg Amendment 3): demo thresholds now per exercise from the camera matching the recommended view (cam17: arm abduction, arm VW, leg abduction, push-up; cam18: lunge, squat), chosen from camera geometry but after results were known. Arm abduction no longer validated (cam17 0.60 [0.46, 0.71]) -> no feedback; push-up validated on cam17 (1.00 [1.00, 1.00], degenerate CI from 5 persons; spec 0.52). Rule panel shows source badge and source camera. Visibility gate not evaluated. Browser checks (11/11 reps) predate this change.
