"""E3 paired comparison between inputs (EXPLORATORY, not pre-registered).

Difference in within-person AUROC of the rule score between two inputs evaluated on the same test reps
(persons 4-10). 95% CI from a person bootstrap (2,000 resamples, seed 0): persons are resampled once per
replicate and the same resampled persons are used for both inputs and for all 6 exercises, so the CI of the
mean over the 6 exercises is coherent. Rows of the two feature tables are matched on (video, start, end).

Usage: python eval/e3_paired.py
"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from formcheck.data import TEST_PERSONS, EXERCISES
from formcheck.metrics import within_person_auroc
from e3_fisher import REPO, feature_path, rule_scores

N_BOOT, SEED = 2000, 0
PAIRS = [('mp_c17', 'mocap2d_c17'), ('mp_c18', 'mocap2d_c18'), ('mocap2d_c17', 'mocap3d'), ('mocap2d_c18', 'mocap3d')]
KEY = ['video', 'start', 'end']


def align(da, db):
    """Return the two tables restricted to test persons, in the same row order, after checking that
    (video, start, end) match one-to-one and that ex, person, incorrect agree."""
    da = da[da.person.isin(TEST_PERSONS)]
    db = db[db.person.isin(TEST_PERSONS)]
    for d, n in ((da, 'a'), (db, 'b')):
        if d.duplicated(KEY).any():
            raise ValueError(f'duplicate (video, start, end) in table {n}')
    if len(da) != len(db):
        raise ValueError(f'row counts differ: {len(da)} vs {len(db)}')
    m = da.reset_index(drop=True).reset_index().merge(db.reset_index(drop=True).reset_index(), on=KEY,
                                                       how='inner', suffixes=('_a', '_b'), validate='one_to_one')
    if len(m) != len(da):
        raise ValueError(f'only {len(m)} of {len(da)} rows match on (video, start, end)')
    for c in ('ex', 'person', 'incorrect'):
        if not (m[f'{c}_a'].values == m[f'{c}_b'].values).all():
            raise ValueError(f'column {c} differs between matched rows')
    a = da.reset_index(drop=True).iloc[m['index_a'].values].reset_index(drop=True)
    b = db.reset_index(drop=True).iloc[m['index_b'].values].reset_index(drop=True)
    return a, b


def person_contrib(y, s, g, persons):
    """Per-person (concordant-pair count, pair count) for within-person AUROC; ties count 0.5.
    Within-person AUROC of any multiset of persons = sum(num) / sum(den) over that multiset."""
    num = np.zeros(len(persons)); den = np.zeros(len(persons))
    for k, p in enumerate(persons):
        m = (g == p) & np.isfinite(s)
        pos, neg = s[m & (y == 1)], s[m & (y == 0)]
        if len(pos) and len(neg):
            d = pos[:, None] - neg[None, :]
            num[k] = (d > 0).sum() + 0.5 * (d == 0).sum()
            den[k] = d.size
    return num, den


def paired_bootstrap(per_ex, persons, n=N_BOOT, seed=SEED):
    """per_ex: {ex: (num_a, den_a, num_b, den_b)} arrays indexed like `persons`.
    Returns point estimates and bootstrap CIs per exercise and for the mean over exercises."""
    exs = sorted(per_ex)
    rng = np.random.default_rng(seed)
    picks = np.stack([rng.integers(0, len(persons), len(persons)) for _ in range(n)])  # once per replicate
    cnt = np.stack([np.bincount(p, minlength=len(persons)) for p in picks]).astype(float)  # n x persons
    res, boot_d = {}, {}
    for ex in exs:
        na, da, nb, db = per_ex[ex]
        with np.errstate(invalid='ignore', divide='ignore'):
            auc_a = na.sum() / da.sum(); auc_b = nb.sum() / db.sum()
            ba = (cnt @ na) / (cnt @ da); bb = (cnt @ nb) / (cnt @ db)
        d = ba - bb
        boot_d[ex] = d
        ok = np.isfinite(d)
        res[ex] = dict(auroc_a=float(auc_a), auroc_b=float(auc_b), diff=float(auc_a - auc_b),
                       ci=[float(np.quantile(d[ok], 0.025)), float(np.quantile(d[ok], 0.975))],
                       frac_lt0=float((d[ok] < 0).mean()), frac_gt0=float((d[ok] > 0).mean()), n_valid=int(ok.sum()))
    D = np.stack([boot_d[ex] for ex in exs], axis=1)
    ok = np.isfinite(D).all(axis=1)
    md = D[ok].mean(axis=1)
    mean_a = float(np.mean([res[ex]['auroc_a'] for ex in exs])); mean_b = float(np.mean([res[ex]['auroc_b'] for ex in exs]))
    res['mean'] = dict(auroc_a=mean_a, auroc_b=mean_b, diff=mean_a - mean_b,
                       ci=[float(np.quantile(md, 0.025)), float(np.quantile(md, 0.975))],
                       frac_lt0=float((md < 0).mean()), frac_gt0=float((md > 0).mean()), n_valid=int(ok.sum()))
    return res


def compare(da, db, n=N_BOOT, seed=SEED):
    a, b = align(da, db)
    persons = np.array(sorted(set(a.person.values)))
    per_ex = {}
    for ex in range(1, 7):
        ma = (a.ex == ex).values
        y, g = a.incorrect.values[ma].astype(int), a.person.values[ma]
        sa, sb = rule_scores(a[ma], ex), rule_scores(b[ma], ex)
        na, dna = person_contrib(y, sa, g, persons)
        nb, dnb = person_contrib(y, sb, g, persons)
        # sanity: point estimate equals formcheck.metrics.within_person_auroc
        fa = np.isfinite(sa)
        assert np.isclose(na.sum() / dna.sum(), within_person_auroc(y[fa], sa[fa], g[fa]))
        per_ex[ex] = (na, dna, nb, dnb)
    return paired_bootstrap(per_ex, persons, n=n, seed=seed), int(len(a))


def main():
    tables, out = {}, {}
    L = ['# E3 paired input comparison (EXPLORATORY, not pre-registered)', '',
         'Difference in within-person AUROC of the rule score between two inputs on the same test reps (persons 4-10; '
         'rows matched on video, start, end). 95% CI: person bootstrap, 2,000 resamples, seed 0; persons resampled once '
         'per replicate and shared by both inputs and all 6 exercises. "boot <0 / >0" = share of replicates with difference '
         'below / above 0 (descriptive, not a test).', '']
    for A, B in PAIRS:
        for lab in (A, B):
            if lab not in tables:
                tables[lab] = pd.read_pickle(feature_path(lab))
        res, nrows = compare(tables[A], tables[B])
        key = f'{A} - {B}'
        out[key] = dict(n_matched_rows=nrows, **{(f'Ex{ex} {EXERCISES[ex]}' if ex != 'mean' else 'mean_of_6'): v for ex, v in res.items()})
        L += [f'## {key}  ({nrows} matched test reps)', '',
              f'| Exercise | AUROC {A} | AUROC {B} | difference | 95% CI | boot <0 / >0 |', '|---|---|---|---|---|---|']
        for ex, v in res.items():
            name = f'Ex{ex} {EXERCISES[ex]}' if ex != 'mean' else '**Mean of 6**'
            L.append(f"| {name} | {v['auroc_a']:.3f} | {v['auroc_b']:.3f} | {v['diff']:+.3f} | "
                     f"[{v['ci'][0]:+.3f}, {v['ci'][1]:+.3f}] | {v['frac_lt0']:.3f} / {v['frac_gt0']:.3f} |")
        L.append('')

    def rnd(v):
        if isinstance(v, dict):
            return {k: rnd(x) for k, x in v.items()}
        if isinstance(v, list):
            return [rnd(x) for x in v]
        if isinstance(v, float):
            return round(v, 4)
        return v
    with open(os.path.join(REPO, 'results', 'e3_paired.json'), 'w', encoding='utf-8') as fh:
        json.dump(rnd(out), fh, indent=1, ensure_ascii=False)
    md = '\n'.join(L)
    with open(os.path.join(REPO, 'results', 'e3_paired.md'), 'w', encoding='utf-8') as fh:
        fh.write(md + '\n')
    print(md)


if __name__ == '__main__':
    main()
