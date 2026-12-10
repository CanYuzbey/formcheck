"""REHAB26-ViewAngles squat (exercise 6): how the demo's squat counter and frozen squat rule hold up as the camera
viewing angle changes, per tracking variant. In each recording the person turns from 0 to 90 degrees in steps, so
every orientation block is a short set seen from three phone cameras at once (viewing angle cam1 = -o, cam2 = 45 - o,
cam3 = 90 - o; 0 = frontal, +/-90 = profile). REHAB26 persons are not REHAB24-6 persons, so this is held-out data
for the frozen squat rule and threshold (demo/config.json, validated on the REHAB24-6 side camera, about 90 deg).
Per block: reps counted by formcheck.stream_reps (the demo counter, demo stream_min_depth) on the block +/- 0.5 s,
against the annotated reps. Per rep: the frozen knee_over_ankle score on the annotated frames, flag = score > the
demo threshold, against correctness_score (5 = incorrect). Licence: REHAB26 is CC BY-NC (evaluation only).
Landmarks: scripts/track_variants.py output, LM_DIR/<variant>/<video_id>_cam<k>.npz.
Usage: python scripts/rehab26_views.py LM_DIR variant [variant ...]"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(REPO, 'src'), os.path.join(REPO, 'eval')]
from formcheck.data import MP, to_common
from formcheck.features import frame_angles, rep_features
from formcheck.stream_reps import stream_reps
from formcheck.rules import RULES
from e2_reps import counting_signal, match

cfg = json.load(open(os.path.join(REPO, 'demo', 'config.json'), encoding='utf-8'))['exercises']['6']
seg = pd.read_csv(os.path.join(REPO, 'data', 'rehab26', 'Segmentation.csv'), sep=';')
seg = seg[seg.exercise_id == 6]


def auroc(y, s):
    from sklearn.metrics import roc_auc_score
    m = np.isfinite(s)
    return round(float(roc_auc_score(y[m], s[m])), 2) if len(set(y[m])) == 2 else np.nan


def run(lm_dir, variant):
    sets, reps = [], []
    for vid, rv in seg.groupby('video_id'):
        for cam in (1, 2, 3):
            p = os.path.join(lm_dir, variant, f'{vid}_cam{cam}.npz')
            if not os.path.exists(p):
                continue
            z = np.load(p); img = z['img2d'].astype(float)
            sig = frame_angles(to_common(img, MP), 2)
            x, direction = counting_signal(6, sig, '')
            x = np.asarray(x, float)
            for o, r in rv.groupby('person_orientation'):
                view = {1: -o, 2: 45 - o, 3: 90 - o}[cam]
                a, b = max(0, r.first_frame.min() - 15), min(len(x) - 1, r.last_frame.max() + 15)
                det = [(s + a, e + a) for s, e in stream_reps(x[a:b + 1], direction, cfg['stream_min_depth'])]
                ious = match(list(zip(r.first_frame, r.last_frame)), det)
                sets.append(dict(video=vid, cam=cam, orient=o, view=abs(view), n_gt=len(r), n_det=len(det),
                                 recall50=float((ious >= 0.5).mean()), detected=float(np.isfinite(img[a:b + 1, 23, 0]).mean())))
                for _, q in r.iterrows():
                    f = rep_features(sig, q.first_frame, q.last_frame)
                    reps.append(dict(video=vid, cam=cam, view=abs(view), incorrect=int(q.correctness_score == 5),
                                     score=float(RULES[6]['score'](f))))
    S, R = pd.DataFrame(sets), pd.DataFrame(reps)
    S['err'] = S.n_det - S.n_gt
    R['flag'] = R.score > cfg['threshold']
    S['bin'] = pd.cut(S.view, [-1, 15, 40, 65, 90], labels=['0-15 (front)', '20-40', '45-65', '70-90 (side)'])
    R['bin'] = pd.cut(R.view, [-1, 15, 40, 65, 90], labels=['0-15 (front)', '20-40', '45-65', '70-90 (side)'])
    rows = []
    for b in S.bin.cat.categories:
        s, r = S[S.bin == b], R[R.bin == b]
        y = r.incorrect.values
        rows.append(dict(variant=variant, view_deg=b, sets=len(s), reps=int(s.n_gt.sum()), count_mae=round(s.err.abs().mean(), 2),
                         signed=round(s.err.mean(), 2), exact=round((s.err == 0).mean(), 2), recall_iou50=round(s.recall50.mean(), 2),
                         detected=round(s.detected.mean(), 3), rule_auroc=auroc(y, r.score.values),
                         sens=round(float((r.flag & (y == 1)).sum() / max(1, (y == 1).sum())), 2),
                         spec=round(float((~r.flag & (y == 0)).sum() / max(1, (y == 0).sum())), 2), incorrect=int(y.sum())))
    return pd.DataFrame(rows), S, R


if __name__ == '__main__':
    lm_dir, variants = sys.argv[1], sys.argv[2:]
    out = []
    for v in variants:
        t, S, R = run(lm_dir, v); out.append(t)
        S.to_csv(os.path.join(REPO, 'runs', f'r26_sets_{v}.csv'), index=False); R.to_csv(os.path.join(REPO, 'runs', f'r26_reps_{v}.csv'), index=False)
    md = pd.concat(out).to_markdown(index=False)
    open(os.path.join(REPO, 'runs', 'r26_views.md'), 'w', encoding='utf-8').write(md + '\n')
    print(md)
