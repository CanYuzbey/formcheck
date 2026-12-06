"""Amendment 4, item 3, DEV PERSONS ONLY: does an OR of guideline criteria for arm abduction (Ex1) and arm VW (Ex2)
generalise from two dev persons to the third? Usage: python eval/a4_arm_dev.py
Criteria (higher = worse) come from the exercise definition and the cues in docs/rules.md; each gets a Youden threshold
t and a scale s (SD of correct reps) from the training persons. OR score = max_i (c_i - t_i) / s_i; flagged if > 0."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from a4_lib import *

CRIT = {
    1: {'body_sway (frozen)': lambda d: d.w_bodyline_range, 'elbow_bend': lambda d: 180 - d.w_elbow_min,
        'trunk_lean': lambda d: d.trunk_lean_range, 'other_arm_moves': lambda d: d.o_shoulder_range},
    2: {'low_V (frozen)': lambda d: -(d.l_wrist_height_max + d.r_wrist_height_max) / 2,
        'hands_drop_in_W': lambda d: -(d.l_wrist_height_min + d.r_wrist_height_min) / 2,
        'elbows_bent_in_V': lambda d: 180 - (d.l_elbow_max + d.r_elbow_max) / 2,
        'elbow_asymmetry': lambda d: (d.l_elbow_min - d.r_elbow_min).abs(), 'trunk_lean': lambda d: d.trunk_lean_range},
}


def crit_table(d, ex):
    return pd.DataFrame({k: f(d).astype(float) for k, f in CRIT[ex].items()}, index=d.index)


def fit(C, y):
    return {k: (youden_threshold(C[k], y), float(C[k][y == 0].std()) or 1.0) for k in C.columns}


def or_score(C, par):
    return pd.concat([(C[k] - t) / s for k, (t, s) in par.items()], axis=1).max(axis=1)


def mocap_table():
    """Median correct / incorrect and AUROC per dev person and view, mocap 3D (what each dev person did wrong)."""
    from sklearn.metrics import roc_auc_score
    d = load('mocap_3d', DEV_PERSONS)
    for a in ['shoulder_max', 'shoulder_min', 'elbow_max', 'elbow_min', 'wrist_height_max', 'wrist_height_min']:
        e = d[d.ex == 2]
        d.loc[d.ex == 2, 'm_' + a] = e[['l_' + a, 'r_' + a]].mean(axis=1)
        d.loc[d.ex == 2, 'asym_' + a] = (e['l_' + a] - e['r_' + a]).abs()
    cols = {1: ['w_shoulder_max', 'w_elbow_min', 'w_wrist_height_max', 'w_bodyline_range', 'trunk_lean_range', 'o_shoulder_range', 'duration_s'],
            2: ['m_wrist_height_max', 'm_wrist_height_min', 'm_shoulder_max', 'm_shoulder_min', 'm_elbow_max', 'm_elbow_min',
                'asym_elbow_min', 'trunk_lean_range', 'duration_s']}
    for ex in (1, 2):
        e = d[d.ex == ex]
        print(f'\n== Ex{ex} mocap 3D, dev: median correct / incorrect [AUROC] per person and view')
        for c in cols[ex]:
            print(c.ljust(22), ' | '.join(f"p{k[0]}{k[1][:4]} {g[c][g.incorrect == 0].median():.1f}/{g[c][g.incorrect == 1].median():.1f} "
                                          f"[{roc_auc_score(g.incorrect, g[c]):.2f}]" for k, g in e.groupby(['person', 'view'])))


def landmark_scan():
    """Arm abduction, MediaPipe landmarks, dev persons: 13 smoothed / robust statistics, AUROC per person and view."""
    from sklearn.metrics import roc_auc_score
    from a4_arm_frames import signals, rrange

    def feats(r, cam, mode):
        s = signals(r.video, cam, mode); w = slice(int(r.start), int(r.end) + 1)
        side = 'r' if rrange(s['r_abd'][w]) >= rrange(s['l_abd'][w]) else 'l'; o = 'l' if side == 'r' else 'r'
        top = s[side + '_abd'][w] >= np.nanquantile(s[side + '_abd'][w], 0.75)
        lo = s[side + '_abd'][w] <= np.nanquantile(s[side + '_abd'][w], 0.25)
        md = lambda k, m: np.median(s[k][w][m])
        return dict(side=side, bodyline_rrange=rrange(s[side + '_bodyline'][w]), bodyline_range=float(np.ptp(s[side + '_bodyline'][w])),
                    trunk_rrange=rrange(s['trunk_signed'][w]), trunk_top_minus_rest=abs(md('trunk_signed', top) - md('trunk_signed', lo)),
                    tilt_rrange=rrange(s['sh_tilt'][w]), tilt_top_minus_rest=abs(md('sh_tilt', top) - md('sh_tilt', lo)),
                    elev_rrange=rrange(s[side + '_sh_elev'][w]), elev_top_minus_rest=md(side + '_sh_elev', top) - md(side + '_sh_elev', lo),
                    bodyline_top_minus_rest=md(side + '_bodyline', top) - md(side + '_bodyline', lo),
                    abd_peak=float(np.nanquantile(s[side + '_abd'][w], 0.95)), neg_abd_peak=-float(np.nanquantile(s[side + '_abd'][w], 0.95)),
                    elbow_bend=180 - float(np.nanquantile(s[side + '_elbow'][w], 0.05)), other_arm_move=rrange(s[o + '_abd'][w]))
    for cam, mode, inp in [(17, '2d', 'mp_c17'), (18, '2d', 'mp_c18'), (17, 'world', 'mpworld_c17'), (18, 'world', 'mpworld_c18')]:
        d = load(inp, DEV_PERSONS); d = d[d.ex == 1]
        F = pd.DataFrame([feats(r, cam, mode) for r in d.itertuples()], index=d.index); d = pd.concat([d, F], axis=1)
        grp = list(d.groupby(['person', 'view']))
        print(f'\n== Ex1 {inp}: working arm picked as {d.side.value_counts().to_dict()} (the exercise is right-arm); '
              'AUROC per person and view, then within-person over dev')
        print('statistic'.ljust(26), ' '.join(f'p{k[0]}{k[1][:4]}' for k, _ in grp), ' WP')
        for c in ['score'] + [c for c in F.columns if c != 'side']:
            print(c.ljust(26), ' '.join(f'{roc_auc_score(g.incorrect, g[c]):6.2f}' for _, g in grp),
                  f' {within_person_auroc(d.incorrect, d[c], d.person):.2f}')


if __name__ == '__main__':
    pd.set_option('display.width', 250)
    for ex in (1, 2):
        for inp in ['mocap_3d', 'mp_c17', 'mp_c18', 'mpworld_c17']:
            d = load(inp, DEV_PERSONS); d = d[d.ex == ex]
            C = crit_table(d, ex); y = d.incorrect
            line = []
            for held in DEV_PERSONS:
                tr, te = d.person != held, d.person == held
                par = fit(C[tr], y[tr]); s = or_score(C[te], par)
                frozen = list(CRIT[ex])[0]; tf = par[frozen][0]
                a_or = within_person_auroc(y[te], s, d.person[te]); a_fr = within_person_auroc(y[te], C[te][frozen], d.person[te])
                so, po = sens_spec(y[te].values, (s > 0).values); sf, pf = sens_spec(y[te].values, (C[te][frozen] > tf).values)
                each = ' '.join(f"{k.split(' ')[0]}={within_person_auroc(y[te], C[te][k], d.person[te]):.2f}" for k in C.columns)
                line.append(f"  held p{held}: AUROC frozen {a_fr:.2f} -> OR {a_or:.2f}; sens/spec frozen {sf:.2f}/{pf:.2f} -> OR {so:.2f}/{po:.2f} | single criteria: {each}")
            print(f'\n== Ex{ex} {inp}'); print('\n'.join(line))
    mocap_table()
    if os.path.isdir(os.environ.get('MP_CACHE', os.path.join(ROOT, 'data', 'landmarks-v1', 'extracted', 'mp_full'))):
        landmark_scan()
