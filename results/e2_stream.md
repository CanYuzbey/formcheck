# E2-stream: demo streaming rep counter vs offline counter (test persons 4-10; exploratory)

Streaming = port of the browser counter; smoothed = current demo (0.3 s causal moving average, 1.0 s minimum period, fixed a priori), raw = earlier demo (no smoothing, no minimum period). Frame drops not modelled. min_depth (a) = offline counter's dev pick (results/e2_reps.json; for mp_c18 = what the demo uses), (b) = dev pick for the streaming counter. Window = 1 s before first to 1 s after last annotated rep (derived from annotations, optimistic); full video given alongside.

## 3d

| exercise | counter | min_depth | count MAE | exact | within 1 | full-video MAE | IoU |
|---|---|---|---|---|---|---|---|
| Ex1 arm abduction | offline (segment_reps) | 10 | 2.5 | 0.0 | 0.33 | 2.83 | 0.86 |
| Ex1 arm abduction | stream raw, min_depth (a) | 10 | 2.67 | 0.0 | 0.33 | 3.0 | 0.56 |
| Ex1 arm abduction | stream raw, min_depth (b) | 10 | 2.67 | 0.0 | 0.33 | 3.0 | 0.56 |
| Ex1 arm abduction | stream smoothed, min_depth (a) | 10 | 2.17 | 0.0 | 0.5 | 2.5 | 0.6 |
| Ex1 arm abduction | stream smoothed, min_depth (b) | 10 | 2.17 | 0.0 | 0.5 | 2.5 | 0.6 |
| Ex2 arm VW | offline (segment_reps) | 50 | 1.17 | 0.33 | 0.67 | 1.83 | 0.34 |
| Ex2 arm VW | stream raw, min_depth (a) | 50 | 1.17 | 0.33 | 0.67 | 1.83 | 0.38 |
| Ex2 arm VW | stream raw, min_depth (b) | 50 | 1.17 | 0.33 | 0.67 | 1.83 | 0.38 |
| Ex2 arm VW | stream smoothed, min_depth (a) | 50 | 1.17 | 0.33 | 0.67 | 1.83 | 0.35 |
| Ex2 arm VW | stream smoothed, min_depth (b) | 50 | 1.17 | 0.33 | 0.67 | 1.83 | 0.35 |
| Ex3 push-up | offline (segment_reps) | 50 | 0.17 | 0.83 | 1.0 | 0.17 | 0.81 |
| Ex3 push-up | stream raw, min_depth (a) | 50 | 0.17 | 0.83 | 1.0 | 0.0 | 0.69 |
| Ex3 push-up | stream raw, min_depth (b) | 50 | 0.17 | 0.83 | 1.0 | 0.0 | 0.69 |
| Ex3 push-up | stream smoothed, min_depth (a) | 50 | 0.17 | 0.83 | 1.0 | 0.17 | 0.73 |
| Ex3 push-up | stream smoothed, min_depth (b) | 50 | 0.17 | 0.83 | 1.0 | 0.17 | 0.73 |
| Ex4 leg abduction | offline (segment_reps) | 10 | 4.43 | 0.29 | 0.29 | 5.0 | 0.57 |
| Ex4 leg abduction | stream raw, min_depth (a) | 10 | 5.71 | 0.29 | 0.29 | 6.29 | 0.4 |
| Ex4 leg abduction | stream raw, min_depth (b) | 10 | 5.71 | 0.29 | 0.29 | 6.29 | 0.4 |
| Ex4 leg abduction | stream smoothed, min_depth (a) | 10 | 1.57 | 0.43 | 0.57 | 2.14 | 0.42 |
| Ex4 leg abduction | stream smoothed, min_depth (b) | 10 | 1.57 | 0.43 | 0.57 | 2.14 | 0.42 |
| Ex5 lunge | offline (segment_reps) | 30 | 1.43 | 0.29 | 0.57 | 1.57 | 0.73 |
| Ex5 lunge | stream raw, min_depth (a) | 30 | 1.71 | 0.29 | 0.57 | 1.86 | 0.6 |
| Ex5 lunge | stream raw, min_depth (b) | 30 | 1.71 | 0.29 | 0.57 | 1.86 | 0.6 |
| Ex5 lunge | stream smoothed, min_depth (a) | 30 | 1.0 | 0.29 | 0.71 | 1.0 | 0.63 |
| Ex5 lunge | stream smoothed, min_depth (b) | 30 | 1.0 | 0.29 | 0.71 | 1.0 | 0.63 |
| Ex6 squat | offline (segment_reps) | 30 | 0.0 | 1.0 | 1.0 | 0.67 | 0.76 |
| Ex6 squat | stream raw, min_depth (a) | 30 | 0.0 | 1.0 | 1.0 | 0.67 | 0.56 |
| Ex6 squat | stream raw, min_depth (b) | 30 | 0.0 | 1.0 | 1.0 | 0.67 | 0.56 |
| Ex6 squat | stream smoothed, min_depth (a) | 30 | 0.0 | 1.0 | 1.0 | 0.67 | 0.61 |
| Ex6 squat | stream smoothed, min_depth (b) | 30 | 0.0 | 1.0 | 1.0 | 0.67 | 0.61 |
| mean_over_exercises | offline (segment_reps) |  | 1.62 | 0.46 | 0.64 |  | 0.68 |
| mean_over_exercises | stream raw, min_depth (a) |  | 1.91 | 0.46 | 0.64 | 2.27 | 0.53 |
| mean_over_exercises | stream raw, min_depth (b) |  | 1.91 | 0.46 | 0.64 | 2.27 | 0.53 |
| mean_over_exercises | stream smoothed, min_depth (a) |  | 1.01 | 0.48 | 0.74 | 1.39 | 0.56 |
| mean_over_exercises | stream smoothed, min_depth (b) |  | 1.01 | 0.48 | 0.74 | 1.39 | 0.56 |

