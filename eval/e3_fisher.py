"""E3 rule-level claims (pre-registered, docs/prereg.md "Rule-level claims").

For each input and exercise: deployed threshold exactly as eval/e3_correctness.py (literature value if
kind == 'literature', else Youden on dev persons of that input). On test persons, 2x2 table
violation (score > threshold) x incorrect; two-sided Fisher exact test; Holm adjustment across the 6 exercises
of each input; supported = p < 0.05 and violation rate in incorrect reps > in correct reps (prereg rule, raw p).

Sensitivity analysis (not pre-registered): reps are clustered in persons, which Fisher ignores, so a
Cochran-Mantel-Haenszel test stratified by person is also reported.

Usage: python eval/e3_fisher.py
"""
import sys, os, json
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from formcheck.data import DEV_PERSONS, TEST_PERSONS, EXERCISES
from formcheck.rules import RULES, youden_threshold

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
INPUTS = {'mocap3d': 'mocap_3d', 'mocap2d_c17': 'mocap2d_c17', 'mocap2d_c18': 'mocap2d_c18',
          'mp_c17': 'mp_c17', 'mp_c18': 'mp_c18'}


def feature_path(label):
    return os.path.join(REPO, 'results', 'cache', f'features_{INPUTS[label]}.pkl')


def rule_scores(d, ex):
    rule = RULES[ex]
    return d.apply(lambda r: rule['score'](r), axis=1).values.astype(float)


def deployed_threshold(df, ex):
    """Same as eval/e3_correctness.py: literature threshold, else Youden on dev persons."""
    d = df[df.ex == ex]
    dev = d[d.person.isin(DEV_PERSONS)]
    rule = RULES[ex]
    thr_cal = youden_threshold(rule_scores(dev, ex), dev.incorrect)
    return (float(rule['threshold']) if rule['kind'] == 'literature' else thr_cal), thr_cal


def table_2x2(viol, incorrect):
    """[[viol & incorrect, viol & correct], [no-viol & incorrect, no-viol & correct]]."""
    v, y = np.asarray(viol, bool), np.asarray(incorrect).astype(int) == 1
    return np.array([[(v & y).sum(), (v & ~y).sum()], [(~v & y).sum(), (~v & ~y).sum()]], dtype=int)


def holm(pvals):
    """Holm step-down adjusted p-values (same order as input)."""
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    running = 0.0
    for k, i in enumerate(order):
        running = max(running, (m - k) * p[i])
        adj[i] = min(1.0, running)
    return adj


def cmh_test(tables):
    """Cochran-Mantel-Haenszel test of conditional independence over 2x2 strata (no continuity correction).
    tables: iterable of 2x2 arrays [[a, b], [c, d]]. Strata with n < 2 carry no information and are skipped.
    Returns dict(stat, p, or_mh, n_strata_used)."""
    num = var = 0.0
    r_num = r_den = 0.0
    used = 0
    for t in tables:
        t = np.asarray(t, float)
        n = t.sum()
        if n < 2:
            continue
        a, b, c, d = t[0, 0], t[0, 1], t[1, 0], t[1, 1]
        r1, r2, c1, c2 = a + b, c + d, a + c, b + d
        num += a - r1 * c1 / n
        var += r1 * r2 * c1 * c2 / (n * n * (n - 1))
        r_num += a * d / n
        r_den += b * c / n
        used += 1
    if var <= 0:
        return dict(stat=float('nan'), p=float('nan'), or_mh=float('nan'), n_strata_used=used)
    stat = num * num / var
    or_mh = r_num / r_den if r_den > 0 else (float('inf') if r_num > 0 else float('nan'))
    return dict(stat=float(stat), p=float(stats.chi2.sf(stat, 1)), or_mh=float(or_mh), n_strata_used=used)


def jnum(x, nd=4):
    x = float(x)
    if np.isnan(x):
        return None
    if np.isinf(x):
        return 'inf' if x > 0 else '-inf'
    return round(x, nd)


def fisher_for_input(df):
    rows = {}
    for ex in range(1, 7):
        thr, thr_cal = deployed_threshold(df, ex)
        test = df[(df.ex == ex) & df.person.isin(TEST_PERSONS)]
        s = rule_scores(test, ex)
        y = test.incorrect.values.astype(int)
        n_nonfinite = int((~np.isfinite(s)).sum())
        viol = s > thr  # NaN -> not a violation, same as sens/spec in e3_correctness.py
        t = table_2x2(viol, y)
        odds, p = stats.fisher_exact(t, alternative='two-sided')
        rate_inc = t[0, 0] / max(1, t[:, 0].sum())
        rate_cor = t[0, 1] / max(1, t[:, 1].sum())
        strata = [table_2x2(viol[test.person.values == g], y[test.person.values == g])
                  for g in sorted(set(test.person.values))]
        cmh = cmh_test(strata)
        rows[ex] = dict(exercise=EXERCISES[ex], rule=RULES[ex]['name'], threshold_kind=RULES[ex]['kind'],
                        threshold=float(thr), n_test=int(len(test)), n_nonfinite_score=n_nonfinite,
                        table=t.tolist(), viol_incorrect=int(t[0, 0]), n_incorrect=int(t[:, 0].sum()),
                        viol_correct=int(t[0, 1]), n_correct=int(t[:, 1].sum()),
                        rate_incorrect=float(rate_inc), rate_correct=float(rate_cor),
                        odds_ratio=float(odds), p=float(p), cmh=cmh)
    adj = holm([rows[ex]['p'] for ex in range(1, 7)])
    out = {}
    for k, ex in enumerate(range(1, 7)):
        r = rows[ex]
        r['p_holm'] = float(adj[k])
        r['supported'] = bool(r['p'] < 0.05 and r['rate_incorrect'] > r['rate_correct'])
        r['supported_holm'] = bool(r['p_holm'] < 0.05 and r['rate_incorrect'] > r['rate_correct'])
        # direction for CMH from the Mantel-Haenszel common OR (pooled rates can point the other way)
        r['supported_cmh'] = bool(np.isfinite(r['cmh']['p']) and r['cmh']['p'] < 0.05 and r['cmh']['or_mh'] > 1)
        out[f'Ex{ex} {EXERCISES[ex]}'] = r
    return out


