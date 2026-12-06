"""Synthetic-data tests for eval/e3_fisher.py and eval/e3_paired.py."""
import os, sys
import numpy as np, pandas as pd, pytest
from scipy import stats

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'eval'))
import e3_fisher  # noqa: E402
import e3_paired  # noqa: E402
from formcheck.metrics import within_person_auroc  # noqa: E402


def test_table_orientation():
    viol = [1, 1, 1, 0, 1, 0, 0, 0]
    inc = [1, 1, 1, 1, 0, 0, 0, 0]
    assert e3_fisher.table_2x2(viol, inc).tolist() == [[3, 1], [1, 3]]


def test_fisher_known_p():
    # Fisher's tea-tasting table: two-sided p = 34/70
    t = e3_fisher.table_2x2([1, 1, 1, 0, 1, 0, 0, 0], [1, 1, 1, 1, 0, 0, 0, 0])
    odds, p = stats.fisher_exact(t, alternative='two-sided')
    assert p == pytest.approx(34 / 70)
    assert odds == pytest.approx(9.0)


def test_holm():
    adj = e3_fisher.holm([0.01, 0.04, 0.03, 0.5])
    assert np.allclose(adj, [0.04, 0.09, 0.09, 0.5])
    assert np.allclose(e3_fisher.holm([0.5, 0.6]), [1.0, 1.0])


def test_cmh_single_stratum_equals_scaled_pearson():
    t = np.array([[10, 5], [3, 12]])
    chi2 = stats.chi2_contingency(t, correction=False)[0]
    n = t.sum()
    r = e3_fisher.cmh_test([t])
    assert r['stat'] == pytest.approx(chi2 * (n - 1) / n)
    assert r['or_mh'] == pytest.approx(10 * 12 / (5 * 3))


def test_cmh_hand_computed_two_strata():
    t1, t2 = np.array([[2, 1], [1, 2]]), np.array([[3, 0], [1, 2]])
    # stratum 1: E=1.5, V=9*9/(36*5)=0.45 ; stratum 2: E=2, V=3*3*4*2/(36*5)=0.4
    stat = (2 - 1.5 + 3 - 2) ** 2 / (0.45 + 0.4)
    r = e3_fisher.cmh_test([t1, t2, np.array([[1, 0], [0, 0]])])  # n=1 stratum is skipped
    assert r['n_strata_used'] == 2
    assert r['stat'] == pytest.approx(stat)
    assert r['p'] == pytest.approx(stats.chi2.sf(stat, 1))


def _synthetic(seed=0, persons=range(1, 11)):
    rng = np.random.default_rng(seed)
    rows = []
    for ex in range(1, 7):
        for p in persons:
            for k in range(12):
                inc = int(k % 3 == 0)
                rows.append(dict(video=f'V{p}_{ex}', start=k * 100, end=k * 100 + 90, ex=ex, person=p,
                                 incorrect=inc, s=inc * 1.0 + rng.normal(0, 1)))
    return pd.DataFrame(rows)


def test_fisher_for_input_synthetic(monkeypatch):
    rules = {ex: dict(name=f'r{ex}', kind='literature', threshold=0.5, score=lambda r: r['s']) for ex in range(1, 7)}
    monkeypatch.setattr(e3_fisher, 'RULES', rules)
    df = _synthetic()
    res = e3_fisher.fisher_for_input(df)
    r = res['Ex6 squat']
    test = df[(df.ex == 6) & df.person.isin(range(4, 11))]
    t = e3_fisher.table_2x2(test.s.values > 0.5, test.incorrect.values)
    assert r['table'] == t.tolist()
    assert r['p'] == pytest.approx(stats.fisher_exact(t)[1])
    assert r['n_test'] == len(test)
    assert r['p_holm'] >= r['p']
    assert r['supported'] == (r['p'] < 0.05 and r['rate_incorrect'] > r['rate_correct'])


def test_paired_identical_inputs_zero(monkeypatch):
    monkeypatch.setattr(e3_paired, 'rule_scores', lambda d, ex: d['s'].values.astype(float))
    df = _synthetic(1)
    shuffled = df.sample(frac=1, random_state=3)  # row order must not matter
    res, n = e3_paired.compare(df, shuffled, n=200, seed=0)
    assert n == int(df.person.isin(range(4, 11)).sum())
    for k, v in res.items():
        assert v['diff'] == 0.0
        assert v['ci'] == [0.0, 0.0]


def test_paired_point_estimate_matches_metric(monkeypatch):
    monkeypatch.setattr(e3_paired, 'rule_scores', lambda d, ex: d['s'].values.astype(float))
    a = _synthetic(2)
    b = a.copy(); b['s'] = -b['s']
    res, _ = e3_paired.compare(a, b, n=200, seed=0)
    t = a[(a.ex == 3) & a.person.isin(range(4, 11))]
    w = within_person_auroc(t.incorrect.values, t.s.values, t.person.values)
    assert res[3]['auroc_a'] == pytest.approx(w)
    assert res[3]['auroc_b'] == pytest.approx(1 - w)
    assert res[3]['ci'][0] <= res[3]['diff'] <= res[3]['ci'][1]


def test_align_rejects_mismatched_rows():
    a = _synthetic(0)
    b = a.copy(); b.loc[b.index[-1], 'end'] += 1
    with pytest.raises(ValueError):
        e3_paired.align(a, b)
    c = a.copy(); c.loc[c.index[-1], 'incorrect'] = 1 - c.loc[c.index[-1], 'incorrect']
    with pytest.raises(ValueError):
        e3_paired.align(a, c)
