"""Load cached MediaPipe Pose Landmarker output (scripts/extract_pose.py) for REHAB24-6 videos."""
import os
import numpy as np
from .data import MP, to_common
from .features import frame_angles

MP_CACHE = os.environ.get('MP_CACHE', os.path.join(os.path.dirname(__file__), '..', '..', 'results', 'cache', 'mp_full'))
VIDEO_STEM = {17: '{vid}-Camera17-30fps', 18: '{vid}-Camera18-30fps-transposed'}


def load_mp(video_id, cam, cache=MP_CACHE):
    """Return dict img2d (T,33,2) px, world (T,33,3) m (MediaPipe world, y down), vis (T,33)."""
    p = os.path.join(cache, VIDEO_STEM[cam].format(vid=video_id) + '.npz')
    if not os.path.exists(p):
        return None
    z = np.load(p)
    return dict(img2d=z['img2d'], world=z['world'], vis=z['vis'])


def mp_joints(video_id, cam, mode='2d', cache=MP_CACHE):
    """Common-name joint dict from MediaPipe. mode '2d' = image pixels (y down); 'world' = 3D metres, y flipped up."""
    d = load_mp(video_id, cam, cache)
    if d is None:
        return None
    if mode == '2d':
        return to_common(d['img2d'].astype(float), MP)
    w = d['world'].astype(float) * np.array([1, -1, 1])
    return to_common(w, MP)


def mp_signals(cam, mode='2d', cache=MP_CACHE):
    """signals_fn for eval/features_mocap.build: (video_id, exercise_id) -> frame angle dict."""
    def fn(video_id, exercise_id):
        J = mp_joints(video_id, cam, mode, cache)
        return None if J is None else frame_angles(J, 2 if mode == '2d' else 3)
    return fn
