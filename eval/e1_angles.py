"""E1: MediaPipe 2D joint angles vs mocap ground truth projected into the same camera (degrees).
Same 2D angle definitions (formcheck.features.frame_angles, dim=2) on both skeletons; only frames inside
annotated repetitions (mocap_erroneous == 0) are used. All persons (E1 has no learned parameters).
Usage: python eval/e1_angles.py"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from formcheck.data import segmentation, load_2d, to_common, REHAB, MP, EXERCISES
from formcheck.features import frame_angles
from formcheck.mp import load_mp

# angle -> the three MediaPipe landmarks it uses (visibility check: all three >= 0.5)
ANGLES = {}
for s in 'lr':
    ANGLES[f'{s}_knee'] = (f'{s}_hip', f'{s}_knee', f'{s}_ankle')
    ANGLES[f'{s}_hip'] = (f'{s}_shoulder', f'{s}_hip', f'{s}_knee')
    ANGLES[f'{s}_elbow'] = (f'{s}_shoulder', f'{s}_elbow', f'{s}_wrist')
    ANGLES[f'{s}_shoulder'] = (f'{s}_hip', f'{s}_shoulder', f'{s}_elbow')
ANGLES['trunk_lean'] = ('l_hip', 'r_hip', 'l_shoulder', 'r_shoulder')
VIS_MIN = 0.5


def frame_errors():
    seg = segmentation()
    rows = []
    for (vid, ex), reps in seg.groupby(['video_id', 'exercise_id']):
        frames = np.unique(np.concatenate([np.arange(a, b + 1) for a, b in zip(reps.first_frame, reps.last_frame)]))
        r0 = reps.iloc[0]
        for cam in (17, 18):
            d = load_mp(vid, cam)
            if d is None:
                continue
            gt = load_2d(vid, ex, cam)
            T = min(len(gt), len(d['img2d']))
            f = frames[frames < T]
            A_gt = frame_angles(to_common(gt[f], REHAB), 2)
            A_mp = frame_angles(to_common(d['img2d'][f].astype(float), MP), 2)
            detected = np.isfinite(d['img2d'][f, 0, 0])
            for ang, joints in ANGLES.items():
                vis = np.min(np.stack([d['vis'][f, MP[j]] for j in joints]), axis=0)
                err = np.abs(A_mp[ang] - A_gt[ang])
                rows.append(pd.DataFrame(dict(video=vid, ex=ex, cam=cam, person=r0.person_id, view_c17=r0.cam17_orientation,
                                              lights=r0.lights_on, extra_person=int(r0[f'extra_person_in_cam{cam}'] > 0),
                                              angle=ang, err=err, lowvis=vis < VIS_MIN, detected=detected,
                                              len_mismatch=len(gt) != len(d['img2d']))))
    return pd.concat(rows, ignore_index=True)


def stats(e):
    v = e.err.dropna()
    return dict(n_frames=int(len(e)), detected=round(float(e.detected.mean()), 3), lowvis=round(float(e.lowvis.mean()), 3),
                mae=round(float(v.mean()), 1), median=round(float(v.median()), 1), p90=round(float(v.quantile(0.9)), 1),
                mae_vis_ok=round(float(e.err[~e.lowvis].mean()), 1))


def table(df, keys):
    out = []
    for k, g in df.groupby(keys):
        k = k if isinstance(k, tuple) else (k,)
        out.append({**dict(zip(keys, k)), **stats(g)})
    return out


def md(rows):
    cols = list(rows[0].keys())
    lines = ['| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)]
    lines += ['| ' + ' | '.join(str(r[c]) for c in cols) + ' |' for r in rows]
    return '\n'.join(lines)


def main():
    df = frame_errors()
    df['exercise'] = df.ex.map(lambda e: f'Ex{e} {EXERCISES[e]}')
    df['angle_type'] = df.angle.str.replace(r'^[lr]_', '', regex=True)
    res = dict(overall=stats(df), by_camera=table(df, ['cam']), by_angle=table(df, ['angle_type', 'cam']),
               by_exercise_camera=table(df, ['exercise', 'cam']), by_view=table(df, ['cam', 'view_c17']),
               by_lights=table(df, ['cam', 'lights']), by_extra_person=table(df, ['cam', 'extra_person']),
               by_exercise_camera_view_lights=table(df, ['exercise', 'cam', 'view_c17', 'lights']),
               videos_with_frame_count_mismatch=sorted(df[df.len_mismatch].video.unique().tolist()))
    os.makedirs('results', exist_ok=True)
    with open('results/e1_angles.json', 'w', encoding='utf-8') as fh:
        json.dump(res, fh, indent=1)
    with open('results/e1_angles.md', 'w', encoding='utf-8') as fh:
        fh.write('# E1: MediaPipe 2D angle error vs mocap 2D projection (degrees)\n\n')
        fh.write('Frames inside annotated reps, all persons. mae_vis_ok = MAE on frames where all landmarks of the angle have visibility >= 0.5. '
                 'view_c17 is the cam17 orientation label from Segmentation.csv (for cam 18 it labels the session, not cam 18 itself).\n\n')
        fh.write('## Overall\n\n' + md([res['overall']]) + '\n')
        for k in ('by_camera', 'by_angle', 'by_exercise_camera', 'by_view', 'by_lights', 'by_extra_person', 'by_exercise_camera_view_lights'):
            fh.write(f'\n## {k}\n\n' + md(res[k]) + '\n')
    print(md([res['overall']])); print(md(res['by_angle'])); print(md(res['by_exercise_camera']))
    print(md(res['by_view'])); print(md(res['by_lights'])); print(md(res['by_extra_person']))
    print('frame-count mismatch:', res['videos_with_frame_count_mismatch'])


if __name__ == '__main__':
    main()
