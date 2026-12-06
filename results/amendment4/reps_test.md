# Amendment 4, item 5: streaming rep counter with a relative threshold (test persons), EXPLORATORY

Candidate: D = max(floor, 0.3 x median height of the reps counted so far); floor = the frozen stream_min_depth. frozen = the demo counter (E2-stream "smoothed", min_depth (b)); its numbers reproduce results/e2_stream.json (asserted). One set = one video; window = 1 s before the first to 1 s after the last annotated rep. 95% CI: paired person bootstrap, 2,000 resamples, seed 0.

## Mean over the 6 exercises

| input | sets, persons | count MAE frozen | candidate | difference [95% CI] | full-video MAE frozen | candidate | difference [95% CI] | sets improved / worse / same |
|---|---|---|---|---|---|---|---|---|
| demo camera per exercise (primary) | 38, 7 | 1.95 | 1.34 | -0.61 [-1.02, -0.25] | 2.21 | 1.55 | -0.66 [-1.10, -0.28] | 6 / 0 / 32 |
| MediaPipe 2D cam17 | 38, 7 | 2.79 | 2.23 | -0.56 [-0.90, -0.24] | 3.08 | 2.47 | -0.62 [-1.00, -0.27] | 5 / 1 / 32 |
| MediaPipe 2D cam18 | 38, 7 | 2.61 | 2.65 | +0.04 [-0.06, +0.14] | 2.71 | 2.75 | +0.04 [-0.06, +0.14] | 2 / 3 / 33 |

## Per exercise

| input | exercise | floor (deg) | sets | count MAE frozen -> candidate | signed error | exact | within 1 | full-video MAE | IoU | sets improved / worse / same |
|---|---|---|---|---|---|---|---|---|---|---|
| mp_c17 (demo camera) | Ex1 arm abduction | 10 | 6 | 4.67 -> 1.17 | +4.67 -> +1.17 | 0.00 -> 0.17 | 0.17 -> 0.83 | 5.17 -> 1.33 | 0.56 -> 0.62 | 5 / 0 / 1 |
| mp_c17 (demo camera) | Ex2 arm VW | 50 | 6 | 1.17 -> 1.17 | +1.17 -> +1.17 | 0.33 -> 0.33 | 0.67 -> 0.67 | 2.17 -> 2.17 | 0.34 -> 0.34 | 0 / 0 / 6 |
| mp_c17 (demo camera) | Ex3 push-up | 50 | 6 | 2.00 -> 2.00 | -1.00 -> -1.00 | 0.33 -> 0.33 | 0.50 -> 0.50 | 2.00 -> 2.00 | 0.56 -> 0.56 | 0 / 0 / 6 |
| mp_c17 (demo camera) | Ex4 leg abduction | 15 | 7 | 3.00 -> 3.00 | -2.14 -> -2.14 | 0.43 -> 0.43 | 0.43 -> 0.43 | 2.57 -> 2.57 | 0.35 -> 0.35 | 0 / 0 / 7 |
| mp_c17 | Ex5 lunge | 15 | 7 | 4.43 -> 4.57 | -2.71 -> -2.86 | 0.14 -> 0.14 | 0.29 -> 0.29 | 4.43 -> 4.57 | 0.42 -> 0.42 | 0 / 1 / 6 |
| mp_c17 | Ex6 squat | 15 | 6 | 1.50 -> 1.50 | -1.50 -> -1.50 | 0.67 -> 0.67 | 0.67 -> 0.67 | 2.17 -> 2.17 | 0.50 -> 0.51 | 0 / 0 / 6 |
| mp_c18 | Ex1 arm abduction | 15 | 6 | 5.33 -> 6.17 | -1.00 -> -1.83 | 0.17 -> 0.17 | 0.17 -> 0.17 | 4.50 -> 5.33 | 0.41 -> 0.42 | 0 / 3 / 3 |
| mp_c18 | Ex2 arm VW | 50 | 6 | 2.83 -> 2.83 | +2.83 -> +2.83 | 0.17 -> 0.17 | 0.17 -> 0.17 | 4.67 -> 4.67 | 0.34 -> 0.34 | 0 / 0 / 6 |
| mp_c18 | Ex3 push-up | 30 | 6 | 1.50 -> 1.50 | -1.17 -> -1.17 | 0.50 -> 0.50 | 0.67 -> 0.67 | 1.00 -> 1.00 | 0.56 -> 0.56 | 0 / 0 / 6 |
| mp_c18 | Ex4 leg abduction | 10 | 7 | 5.14 -> 4.71 | +0.29 -> -0.14 | 0.00 -> 0.00 | 0.29 -> 0.29 | 4.71 -> 4.29 | 0.32 -> 0.32 | 1 / 0 / 6 |
| mp_c18 (demo camera) | Ex5 lunge | 25 | 7 | 0.86 -> 0.71 | +0.29 -> +0.14 | 0.29 -> 0.43 | 0.86 -> 0.86 | 0.71 -> 0.57 | 0.61 -> 0.61 | 1 / 0 / 6 |
| mp_c18 (demo camera) | Ex6 squat | 20 | 6 | 0.00 -> 0.00 | +0.00 -> +0.00 | 1.00 -> 1.00 | 1.00 -> 1.00 | 0.67 -> 0.67 | 0.60 -> 0.61 | 0 / 0 / 6 |
