"""Build per-rep features from mocap 3D (or projected 2D) joints. Usage: python eval/features_mocap.py [3d|c17|c18]"""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from formcheck.data import segmentation, load_3d, load_2d, to_common, REHAB
from formcheck.features import frame_angles, rep_features, working_side


def rename_sides(f, side):
    if not side:
        return f
    o = 'l' if side == 'r' else 'r'
    g = {}
    for k, v in f.items():
        if k.startswith(side + '_'):
            g['w_' + k[2:]] = v
        elif k.startswith(o + '_'):
            g['o_' + k[2:]] = v
        else:
            g[k] = v
    return g


def build(source='3d', signals_fn=None):
    s = segmentation(); rows = []; cache = {}
    for _, r in s.iterrows():
        key = (r.video_id, r.exercise_id)
        if key not in cache:
            if signals_fn is not None:
                cache[key] = signals_fn(r.video_id, r.exercise_id)
            elif source == '3d':
                cache[key] = frame_angles(to_common(load_3d(*key), REHAB), 3)
            else:
                cache[key] = frame_angles(to_common(load_2d(*key, int(source[1:])), REHAB), 2)
        sig = cache[key]
        if sig is None:
            continue
        f = rename_sides(rep_features(sig, r.first_frame, r.last_frame), working_side(r.exercise_id, r.exercise_subtype))
        f.update(video=r.video_id, ex=r.exercise_id, person=r.person_id, incorrect=r.incorrect,
                 view=r.cam17_orientation, lights=r.lights_on, start=r.first_frame, end=r.last_frame)
        rows.append(f)
    return pd.DataFrame(rows)


if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else '3d'
    df = build(src)
    os.makedirs('results/cache', exist_ok=True)
    df.to_pickle(f'results/cache/features_mocap_{src}.pkl'); print(df.shape)
