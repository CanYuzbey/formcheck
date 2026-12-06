"""Amendment 4, item 5 (rep counting): helpers. Segmentation.csv and the mocap joints are not on this machine, so the
annotated reps are rebuilt from the cached feature table (video, ex, person, start, end; reps with mocap_erroneous
were already removed there) and the working side of leg abduction / lunge is recovered by matching the cached
working-side feature to the left or right one. Only MediaPipe inputs can be evaluated. Nothing here writes a file."""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a4_lib import ROOT
import e2_reps, e2_stream

FROZEN = os.path.join(ROOT, 'results')


def segmentation_from_cache():
    """Annotated reps from the cached MediaPipe camera-17 feature table. Working side: the cached working-side
    feature (w_) is compared with the left and right value recomputed from the landmarks for the same rep."""
    from formcheck.mp import mp_signals
    d = pd.read_pickle(os.path.join(ROOT, 'results', 'cache', 'features_mp_c17.pkl'))
    fn, sig, side = mp_signals(17, '2d'), {}, []
    for r in d.itertuples():
        if r.ex not in (4, 5):
            side.append('both'); continue
        if r.video not in sig:
            sig[r.video] = fn(r.video, r.ex)
        v = {a: np.nanmin(sig[r.video][a + '_knee'][int(r.start):int(r.end) + 1]) for a in 'lr'}
        hit = [a for a in 'lr' if np.isclose(v[a], r.w_knee_min)]
        assert len(hit) == 1, (r.video, r.start, v, r.w_knee_min)
        side.append('right' if hit[0] == 'r' else 'left')
    s = pd.DataFrame(dict(video_id=d.video, exercise_id=d.ex, person_id=d.person, first_frame=d.start, last_frame=d.end,
                          exercise_subtype=side, incorrect=d.incorrect))
    assert (s[s.exercise_id.isin([4, 5])].groupby('video_id').exercise_subtype.nunique() == 1).all()
    return s


_SEG = []


def _seg():
    if not _SEG:
        _SEG.append(segmentation_from_cache())
    return _SEG[0].copy()


e2_reps.segmentation = _seg
e2_stream.segmentation = _seg


def check_frozen(sources=('mp_c17', 'mp_c18')):
    """Reproduce the frozen E2 and E2-stream numbers for the MediaPipe inputs from the rebuilt segmentation."""
    e2 = json.load(open(os.path.join(FROZEN, 'e2_reps.json'), encoding='utf-8'))
    es = json.load(open(os.path.join(FROZEN, 'e2_stream.json'), encoding='utf-8'))
    ok = True
    for s in sources:
        r = e2_reps.run(s)
        same = r == e2[s]
        st = e2_stream.run(s, e2[s])
        same2 = all(st[v] == es[s][v] for v in ('smoothed', 'raw'))
        print(s, 'offline reproduces frozen:', same, '| stream reproduces frozen:', same2)
        if not same:
            for k in r:
                if r[k] != e2[s][k]:
                    print('   ', k, r[k], '\n     frozen', e2[s][k])
        ok &= same and same2
    return ok


if __name__ == '__main__':
    s = _seg()
    print(len(s), 'reps,', s.video_id.nunique(), 'videos;', s[s.exercise_id.isin([4, 5])].groupby(['exercise_id', 'exercise_subtype']).video_id.nunique().to_dict())
    print('all reproduced:', check_frozen())
