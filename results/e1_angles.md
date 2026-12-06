# E1: MediaPipe 2D angle error vs mocap 2D projection (degrees)

Frames inside annotated reps, all persons. mae_vis_ok = MAE on frames where all landmarks of the angle have visibility >= 0.5. view_c17 is the cam17 orientation label from Segmentation.csv (for cam 18 it labels the session, not cam 18 itself).

## Overall

| n_frames | detected | lowvis | mae | median | p90 | mae_vis_ok |
|---|---|---|---|---|---|---|
| 2282490 | 1.0 | 0.146 | 8.4 | 4.8 | 15.7 | 6.9 |

## by_camera

| cam | n_frames | detected | lowvis | mae | median | p90 | mae_vis_ok |
|---|---|---|---|---|---|---|---|
| 17 | 1141245 | 1.0 | 0.086 | 7.0 | 4.4 | 14.3 | 6.3 |
| 18 | 1141245 | 1.0 | 0.206 | 9.8 | 5.1 | 17.6 | 7.6 |

## by_angle

| angle_type | cam | n_frames | detected | lowvis | mae | median | p90 | mae_vis_ok |
|---|---|---|---|---|---|---|---|---|
| elbow | 17 | 253610 | 1.0 | 0.158 | 10.7 | 6.5 | 21.0 | 9.3 |
| elbow | 18 | 253610 | 1.0 | 0.266 | 16.4 | 8.2 | 36.0 | 12.6 |
| hip | 17 | 253610 | 1.0 | 0.039 | 4.3 | 3.5 | 8.2 | 4.2 |
| hip | 18 | 253610 | 1.0 | 0.198 | 4.9 | 3.5 | 9.4 | 5.2 |
| knee | 17 | 253610 | 1.0 | 0.042 | 6.5 | 3.9 | 13.8 | 6.3 |
| knee | 18 | 253610 | 1.0 | 0.198 | 6.9 | 5.5 | 13.1 | 6.3 |
| shoulder | 17 | 253610 | 1.0 | 0.149 | 9.0 | 7.0 | 17.2 | 8.2 |
| shoulder | 18 | 253610 | 1.0 | 0.262 | 14.5 | 7.0 | 27.1 | 9.9 |
| trunk_lean | 17 | 126805 | 1.0 | 0.0 | 2.1 | 1.4 | 5.3 | 2.1 |
| trunk_lean | 18 | 126805 | 1.0 | 0.0 | 3.0 | 2.3 | 6.5 | 3.0 |

## by_exercise_camera

| exercise | cam | n_frames | detected | lowvis | mae | median | p90 | mae_vis_ok |
|---|---|---|---|---|---|---|---|---|
| Ex1 arm abduction | 17 | 246978 | 1.0 | 0.103 | 5.9 | 4.1 | 12.1 | 5.5 |
| Ex1 arm abduction | 18 | 246978 | 1.0 | 0.228 | 9.3 | 5.0 | 13.5 | 6.1 |
| Ex2 arm VW | 17 | 302769 | 1.0 | 0.007 | 5.4 | 3.5 | 11.5 | 5.3 |
| Ex2 arm VW | 18 | 302769 | 1.0 | 0.246 | 12.7 | 4.8 | 23.8 | 8.2 |
| Ex3 push-up | 17 | 97632 | 1.0 | 0.416 | 10.4 | 6.6 | 22.7 | 8.7 |
| Ex3 push-up | 18 | 97632 | 1.0 | 0.009 | 7.7 | 5.0 | 16.0 | 7.4 |
| Ex4 leg abduction | 17 | 164952 | 1.0 | 0.094 | 6.9 | 4.8 | 14.5 | 5.8 |
| Ex4 leg abduction | 18 | 164952 | 1.0 | 0.254 | 7.7 | 5.3 | 16.5 | 6.8 |
| Ex5 lunge | 17 | 158454 | 1.0 | 0.057 | 8.0 | 4.8 | 14.5 | 7.2 |
| Ex5 lunge | 18 | 158454 | 1.0 | 0.146 | 9.6 | 5.5 | 20.6 | 8.2 |
| Ex6 squat | 17 | 170460 | 1.0 | 0.034 | 8.6 | 5.5 | 18.0 | 8.1 |
| Ex6 squat | 18 | 170460 | 1.0 | 0.223 | 8.9 | 5.7 | 18.1 | 9.0 |

