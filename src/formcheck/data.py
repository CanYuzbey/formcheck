"""REHAB24-6 loader (30 fps joint files + Segmentation.csv)."""
import os
import numpy as np
import pandas as pd

ROOT = os.environ.get('REHAB_ROOT', os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'rehab24-6'))
DEV_PERSONS = (1, 2, 3)
TEST_PERSONS = (4, 5, 6, 7, 8, 9, 10)
EXERCISES = {1: 'arm abduction', 2: 'arm VW', 3: 'push-up', 4: 'leg abduction', 5: 'lunge', 6: 'squat'}

# REHAB24-6 26-joint skeleton (joints_names.txt) -> common names
REHAB = dict(pelvis=0, spine=1, chest=2, neck=3, head=4,
             l_shoulder=7, l_elbow=8, l_wrist=9, r_shoulder=12, r_elbow=13, r_wrist=14,
             l_hip=16, l_knee=17, l_ankle=18, l_toe=19, r_hip=21, r_knee=22, r_ankle=23, r_toe=24)
# MediaPipe 33 landmarks -> common names
MP = dict(nose=0, l_shoulder=11, r_shoulder=12, l_elbow=13, r_elbow=14, l_wrist=15, r_wrist=16,
          l_hip=23, r_hip=24, l_knee=25, r_knee=26, l_ankle=27, r_ankle=28, l_toe=31, r_toe=32)


def segmentation(root=ROOT):
    s = pd.read_csv(os.path.join(root, 'Segmentation.csv'), sep=';')
    s = s[s.mocap_erroneous == 0].copy()
    s['incorrect'] = (s.correctness == 0).astype(int)
    return s


def load_3d(video_id, exercise_id, root=ROOT):
    """(T, 26, 3) metres, y up."""
    return np.load(os.path.join(root, '3d_joints', f'Ex{exercise_id}', f'{video_id}-30fps.npy'))[:, :, :3]


def load_2d(video_id, exercise_id, cam, root=ROOT):
    """(T, 26, 2) pixels, ground-truth mocap projected into camera cam (17 or 18)."""
    return np.load(os.path.join(root, '2d_joints', f'Ex{exercise_id}', f'{video_id}-c{cam}-30fps.npy'))


def to_common(arr, mapping):
    """Return dict name -> (T, D) array."""
    return {k: arr[:, i, :] for k, i in mapping.items()}
