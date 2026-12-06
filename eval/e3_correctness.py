"""E3: per-rep correctness on test persons. Usage: python eval/e3_correctness.py FEATURES.pkl LABEL"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from formcheck.data import DEV_PERSONS, TEST_PERSONS, EXERCISES
from formcheck.rules import RULES, youden_threshold
from formcheck.metrics import within_person_auroc, pooled_auroc, subject_bootstrap_ci
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

SEED = 0


def feat_cols(d):
    return [c for c in d.columns if c.endswith(('_min', '_max', '_range')) or c == 'duration_s']


def ml_scores(train, test, kind):
    cols = [c for c in feat_cols(train) if train[c].notna().any()]
    model = (make_pipeline(SimpleImputer(), StandardScaler(), LogisticRegression(max_iter=2000, C=1.0))
             if kind == 'lr' else make_pipeline(SimpleImputer(), GradientBoostingClassifier(random_state=SEED)))
    model.fit(train[cols], train.incorrect)
    return model.predict_proba(test[cols])[:, 1]


def summarise(y, s, g):
    wp = within_person_auroc(y, s, g)
    lo, hi = subject_bootstrap_ci(within_person_auroc, y, s, g, n=2000, seed=SEED)
    return dict(within_auroc=round(wp, 3), ci=[round(lo, 3), round(hi, 3)], pooled_auroc=round(pooled_auroc(y, s), 3))


def main(path, label):
    df = pd.read_pickle(path)
    out = {}
    allrows = []
    for ex in range(1, 7):
        d = df[df.ex == ex].copy()
        dev, test = d[d.person.isin(DEV_PERSONS)], d[d.person.isin(TEST_PERSONS)]
        rule = RULES[ex]
        dev_s = dev.apply(lambda r: rule['score'](r), axis=1)
        test_s = test.apply(lambda r: rule['score'](r), axis=1).values
        thr_cal = youden_threshold(dev_s, dev.incorrect)
        thr = rule['threshold'] if rule['kind'] == 'literature' else thr_cal
        y, g = test.incorrect.values, test.person.values
        m = np.isfinite(test_s)
        res = {'n_test': int(len(test)), 'incorrect_rate': round(float(y.mean()), 3), 'rule': rule['name'],
               'rule_source': rule['source'], 'threshold_kind': rule['kind'], 'threshold': round(float(thr), 3),
               'calibrated_threshold': round(thr_cal, 3)}
        res['rule_auc'] = summarise(y[m], test_s[m], g[m])
        for name, t in [('deployed', thr), ('calibrated', thr_cal)]:
            pred = test_s > t
            res[f'sens_{name}'] = round(float((pred & (y == 1)).sum() / max(1, (y == 1).sum())), 3)
            res[f'spec_{name}'] = round(float((~pred & (y == 0)).sum() / max(1, (y == 0).sum())), 3)
        for kind in ('lr', 'gbm'):
            s_dev = ml_scores(dev, test, kind)
            res[f'ml_{kind}_devtrained'] = summarise(y, s_dev, g)
            loso = np.zeros(len(test))
            for p in TEST_PERSONS:
                tm = test.person.values == p
                if tm.sum() == 0:
                    continue
                tr = pd.concat([dev, test[~tm]])
                loso[tm] = ml_scores(tr, test[tm], kind)
            res[f'ml_{kind}_loso'] = summarise(y, loso, g)
        out[f'Ex{ex} {EXERCISES[ex]}'] = res
        allrows.append(pd.DataFrame({'ex': ex, 'y': y[m], 's': test_s[m], 'g': g[m]}))
    # mean of per-exercise within-person AUROC
    out['mean_rule_within_auroc'] = round(float(np.mean([v['rule_auc']['within_auroc'] for k, v in out.items() if k.startswith('Ex')])), 3)
    for k in ('ml_lr_loso', 'ml_gbm_loso', 'ml_lr_devtrained', 'ml_gbm_devtrained'):
        out[f'mean_{k}_within_auroc'] = round(float(np.mean([v[k]['within_auroc'] for kk, v in out.items() if kk.startswith('Ex')])), 3)
    os.makedirs('results', exist_ok=True)
    with open(f'results/e3_{label}.json', 'w', encoding='utf-8') as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
