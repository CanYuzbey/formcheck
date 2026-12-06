"""Amendment 4, item 4: paired re-analysis of FROZEN test scores, MediaPipe 3D world landmarks minus MediaPipe 2D,
same camera, same reps, frozen rules and deployed thresholds. EXPLORATORY (docs/prereg.md 4.9). No rule or threshold
is changed; no frozen file is written. Usage: python eval/a4_world.py"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a4_lib import ROOT, person_boot, N_BOOT, SEED
from formcheck.data import TEST_PERSONS, EXERCISES
from e3_paired import compare, align
from e3_fisher import deployed_threshold, rule_scores

OUT = os.path.join(ROOT, 'results', 'amendment4')
LAB = {17: 'cam17', 18: 'cam18'}


def J_parts(y, s, t):
    v = s > t
    return v[y == 1].mean(), 1 - v[y == 0].mean()


def run():
    out = {}
    for cam in (17, 18):
        a = pd.read_pickle(os.path.join(ROOT, 'results', 'cache', f'features_mpworld_c{cam}.pkl'))
        b = pd.read_pickle(os.path.join(ROOT, 'results', 'cache', f'features_mp_c{cam}.pkl'))
        res, n = compare(a, b)                                    # world - 2D, person bootstrap shared over exercises
        ta, tb = align(a, b)
        fa = json.load(open(os.path.join(ROOT, 'results', f'e3_mpworld_c{cam}.json'), encoding='utf-8'))
        fb = json.load(open(os.path.join(ROOT, 'results', f'e3_mp_c{cam}.json'), encoding='utf-8'))
        rng = np.random.default_rng(SEED)
        for ex in range(1, 7):
            k = f'Ex{ex} {EXERCISES[ex]}'
            r = dict(res[ex])
            assert abs(r['auroc_a'] - fa[k]['rule_auc']['within_auroc']) < 2e-3 and abs(r['auroc_b'] - fb[k]['rule_auc']['within_auroc']) < 2e-3, (k, r, fa[k], fb[k])
            m = (ta.ex == ex).values
            y, g = ta.incorrect.values[m].astype(int), ta.person.values[m]
            sa, sb = rule_scores(ta[m], ex), rule_scores(tb[m], ex)
            tha, thb = deployed_threshold(a, ex)[0], deployed_threshold(b, ex)[0]
            assert round(tha, 3) == fa[k]['threshold'] and round(thb, 3) == fb[k]['threshold']
            (sea, spa), (seb, spb) = J_parts(y, sa, tha), J_parts(y, sb, thb)
            assert round(sea, 3) == fa[k]['sens_deployed'] and round(spa, 3) == fa[k]['spec_deployed']
            assert round(seb, 3) == fb[k]['sens_deployed'] and round(spb, 3) == fb[k]['spec_deployed']
            persons = np.array(sorted(set(g))); idx = {p: np.where(g == p)[0] for p in persons}
            d = []
            for _ in range(N_BOOT):
                ii = np.concatenate([idx[p] for p in rng.choice(persons, len(persons))])
                yy = y[ii]
                if yy.min() == yy.max():
                    continue
                (a1, a2), (b1, b2) = J_parts(yy, sa[ii], tha), J_parts(yy, sb[ii], thb)
                d.append((a1 + a2) - (b1 + b2))
            r.update(n=int(m.sum()), n_incorrect=int(y.sum()), n_persons=int(len(persons)),
                     sens_world=float(sea), spec_world=float(spa), sens_2d=float(seb), spec_2d=float(spb),
                     d_J=float((sea + spa) - (seb + spb)), d_J_ci=[float(np.quantile(d, .025)), float(np.quantile(d, .975))])
            out[f'{LAB[cam]}|{k}'] = r
        out[f'{LAB[cam]}|mean'] = dict(res['mean'], n=n)
    return out


def markdown(out):
    L = ['# Amendment 4, item 4: MediaPipe 3D world landmarks minus MediaPipe 2D (paired re-analysis of frozen test scores), EXPLORATORY', '',
         'Frozen rules and deployed thresholds; test persons 4-10; same reps. The point estimates are those of results/SUMMARY.md '
         '(checked by assertion) and were known before this analysis; only the paired intervals are new. '
         '95% CI: person bootstrap, 2,000 resamples, seed 0.', '']
    for cam in (17, 18):
        L += [f'## Camera {cam}', '',
              '| Exercise | reps (incorrect), persons | AUROC 2D | AUROC world | world - 2D [95% CI] | sens / spec 2D | sens / spec world | Youden J difference [95% CI] |', '|---|---|---|---|---|---|---|---|']
        for ex in range(1, 7):
            r = out[f'{LAB[cam]}|Ex{ex} {EXERCISES[ex]}']
            L.append(f"| Ex{ex} {EXERCISES[ex]} | {r['n']} ({r['n_incorrect']}), {r['n_persons']} | {r['auroc_b']:.2f} | {r['auroc_a']:.2f} | {r['diff']:+.2f} [{r['ci'][0]:+.2f}, {r['ci'][1]:+.2f}] | "
                     f"{r['sens_2d']:.2f} / {r['spec_2d']:.2f} | {r['sens_world']:.2f} / {r['spec_world']:.2f} | {r['d_J']:+.2f} [{r['d_J_ci'][0]:+.2f}, {r['d_J_ci'][1]:+.2f}] |")
        r = out[f'{LAB[cam]}|mean']
        L += [f"| **Mean of 6** | | {r['auroc_b']:.3f} | {r['auroc_a']:.3f} | {r['diff']:+.3f} [{r['ci'][0]:+.3f}, {r['ci'][1]:+.3f}] | | | |", '']
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    out = run()
    json.dump(out, open(os.path.join(OUT, 'world_vs_2d_test.json'), 'w', encoding='utf-8'), indent=1)
    open(os.path.join(OUT, 'world_vs_2d_test.md'), 'w', encoding='utf-8').write(markdown(out))
    print(markdown(out))
