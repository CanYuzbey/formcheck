"""Per-repetition angle features shared by mocap and MediaPipe skeletons.
3D mode: y is up. 2D mode: image coordinates, y down."""
import numpy as np
from .angles import angle_at, angle_to_vertical


def _mid(a, b):
    return (a + b) / 2


def working_side(exercise_id, subtype):
    if isinstance(subtype, str):
        if 'right' in subtype:
            return 'r'
        if 'left' in subtype:
            return 'l'
    return None  # bilateral


def frame_angles(J, dim=3):
    """J: dict name->(T,D). Returns dict of per-frame angle signals (degrees or normalised)."""
    up = (0, 1, 0) if dim == 3 else (0, -1)
    hipc, shc = _mid(J['l_hip'], J['r_hip']), _mid(J['l_shoulder'], J['r_shoulder'])
    out = {'trunk_lean': angle_to_vertical(hipc, shc, up=up)}
    for s in 'lr':
        out[f'{s}_knee'] = angle_at(J[f'{s}_hip'], J[f'{s}_knee'], J[f'{s}_ankle'])
        out[f'{s}_hip'] = angle_at(J[f'{s}_shoulder'], J[f'{s}_hip'], J[f'{s}_knee'])
        out[f'{s}_elbow'] = angle_at(J[f'{s}_shoulder'], J[f'{s}_elbow'], J[f'{s}_wrist'])
        out[f'{s}_shoulder'] = angle_at(J[f'{s}_hip'], J[f'{s}_shoulder'], J[f'{s}_elbow'])
        out[f'{s}_bodyline'] = angle_at(J[f'{s}_shoulder'], J[f'{s}_hip'], J[f'{s}_ankle'])
        out[f'{s}_tibia_lean'] = angle_to_vertical(J[f'{s}_ankle'], J[f'{s}_knee'], up=up)
        # thigh vs trunk axis (hip abduction/flexion combined; about 180 deg when standing upright, smaller when the hip flexes or abducts)
        out[f'{s}_thigh_trunk'] = angle_at(shc, J[f'{s}_hip'], J[f'{s}_knee'])
        shank = np.linalg.norm(J[f'{s}_knee'] - J[f'{s}_ankle'], axis=-1)
        # horizontal knee-ankle offset normalised by shank length
        hk = J[f'{s}_knee'] - J[f'{s}_ankle']
        horiz = np.linalg.norm(hk[:, [0, 2]], axis=-1) if dim == 3 else np.abs(hk[:, 0])
        out[f'{s}_knee_over_ankle'] = horiz / np.where(shank == 0, np.nan, shank)
        # wrist height above shoulder, normalised by arm length
        arm = np.linalg.norm(J[f'{s}_shoulder'] - J[f'{s}_elbow'], axis=-1) + np.linalg.norm(J[f'{s}_elbow'] - J[f'{s}_wrist'], axis=-1)
        dy = (J[f'{s}_wrist'][:, 1] - J[f'{s}_shoulder'][:, 1]) * (1 if dim == 3 else -1)
        out[f'{s}_wrist_height'] = dy / np.where(arm == 0, np.nan, arm)
    out['trunk_lateral'] = np.abs(out['trunk_lean'])  # duplicate of trunk_lean (abs of an already unsigned angle); kept for API symmetry, so the ML baselines see this feature twice
    return out


def rep_features(sig, start, end):
    """Summary stats of each signal inside [start, end]."""
    f = {}
    for k, v in sig.items():
        w = v[start:end + 1]
        if len(w) == 0 or not np.isfinite(w).any():
            f[f'{k}_min'] = f[f'{k}_max'] = f[f'{k}_range'] = np.nan
            continue
        f[f'{k}_min'] = float(np.nanmin(w)); f[f'{k}_max'] = float(np.nanmax(w))
        f[f'{k}_range'] = f[f'{k}_max'] - f[f'{k}_min']
    f['duration_s'] = (end - start + 1) / 30.0
    return f
