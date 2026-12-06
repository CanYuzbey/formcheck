"""Amendment 4, candidate C: per-frame front-shin statistics for the lunge from MediaPipe landmarks.
Landmarks: release landmarks-v1 (mp_full_landmarks.zip), path in env MP_CACHE. Helpers only; no test-person access
unless the caller passes test persons to a4_lib.load."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from a4_lib import *
from formcheck.mp import mp_joints
from formcheck.angles import angle_to_vertical, angle_at

MP_CACHE = os.environ.get('MP_CACHE', os.path.join(ROOT, 'data', 'landmarks-v1', 'extracted', 'mp_full'))
_cache = {}


def frame_signals(video, cam, mode):
    """Per-frame signals for one video: tibia lean and knee angle of both legs, hip-centre height proxy."""
    key = (video, cam, mode)
    if key not in _cache:
        J = mp_joints(video, cam, mode, MP_CACHE)
        up = (0, -1) if mode == '2d' else (0, 1, 0)
        s = {}
        for a in 'lr':
            s[a + '_tib'] = angle_to_vertical(J[a + '_ankle'], J[a + '_knee'], up=up)
            s[a + '_knee'] = angle_at(J[a + '_hip'], J[a + '_knee'], J[a + '_ankle'])
        _cache[key] = s
    return _cache[key]


def stats_for_rep(video, start, end, cam, mode):
    """Leg-agnostic front-shin statistics inside one rep. Per frame, front = the smaller of the two shank leans,
    rear = the larger (the rear shank is near horizontal at the bottom of a lunge), so a left/right swap by the pose
    model does not matter."""
    s = frame_signals(video, cam, mode)
    w = slice(int(start), int(end) + 1)
    both = np.stack([s['l_tib'][w], s['r_tib'][w]])
    ok = np.isfinite(both).all(axis=0)
    if ok.sum() < 5:
        return dict(S1=np.nan, S2=np.nan, S3=np.nan)
    front, rear = both.min(axis=0)[ok], both.max(axis=0)[ok]
    bottom = rear >= np.quantile(rear, 0.75)   # bottom phase: rear shank in its top quartile for this rep
    return dict(S1=float(front.max()),                 # swap-proof maximum
                S2=float(np.quantile(front, 0.9)),     # 90th percentile
                S3=float(np.median(front[bottom])))    # median front-shin lean during the bottom phase


def add_stats(df, cam, mode):
    rows = [stats_for_rep(r.video, r.start, r.end, cam, mode) for r in df.itertuples()]
    out = df.copy()
    for k in ('S1', 'S2', 'S3'):
        out[k] = [x[k] for x in rows]
    return out
