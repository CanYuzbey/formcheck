"""Amendment 4, item 3b, DEV PERSONS ONLY: inspect the dev-trained logistic regression baseline (same pipeline as
eval/e3_correctness.py) to look for hand-written rules. The model is used for inspection only; it is not deployed.
Usage: python eval/a4_arm_lr_dev.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from a4_lib import *
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer


def feat_cols(d):
    c = [c for c in d.columns if c.endswith(('_min', '_max', '_range')) or c == 'duration_s']
    return [x for x in c if d[x].notna().any()]


def fit_lr(d, cols, penalty='l2', C=1.0):
    lr = LogisticRegression(max_iter=5000, C=C, penalty=penalty, solver='liblinear' if penalty == 'l1' else 'lbfgs')
    m = make_pipeline(SimpleImputer(), StandardScaler(), lr).fit(d[cols], d.incorrect)
    return m, pd.Series(lr.coef_[0], index=cols)


if __name__ == '__main__':
    pd.set_option('display.width', 250)
    for ex in (1, 2):
        coefs = {}
        for inp in ['mocap_3d', 'mocap2d_c17', 'mp_c17', 'mp_c18']:
            d = load(inp, DEV_PERSONS); d = d[d.ex == ex]
            cols = feat_cols(d)
            _, c = fit_lr(d, cols); coefs[inp] = c
            # leave-one-dev-person-out AUROC of the full model
            a = []
            for held in DEV_PERSONS:
                m, _ = fit_lr(d[d.person != held], cols)
                te = d[d.person == held]
                a.append(within_person_auroc(te.incorrect, m.predict_proba(te[cols])[:, 1], te.person))
            _, c1 = fit_lr(d, cols, 'l1', 0.1)
            print(f"\n== Ex{ex} {inp}: {len(cols)} features; LOPO AUROC of the full LR per held-out dev person: {[round(x, 2) for x in a]}")
            print('   L1 (C=0.1) non-zero:', {k: round(v, 2) for k, v in c1[c1 != 0].sort_values(key=abs, ascending=False).items()})
        T = pd.DataFrame(coefs)
        T['mean_abs'] = T.abs().mean(axis=1)
        T['same_sign'] = (np.sign(T[list(coefs)]).abs().sum(axis=1) == np.sign(T[list(coefs)]).sum(axis=1).abs())
        print(f'\nEx{ex}: standardised coefficients (positive = more likely incorrect), top 18 by mean |coef|')
        print(T.sort_values('mean_abs', ascending=False).head(18).round(2).to_string())
