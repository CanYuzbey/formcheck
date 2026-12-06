# Repetition segmentation from primary angle signal

Blocked by: 01

Smoothing + peak/valley detection; returns (start,end) per rep; tests on synthetic sinusoids.

## Comments
- 2026-12-06 (audit): offline counter on test persons, window [full video] count MAE: mocap 3D 1.62 [2.01], MediaPipe c17 2.59 [2.85], c18 2.99 [3.21]. Window derived from annotations (optimistic). Demo streaming counter (src/formcheck/stream_reps.py): raw 8.68 on mp_c18 → 2.61 [2.71] with 0.3 s causal smoothing + 1 s min period (added after seeing test numbers, prereg Amendment 2); IoU 0.47 vs 0.57 offline. results/e2_stream.md.
