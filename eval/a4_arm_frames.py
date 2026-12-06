"""Amendment 4, item 3: per-frame arm/trunk signals from MediaPipe landmarks for arm abduction (Ex1) and arm VW (Ex2).
Helpers only. Landmarks: release landmarks-v1 (env MP_CACHE)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from a4_lib import *
from formcheck.mp import mp_joints
from formcheck.angles import angle_at

MP_CACHE = os.environ.get('MP_CACHE', os.path.join(ROOT, 'data', 'landmarks-v1', 'extracted', 'mp_full'))
_cache = {}


def smooth(x, k=5):
    """Centred moving median (k frames) to remove single-frame landmark jumps."""
    if len(x) < k:
        return x
    pad = np.pad(x, k // 2, mode='edge')
    return np.median(np.lib.stride_tricks.sliding_window_view(pad, k), axis=1)


def signals(video, cam, mode):
    key = (video, cam, mode)
    if key in _cache:
        return _cache[key]
    J = mp_joints(video, cam, mode, MP_CACHE)
    yup = -1.0 if mode == '2d' else 1.0          # image y points down
    hc, sc = (J['l_hip'] + J['r_hip']) / 2, (J['l_shoulder'] + J['r_shoulder']) / 2
    torso = np.linalg.norm(sc - hc, axis=-1)
    s = {}
    # signed lateral trunk lean (deg): horizontal offset of shoulder centre over hip centre
    s['trunk_signed'] = np.degrees(np.arctan2(sc[:, 0] - hc[:, 0], (sc[:, 1] - hc[:, 1]) * yup))
    # shoulder-line tilt (deg from horizontal, signed)
    d = J['r_shoulder'] - J['l_shoulder']
    s['sh_tilt'] = np.degrees(np.arctan2(d[:, 1] * yup, np.abs(d[:, 0]) + 1e-9))
    for a in 'lr':
        s[a + '_abd'] = angle_at(J[a + '_hip'], J[a + '_shoulder'], J[a + '_elbow'])
        s[a + '_elbow'] = angle_at(J[a + '_shoulder'], J[a + '_elbow'], J[a + '_wrist'])
        s[a + '_bodyline'] = angle_at(J[a + '_shoulder'], J[a + '_hip'], J[a + '_ankle'])
        # shoulder elevation: shoulder height above the hip centre / torso length (shrug)
        s[a + '_sh_elev'] = (J[a + '_shoulder'][:, 1] - hc[:, 1]) * yup / torso
        arm = np.linalg.norm(J[a + '_shoulder'] - J[a + '_elbow'], axis=-1) + np.linalg.norm(J[a + '_elbow'] - J[a + '_wrist'], axis=-1)
        s[a + '_wrist_h'] = (J[a + '_wrist'][:, 1] - J[a + '_shoulder'][:, 1]) * yup / arm
        s[a + '_elbow_h'] = (J[a + '_elbow'][:, 1] - J[a + '_shoulder'][:, 1]) * yup / arm
    _cache[key] = {k: smooth(v) for k, v in s.items()}
    return _cache[key]


def rrange(x):
    """Robust range: 95th minus 5th percentile."""
    return float(np.nanquantile(x, 0.95) - np.nanquantile(x, 0.05))