## by_view

| cam | view_c17 | n_frames | detected | lowvis | mae | median | p90 | mae_vis_ok |
|---|---|---|---|---|---|---|---|---|
| 17 | front | 879336 | 1.0 | 0.044 | 6.5 | 4.1 | 13.5 | 6.1 |
| 17 | half-profile | 164277 | 1.0 | 0.116 | 7.6 | 5.2 | 14.8 | 6.8 |
| 17 | profile | 97632 | 1.0 | 0.416 | 10.4 | 6.6 | 22.7 | 8.7 |
| 18 | front | 879336 | 1.0 | 0.254 | 10.7 | 5.3 | 19.7 | 8.2 |
| 18 | half-profile | 164277 | 1.0 | 0.063 | 6.2 | 4.4 | 10.9 | 5.3 |
| 18 | profile | 97632 | 1.0 | 0.009 | 7.7 | 5.0 | 16.0 | 7.4 |

## by_lights

| cam | lights | n_frames | detected | lowvis | mae | median | p90 | mae_vis_ok |
|---|---|---|---|---|---|---|---|---|
| 17 | 0 | 362277 | 1.0 | 0.078 | 7.0 | 4.3 | 14.2 | 6.3 |
| 17 | 1 | 778968 | 1.0 | 0.09 | 7.0 | 4.4 | 14.4 | 6.3 |
| 18 | 0 | 362277 | 1.0 | 0.234 | 11.0 | 5.2 | 18.4 | 8.1 |
| 18 | 1 | 778968 | 1.0 | 0.192 | 9.2 | 5.1 | 17.4 | 7.4 |

## by_extra_person

| cam | extra_person | n_frames | detected | lowvis | mae | median | p90 | mae_vis_ok |
|---|---|---|---|---|---|---|---|---|
| 17 | 0 | 636417 | 1.0 | 0.09 | 6.8 | 4.3 | 14.0 | 6.3 |
| 17 | 1 | 504828 | 1.0 | 0.082 | 7.2 | 4.6 | 14.7 | 6.4 |
| 18 | 0 | 1132812 | 1.0 | 0.207 | 9.9 | 5.2 | 17.7 | 7.6 |
| 18 | 1 | 8433 | 1.0 | 0.0 | 3.9 | 3.0 | 8.5 | 3.9 |

## by_exercise_camera_view_lights