## mp_c17

| exercise | counter | min_depth | count MAE | exact | within 1 | full-video MAE | IoU |
|---|---|---|---|---|---|---|---|
| Ex1 arm abduction | offline (segment_reps) | 20 | 1.67 | 0.0 | 0.5 | 1.67 | 0.79 |
| Ex1 arm abduction | stream raw, min_depth (a) | 20 | 8.67 | 0.0 | 0.17 | 8.67 | 0.55 |
| Ex1 arm abduction | stream raw, min_depth (b) | 50 | 3.67 | 0.0 | 0.5 | 3.67 | 0.6 |
| Ex1 arm abduction | stream smoothed, min_depth (a) | 20 | 2.0 | 0.0 | 0.67 | 2.0 | 0.59 |
| Ex1 arm abduction | stream smoothed, min_depth (b) | 10 | 4.67 | 0.0 | 0.17 | 5.17 | 0.56 |
| Ex2 arm VW | offline (segment_reps) | 50 | 1.33 | 0.33 | 0.67 | 2.33 | 0.35 |
| Ex2 arm VW | stream raw, min_depth (a) | 50 | 2.17 | 0.33 | 0.5 | 3.17 | 0.38 |
| Ex2 arm VW | stream raw, min_depth (b) | 50 | 2.17 | 0.33 | 0.5 | 3.17 | 0.38 |
| Ex2 arm VW | stream smoothed, min_depth (a) | 50 | 1.17 | 0.33 | 0.67 | 2.17 | 0.34 |
| Ex2 arm VW | stream smoothed, min_depth (b) | 50 | 1.17 | 0.33 | 0.67 | 2.17 | 0.34 |
| Ex3 push-up | offline (segment_reps) | 50 | 2.17 | 0.33 | 0.33 | 2.17 | 0.6 |
| Ex3 push-up | stream raw, min_depth (a) | 50 | 3.67 | 0.33 | 0.33 | 3.67 | 0.53 |
| Ex3 push-up | stream raw, min_depth (b) | 50 | 3.67 | 0.33 | 0.33 | 3.67 | 0.53 |
| Ex3 push-up | stream smoothed, min_depth (a) | 50 | 2.0 | 0.33 | 0.5 | 2.0 | 0.56 |
| Ex3 push-up | stream smoothed, min_depth (b) | 50 | 2.0 | 0.33 | 0.5 | 2.0 | 0.56 |
| Ex4 leg abduction | offline (segment_reps) | 20 | 3.57 | 0.29 | 0.57 | 3.29 | 0.39 |
| Ex4 leg abduction | stream raw, min_depth (a) | 20 | 2.71 | 0.29 | 0.57 | 2.43 | 0.32 |
| Ex4 leg abduction | stream raw, min_depth (b) | 20 | 2.71 | 0.29 | 0.57 | 2.43 | 0.32 |
| Ex4 leg abduction | stream smoothed, min_depth (a) | 20 | 4.43 | 0.29 | 0.57 | 4.29 | 0.32 |
| Ex4 leg abduction | stream smoothed, min_depth (b) | 15 | 3.0 | 0.43 | 0.43 | 2.57 | 0.35 |
| Ex5 lunge | offline (segment_reps) | 15 | 5.14 | 0.14 | 0.29 | 5.14 | 0.54 |
| Ex5 lunge | stream raw, min_depth (a) | 15 | 10.57 | 0.14 | 0.29 | 10.57 | 0.38 |
| Ex5 lunge | stream raw, min_depth (b) | 20 | 8.14 | 0.29 | 0.43 | 8.29 | 0.39 |
| Ex5 lunge | stream smoothed, min_depth (a) | 15 | 4.43 | 0.14 | 0.29 | 4.43 | 0.42 |
| Ex5 lunge | stream smoothed, min_depth (b) | 15 | 4.43 | 0.14 | 0.29 | 4.43 | 0.42 |
| Ex6 squat | offline (segment_reps) | 15 | 1.67 | 0.5 | 0.67 | 2.5 | 0.64 |
| Ex6 squat | stream raw, min_depth (a) | 15 | 1.33 | 0.5 | 0.83 | 2.17 | 0.47 |
| Ex6 squat | stream raw, min_depth (b) | 20 | 2.83 | 0.67 | 0.67 | 3.5 | 0.43 |
| Ex6 squat | stream smoothed, min_depth (a) | 15 | 1.5 | 0.67 | 0.67 | 2.17 | 0.5 |
| Ex6 squat | stream smoothed, min_depth (b) | 15 | 1.5 | 0.67 | 0.67 | 2.17 | 0.5 |
| mean_over_exercises | offline (segment_reps) |  | 2.59 | 0.26 | 0.51 |  | 0.55 |
| mean_over_exercises | stream raw, min_depth (a) |  | 4.85 | 0.26 | 0.45 | 5.11 | 0.44 |
| mean_over_exercises | stream raw, min_depth (b) |  | 3.86 | 0.32 | 0.5 | 4.12 | 0.44 |
| mean_over_exercises | stream smoothed, min_depth (a) |  | 2.59 | 0.29 | 0.56 | 2.84 | 0.46 |
| mean_over_exercises | stream smoothed, min_depth (b) |  | 2.79 | 0.32 | 0.46 | 3.08 | 0.46 |

