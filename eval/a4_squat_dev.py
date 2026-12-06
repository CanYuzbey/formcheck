"""Amendment 4, item 4, DEV PERSONS ONLY: where does the squat rule lose signal between mocap 3D and MediaPipe?
(1) What the dev persons did wrong (mocap 3D cached features). (2) Per-frame variants of the knee-over-ankle signal
on MediaPipe 2D and 3D world landmarks. Usage: python eval/a4_squat_dev.py"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from a4_lib import *
from a4_arm_frames import smooth, MP_CACHE
from formcheck.mp import mp_joints
from formcheck.angles import angle_at
from formcheck.metrics import within_person_auroc
from sklearn.metrics import roc_auc_score

_c = {}


def frames(video, cam, mode):
    key = (video, cam, mode)
    if key in _c:
        return _c[key]
    J = mp_joints(video, cam, mode, MP_CACHE)
    s = {}
    if mode == 'world':
        hl = J['r_hip'] - J['l_hip']; hl[:, 1] = 0
        hl = hl / (np.linalg.norm(hl, axis=-1, keepdims=True) + 1e-9)
        fwd = np.stack([-hl[:, 2], np.zeros(len(hl)), hl[:, 0]], axis=1)      # horizontal, perpendicular to the hip line
    for a in 'lr':
        hk = J[a + '_knee'] - J[a + '_ankle']
        shank = np.linalg.norm(hk, axis=-1) + 1e-9
        s[a + '_knee'] = angle_at(J[a + '_hip'], J[a + '_knee'], J[a + '_ankle'])
        if mode == '2d':
            s[a + '_koa'] = np.abs(hk[:, 0]) / shank
        else:
            s[a + '_koa'] = np.linalg.norm(hk[:, [0, 2]], axis=-1) / shank
            s[a + '_fwd'] = (hk * fwd).sum(axis=1) / shank                      # signed sagittal part
            s[a + '_lat'] = np.abs((hk * hl).sum(axis=1)) / shank               # frontal-plane part
    _c[key] = {k: smooth(v) for k, v in s.items()}
    _c[key].update({'raw_' + k: v for k, v in s.items()})
    return _c[key]


def rep_stats(r, cam, mode):
    s = frames(r.video, cam, mode); w = slice(int(r.start), int(r.end) + 1)
    kn = (s['l_knee'][w] + s['r_knee'][w]) / 2
    bottom = kn <= np.nanquantile(kn, 0.25)
    o = {}
    for sig in (['koa'] if mode == '2d' else ['koa', 'fwd', 'lat']):
        m = (s['l_' + sig][w] + s['r_' + sig][w]) / 2
        if sig == 'fwd' and np.nanmedian(m[bottom]) < 0:
            m = -m                                                            # sign of the forward axis is arbitrary
        o[sig + '_max_raw'] = float(np.nanmax((s['raw_l_' + sig][w] + s['raw_r_' + sig][w]) / 2))
        o[sig + '_max'] = float(np.nanmax(m)); o[sig + '_p90'] = float(np.nanquantile(m, 0.9))
        o[sig + '_bottom'] = float(np.nanmedian(m[bottom]))
    o['knee_min'] = float(np.nanmin(kn))
    return o


if __name__ == '__main__':
    d = load('mocap_3d', DEV_PERSONS); d = d[d.ex == 6]
    print('== (1) squat, mocap 3D, dev: median correct / incorrect [AUROC] per person')
    for c in ['score', 'l_knee_over_ankle_max', 'r_knee_over_ankle_max', 'l_tibia_lean_max', 'l_knee_min', 'l_hip_min', 'trunk_lean_max', 'trunk_lean_range', 'l_bodyline_min', 'duration_s']:
        print(' ', c.ljust(24), ' | '.join(f"p{p} {g[c][g.incorrect == 0].median():.2f}/{g[c][g.incorrect == 1].median():.2f} [{roc_auc_score(g.incorrect, g[c]):.2f}]" for p, g in d.groupby('person')))
    print('  reps per person (correct, incorrect):', {p: (int((g.incorrect == 0).sum()), int((g.incorrect == 1).sum())) for p, g in d.groupby('person')})
    ref = d.set_index(['video', 'start', 'end']).score
    print('\n== (2) per-frame variants, dev: within-person AUROC (per person) | Spearman with the mocap 3D rule score')
    for cam in (17, 18):
        for mode in ('2d', 'world'):
            inp = ('mp_c' if mode == '2d' else 'mpworld_c') + str(cam)
            e = load(inp, DEV_PERSONS); e = e[e.ex == 6].copy()
            S = pd.DataFrame([rep_stats(r, cam, mode) for r in e.itertuples()], index=e.index)
            S['frozen'] = e.score
            rv = ref.reindex(pd.MultiIndex.from_frame(e[['video', 'start', 'end']])).values
            print(inp)
            for c in ['frozen'] + [c for c in S.columns if c != 'frozen']:
                x = S[c].values if c != 'knee_min' else -S[c].values
                pp = ', '.join(f"{roc_auc_score(e.incorrect[e.person == p], x[(e.person == p).values]):.2f}" for p in sorted(set(e.person)))
                rho = pd.Series(x).corr(pd.Series(rv), method='spearman')
                print(f"   {c:14s} {within_person_auroc(e.incorrect.values, x, e.person.values):.2f} ({pp})  rho={rho:+.2f}")