def to_json(res):
    def conv(v):
        if isinstance(v, dict):
            return {k: conv(x) for k, x in v.items()}
        if isinstance(v, list):
            return [conv(x) for x in v]
        if isinstance(v, (bool, np.bool_)):
            return bool(v)
        if isinstance(v, (int, np.integer)):
            return int(v)
        if isinstance(v, (float, np.floating)):
            return jnum(v)
        return v
    return conv(res)


def fmt_p(p):
    return f'{p:.2g}' if p < 0.001 else f'{p:.3f}'


def fmt_or(o):
    return 'inf' if np.isinf(o) else f'{o:.2f}'


def markdown(allres):
    L = ['# E3 rule-level claims: Fisher exact test (pre-registered) and CMH by person (sensitivity)', '',
         'Test persons 4-10. Violation = rule score > deployed threshold (literature value, or Youden threshold '
         'fitted on dev persons 1-3 of the same input, exactly as eval/e3_correctness.py). '
         'Two-sided Fisher exact test on the pooled 2x2 table; Holm adjustment across the 6 exercises of each input. '
         '"Supported" = p < 0.05 and violation rate in incorrect reps > in correct reps (pre-registered rule, raw p). '
         'CMH = Cochran-Mantel-Haenszel test stratified by person, no continuity correction '
         '(sensitivity analysis for clustering of reps in persons; not pre-registered); "by CMH" counts = CMH p < 0.05 and '
         'Mantel-Haenszel OR > 1.', '']
    for label, res in allres.items():
        L += [f'## {label}', '',
              '| Exercise | rule (kind) | thr | viol/incorrect | viol/correct | rate inc | rate cor | OR | p | p Holm | supported | CMH OR | CMH p |',
              '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
        for k, r in res.items():
            L.append(f"| {k} | {r['rule']} ({r['threshold_kind']}) | {r['threshold']:.3f} | {r['viol_incorrect']}/{r['n_incorrect']} | "
                     f"{r['viol_correct']}/{r['n_correct']} | {r['rate_incorrect']:.2f} | {r['rate_correct']:.2f} | {fmt_or(r['odds_ratio'])} | "
                     f"{fmt_p(r['p'])} | {fmt_p(r['p_holm'])} | {'yes' if r['supported'] else 'no'} | "
                     f"{fmt_or(r['cmh']['or_mh'])} | {fmt_p(r['cmh']['p'])} |")
        n_sup = sum(r['supported'] for r in res.values())
        n_holm = sum(r['supported_holm'] for r in res.values())
        n_cmh = sum(r['supported_cmh'] for r in res.values())
        L += ['', f'Supported: {n_sup}/6 (raw p), {n_holm}/6 after Holm, {n_cmh}/6 by CMH.', '']
    return '\n'.join(L)


def main():
    allres = {}
    for label in INPUTS:
        df = pd.read_pickle(feature_path(label))
        allres[label] = fisher_for_input(df)
        # cross-check against eval/e3_correctness.py output (threshold and deployed sensitivity)
        e3p = os.path.join(REPO, 'results', f'e3_{label}.json')
        if os.path.exists(e3p):
            e3 = json.load(open(e3p, encoding='utf-8'))
            for k, r in allres[label].items():
                sens = round(r['viol_incorrect'] / max(1, r['n_incorrect']), 3)
                spec = round(1 - r['viol_correct'] / max(1, r['n_correct']), 3)
                if (round(r['threshold'], 3) != e3[k]['threshold'] or sens != e3[k]['sens_deployed']
                        or spec != e3[k]['spec_deployed']):
                    print(f'WARNING {label} {k}: mismatch with results/e3_{label}.json '
                          f"(thr {r['threshold']:.3f} vs {e3[k]['threshold']}, sens {sens} vs {e3[k]['sens_deployed']}, "
                          f"spec {spec} vs {e3[k]['spec_deployed']})")
    with open(os.path.join(REPO, 'results', 'e3_fisher.json'), 'w', encoding='utf-8') as fh:
        json.dump(to_json(allres), fh, indent=1, ensure_ascii=False)
    md = markdown(allres)
    with open(os.path.join(REPO, 'results', 'e3_fisher.md'), 'w', encoding='utf-8') as fh:
        fh.write(md + '\n')
    print(md)


if __name__ == '__main__':
    main()