| exercise | cam | view_c17 | lights | n_frames | detected | lowvis | mae | median | p90 | mae_vis_ok |
|---|---|---|---|---|---|---|---|---|---|---|
| Ex1 arm abduction | 17 | front | 0 | 53847 | 1.0 | 0.0 | 4.2 | 3.1 | 9.9 | 4.2 |
| Ex1 arm abduction | 17 | front | 1 | 137052 | 1.0 | 0.097 | 5.7 | 3.7 | 11.3 | 5.3 |
| Ex1 arm abduction | 17 | half-profile | 0 | 45072 | 1.0 | 0.215 | 7.8 | 6.2 | 15.3 | 7.3 |
| Ex1 arm abduction | 17 | half-profile | 1 | 11007 | 1.0 | 0.22 | 9.2 | 6.4 | 14.9 | 8.8 |
| Ex1 arm abduction | 18 | front | 0 | 53847 | 1.0 | 0.444 | 13.3 | 5.7 | 24.5 | 8.8 |
| Ex1 arm abduction | 18 | front | 1 | 137052 | 1.0 | 0.234 | 9.5 | 4.6 | 13.9 | 5.7 |
| Ex1 arm abduction | 18 | half-profile | 0 | 45072 | 1.0 | 0.005 | 5.5 | 5.2 | 10.4 | 5.5 |
| Ex1 arm abduction | 18 | half-profile | 1 | 11007 | 1.0 | 0.0 | 4.1 | 3.5 | 8.5 | 4.1 |
| Ex2 arm VW | 17 | front | 0 | 83781 | 1.0 | 0.0 | 4.1 | 2.6 | 9.3 | 4.1 |
| Ex2 arm VW | 17 | front | 1 | 155052 | 1.0 | 0.01 | 5.6 | 3.8 | 11.7 | 5.5 |
| Ex2 arm VW | 17 | half-profile | 0 | 32256 | 1.0 | 0.007 | 8.4 | 5.8 | 15.2 | 8.3 |
| Ex2 arm VW | 17 | half-profile | 1 | 31680 | 1.0 | 0.009 | 4.6 | 3.1 | 9.6 | 4.4 |
| Ex2 arm VW | 18 | front | 0 | 83781 | 1.0 | 0.369 | 18.3 | 5.4 | 60.3 | 11.9 |
| Ex2 arm VW | 18 | front | 1 | 155052 | 1.0 | 0.239 | 11.8 | 4.9 | 21.3 | 8.0 |
| Ex2 arm VW | 18 | half-profile | 0 | 32256 | 1.0 | 0.0 | 4.9 | 4.0 | 10.1 | 4.9 |
| Ex2 arm VW | 18 | half-profile | 1 | 31680 | 1.0 | 0.205 | 9.9 | 4.1 | 15.4 | 5.9 |
| Ex3 push-up | 17 | profile | 0 | 23445 | 1.0 | 0.444 | 11.0 | 6.8 | 24.9 | 9.2 |
| Ex3 push-up | 17 | profile | 1 | 74187 | 1.0 | 0.408 | 10.2 | 6.5 | 22.0 | 8.5 |
| Ex3 push-up | 18 | profile | 0 | 23445 | 1.0 | 0.004 | 6.8 | 4.6 | 15.0 | 6.8 |
| Ex3 push-up | 18 | profile | 1 | 74187 | 1.0 | 0.01 | 8.0 | 5.1 | 16.2 | 7.6 |
| Ex4 leg abduction | 17 | front | 0 | 47952 | 1.0 | 0.042 | 5.4 | 4.0 | 11.7 | 5.3 |
| Ex4 leg abduction | 17 | front | 1 | 93087 | 1.0 | 0.092 | 6.9 | 4.7 | 14.8 | 5.6 |
| Ex4 leg abduction | 17 | half-profile | 0 | 15696 | 1.0 | 0.196 | 10.1 | 6.8 | 20.2 | 7.2 |
| Ex4 leg abduction | 17 | half-profile | 1 | 8217 | 1.0 | 0.222 | 9.7 | 7.8 | 18.8 | 9.6 |
| Ex4 leg abduction | 18 | front | 0 | 47952 | 1.0 | 0.358 | 7.6 | 5.4 | 15.7 | 6.3 |
| Ex4 leg abduction | 18 | front | 1 | 93087 | 1.0 | 0.257 | 8.5 | 5.8 | 18.4 | 7.8 |
| Ex4 leg abduction | 18 | half-profile | 0 | 15696 | 1.0 | 0.02 | 4.6 | 3.5 | 11.1 | 4.4 |
| Ex4 leg abduction | 18 | half-profile | 1 | 8217 | 1.0 | 0.064 | 4.8 | 4.7 | 8.6 | 4.6 |
| Ex5 lunge | 17 | front | 0 | 17271 | 1.0 | 0.083 | 11.3 | 6.1 | 31.3 | 10.2 |
| Ex5 lunge | 17 | front | 1 | 120834 | 1.0 | 0.051 | 7.7 | 4.8 | 14.1 | 7.2 |
| Ex5 lunge | 17 | half-profile | 1 | 20349 | 1.0 | 0.077 | 6.7 | 3.9 | 11.3 | 5.2 |
| Ex5 lunge | 18 | front | 0 | 17271 | 1.0 | 0.114 | 17.4 | 7.5 | 48.3 | 12.7 |
| Ex5 lunge | 18 | front | 1 | 120834 | 1.0 | 0.153 | 8.8 | 5.3 | 19.7 | 7.8 |
| Ex5 lunge | 18 | half-profile | 1 | 20349 | 1.0 | 0.136 | 7.3 | 4.8 | 14.7 | 6.7 |
| Ex6 squat | 17 | front | 0 | 42957 | 1.0 | 0.037 | 10.9 | 6.7 | 20.6 | 9.8 |
| Ex6 squat | 17 | front | 1 | 127503 | 1.0 | 0.032 | 7.9 | 5.2 | 17.2 | 7.6 |
| Ex6 squat | 18 | front | 0 | 42957 | 1.0 | 0.24 | 10.4 | 5.7 | 20.0 | 10.3 |
| Ex6 squat | 18 | front | 1 | 127503 | 1.0 | 0.217 | 8.4 | 5.7 | 17.5 | 8.6 |