## mp_c18

| exercise | counter | min_depth | count MAE | exact | within 1 | full-video MAE | IoU |
|---|---|---|---|---|---|---|---|
| Ex1 arm abduction | offline (segment_reps) | 25 | 5.17 | 0.17 | 0.17 | 4.33 | 0.55 |
| Ex1 arm abduction | stream raw, min_depth (a) | 25 | 7.67 | 0.17 | 0.33 | 7.67 | 0.38 |
| Ex1 arm abduction | stream raw, min_depth (b) | 50 | 5.83 | 0.17 | 0.17 | 5.83 | 0.39 |
| Ex1 arm abduction | stream smoothed, min_depth (a) | 25 | 5.67 | 0.17 | 0.17 | 4.83 | 0.39 |
| Ex1 arm abduction | stream smoothed, min_depth (b) | 15 | 5.33 | 0.17 | 0.17 | 4.5 | 0.41 |
| Ex2 arm VW | offline (segment_reps) | 50 | 4.33 | 0.0 | 0.17 | 6.0 | 0.36 |
| Ex2 arm VW | stream raw, min_depth (a) | 50 | 21.33 | 0.0 | 0.0 | 25.33 | 0.36 |
| Ex2 arm VW | stream raw, min_depth (b) | 50 | 21.33 | 0.0 | 0.0 | 25.33 | 0.36 |
| Ex2 arm VW | stream smoothed, min_depth (a) | 50 | 2.83 | 0.17 | 0.17 | 4.67 | 0.34 |
| Ex2 arm VW | stream smoothed, min_depth (b) | 50 | 2.83 | 0.17 | 0.17 | 4.67 | 0.34 |
| Ex3 push-up | offline (segment_reps) | 40 | 1.83 | 0.5 | 0.67 | 1.5 | 0.6 |
| Ex3 push-up | stream raw, min_depth (a) | 40 | 2.0 | 0.33 | 0.67 | 1.83 | 0.52 |
| Ex3 push-up | stream raw, min_depth (b) | 50 | 2.83 | 0.33 | 0.33 | 2.17 | 0.45 |
| Ex3 push-up | stream smoothed, min_depth (a) | 40 | 2.0 | 0.5 | 0.5 | 1.33 | 0.54 |
| Ex3 push-up | stream smoothed, min_depth (b) | 30 | 1.5 | 0.5 | 0.67 | 1.0 | 0.56 |
| Ex4 leg abduction | offline (segment_reps) | 10 | 5.0 | 0.0 | 0.29 | 5.14 | 0.41 |
| Ex4 leg abduction | stream raw, min_depth (a) | 10 | 10.29 | 0.0 | 0.0 | 11.14 | 0.3 |
| Ex4 leg abduction | stream raw, min_depth (b) | 20 | 6.29 | 0.14 | 0.29 | 6.0 | 0.23 |
| Ex4 leg abduction | stream smoothed, min_depth (a) | 10 | 5.14 | 0.0 | 0.29 | 4.71 | 0.32 |
| Ex4 leg abduction | stream smoothed, min_depth (b) | 10 | 5.14 | 0.0 | 0.29 | 4.71 | 0.32 |
| Ex5 lunge | offline (segment_reps) | 30 | 1.29 | 0.29 | 0.57 | 1.29 | 0.73 |
| Ex5 lunge | stream raw, min_depth (a) | 30 | 10.29 | 0.14 | 0.29 | 11.14 | 0.55 |
| Ex5 lunge | stream raw, min_depth (b) | 50 | 4.57 | 0.14 | 0.29 | 4.57 | 0.45 |
| Ex5 lunge | stream smoothed, min_depth (a) | 30 | 0.86 | 0.29 | 0.86 | 0.86 | 0.61 |
| Ex5 lunge | stream smoothed, min_depth (b) | 25 | 0.86 | 0.29 | 0.86 | 0.71 | 0.61 |
| Ex6 squat | offline (segment_reps) | 20 | 0.33 | 0.83 | 0.83 | 1.0 | 0.76 |
| Ex6 squat | stream raw, min_depth (a) | 20 | 0.5 | 0.67 | 0.83 | 1.33 | 0.55 |
| Ex6 squat | stream raw, min_depth (b) | 25 | 0.17 | 0.83 | 1.0 | 0.83 | 0.56 |
| Ex6 squat | stream smoothed, min_depth (a) | 20 | 0.0 | 1.0 | 1.0 | 0.67 | 0.6 |
| Ex6 squat | stream smoothed, min_depth (b) | 20 | 0.0 | 1.0 | 1.0 | 0.67 | 0.6 |
| mean_over_exercises | offline (segment_reps) |  | 2.99 | 0.3 | 0.45 |  | 0.57 |
| mean_over_exercises | stream raw, min_depth (a) |  | 8.68 | 0.22 | 0.35 | 9.74 | 0.44 |
| mean_over_exercises | stream raw, min_depth (b) |  | 6.84 | 0.27 | 0.35 | 7.45 | 0.41 |
| mean_over_exercises | stream smoothed, min_depth (a) |  | 2.75 | 0.35 | 0.5 | 2.85 | 0.47 |
| mean_over_exercises | stream smoothed, min_depth (b) |  | 2.61 | 0.35 | 0.53 | 2.71 | 0.47 |

