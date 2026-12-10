"""What a tracking variant would change in the demo as shipped: score every REHAB24-6 rep with the frozen rules and the
demo's frozen thresholds (demo/config.json, each exercise on its source camera), then compare with the base variant.
Reports per exercise: reps whose flag flips against base, median and 90th percentile of |score change|, and
sensitivity / specificity at the frozen threshold on test persons. No threshold is refitted here (eval_variants.py
refits calibrated thresholds, as eval/e3_mp.py does; this script answers the frozen-threshold question instead).
Reads runs/eval/<variant>/results/cache/features_mp_c{17,18}.pkl written by scripts/eval_variants.py.
Usage: python scripts/frozen_flags.py base_variant variant [variant ...]"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, 'src'))
from formcheck.rules import RULES
from formcheck.data import TEST_PERSONS, EXERCISES

cfg = json.load(open(os.path.join(REPO, 'demo', 'config.json'), encoding='utf-8'))


def scores(variant, ex):
    cam = cfg['source_cameras'][str(ex)]
    d = pd.read_pickle(os.path.join(REPO, 'runs', 'eval', variant, 'results', 'cache', f'features_mp_c{cam}.pkl'))
    d = d[d.ex == ex].copy()
    d['score'] = d.apply(lambda r: RULES[ex]['score'](r), axis=1)
    return d


def main(base, variants):
    rows = []
    for ex in range(1, 7):
        thr = cfg['exercises'][str(ex)]['threshold']
        b = scores(base, ex)
        for v in variants:
            d = scores(v, ex)
            assert len(d) == len(b) and (d.index == b.index).all(), 'rep tables do not line up'
            fb, fv = b.score > thr, d.score > thr
            ok = np.isfinite(b.score) & np.isfinite(d.score)
            dif = (d.score - b.score).abs()[ok]
            t = d.person.isin(TEST_PERSONS) & np.isfinite(d.score); y = d.incorrect[t]; p = fv[t]
            rows.append(dict(exercise=f'Ex{ex} {EXERCISES[ex]}', validated=cfg['exercises'][str(ex)].get('validated', False),
                             variant=v, reps=len(d), flips=int((fb != fv)[ok].sum()), flips_pct=round(100 * float((fb != fv)[ok].mean()), 1),
                             score_change_med=round(float(dif.median()), 3), score_change_p90=round(float(dif.quantile(0.9)), 3),
                             sens=round(float((p & (y == 1)).sum() / max(1, (y == 1).sum())), 2),
                             spec=round(float((~p & (y == 0)).sum() / max(1, (y == 0).sum())), 2)))
    df = pd.DataFrame(rows)
    out = df.to_markdown(index=False)
    open(os.path.join(REPO, 'runs', 'eval', 'frozen_flags.md'), 'w', encoding='utf-8').write(out + '\n')
    print(out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
