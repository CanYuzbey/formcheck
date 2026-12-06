"""E2: repetition counting with formcheck.reps.segment_reps against Segmentation.csv.
One signal per exercise, chosen from the movement itself (not from data). The only tuned parameter is the minimum
peak prominence (min_depth, degrees), picked per exercise and source on development persons 1-3 by lowest mean absolute
count error; test persons 4-10 are reported. A 'set' is one video. Counting window: from 1 s before the first annotated
rep to 1 s after the last one (an app has explicit start/stop); full-video counts are reported too.
Usage: python eval/e2_reps.py [3d mp_c17 mp_c18 ...]"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from formcheck.data import segmentation, load_3d, load_2d, to_common, REHAB, DEV_PERSONS, TEST_PERSONS, EXERCISES
from formcheck.features import frame_angles
from formcheck.reps import segment_reps
from formcheck.metrics import temporal_iou
from formcheck.mp import mp_signals

GRID = (10, 15, 20, 25, 30, 40, 50)


def counting_signal(ex, sig, subtype):
    if ex == 1:
        return sig['r_shoulder'], 'max'
    if ex == 2:
        return np.nanmean([sig['l_shoulder'], sig['r_shoulder']], axis=0), 'max'
    if ex == 3:
        return np.nanmean([sig['l_elbow'], sig['r_elbow']], axis=0), 'min'
    if ex == 4:
        return sig[('r' if 'right' in subtype else 'l') + '_thigh_trunk'], 'min'
    if ex == 5:
        return sig[('r' if 'right' in subtype else 'l') + '_knee'], 'min'
    return np.nanmean([sig['l_knee'], sig['r_knee']], axis=0), 'min'


def signals(source):
    if source == '3d':
        return lambda v, e: frame_angles(to_common(load_3d(v, e), REHAB), 3)
    if source.startswith('mocap2d_'):
        return lambda v, e: frame_angles(to_common(load_2d(v, e, int(source[-2:])), REHAB), 2)
    return mp_signals(int(source[-2:]), '2d')


def match(gt, det):
    """Greedy one-to-one matching by temporal IoU. Returns IoU per GT rep (0 if unmatched)."""
    pairs = sorted(((temporal_iou(g, d), i, j) for i, g in enumerate(gt) for j, d in enumerate(det)), reverse=True)
    used_g, used_d, ious = set(), set(), np.zeros(len(gt))
    for iou, i, j in pairs:
        if iou <= 0 or i in used_g or j in used_d:
            continue
        used_g.add(i); used_d.add(j); ious[i] = iou
    return ious


def run(source):
    seg = segmentation(); fn = signals(source); sets = []
    for (vid, ex), reps in seg.groupby(['video_id', 'exercise_id']):
        sig = fn(vid, ex)
        if sig is None:
            continue
        x, direction = counting_signal(ex, sig, str(reps.exercise_subtype.iloc[0]))
        a, b = max(0, reps.first_frame.min() - 30), min(len(x) - 1, reps.last_frame.max() + 30)
        gt = list(zip(reps.first_frame, reps.last_frame))
        for d in GRID:
            det = [(s + a, e + a) for s, _, e in segment_reps(x[a:b + 1], direction=direction, min_depth=d)]
            full = segment_reps(x, direction=direction, min_depth=d)
            ious = match(gt, det)
            sets.append(dict(video=vid, ex=ex, person=reps.person_id.iloc[0], min_depth=d, n_gt=len(gt), n_det=len(det),
                             n_det_full=len(full), mean_iou=float(ious.mean()), recall_iou50=float((ious >= 0.5).mean())))
    df = pd.DataFrame(sets)
    df['err'] = df.n_det - df.n_gt; df['err_full'] = df.n_det_full - df.n_gt
    out = {}
    for ex in range(1, 7):
        d = df[df.ex == ex]
        dev = d[d.person.isin(DEV_PERSONS)].groupby('min_depth').err.apply(lambda e: e.abs().mean())
        best = int(dev.idxmin())
        t = d[d.person.isin(TEST_PERSONS) & (d.min_depth == best)]
        out[f'Ex{ex} {EXERCISES[ex]}'] = dict(
            min_depth_dev=best, n_sets=int(len(t)), n_reps=int(t.n_gt.sum()),
            count_mae=round(float(t.err.abs().mean()), 2), mean_signed_err=round(float(t.err.mean()), 2),
            exact=round(float((t.err == 0).mean()), 2), within1=round(float((t.err.abs() <= 1).mean()), 2),
            count_mae_full_video=round(float(t.err_full.abs().mean()), 2),
            mean_iou=round(float((t.mean_iou * t.n_gt).sum() / t.n_gt.sum()), 2),
            recall_iou50=round(float((t.recall_iou50 * t.n_gt).sum() / t.n_gt.sum()), 2))
    v = [r for k, r in out.items()]
    out['mean_over_exercises'] = {k: round(float(np.mean([r[k] for r in v])), 2) for k in ('count_mae', 'exact', 'within1', 'mean_iou', 'recall_iou50')}
    return out


if __name__ == '__main__':
    srcs = sys.argv[1:] or ['3d', 'mocap2d_c17', 'mocap2d_c18', 'mp_c17', 'mp_c18']
    res = {s: run(s) for s in srcs}
    os.makedirs('results', exist_ok=True)
    with open('results/e2_reps.json', 'w', encoding='utf-8') as fh:
        json.dump(res, fh, indent=1)
    for s, r in res.items():
        print('==', s)
        print(pd.DataFrame(r).T.to_string())
