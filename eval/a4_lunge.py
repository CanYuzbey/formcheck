"""Amendment 4, item 2: candidate lunge rule front_knee_over_ankle vs the frozen rear_knee_90. EXPLORATORY: designed
after the original test results were known (docs/prereg.md, Amendment 4). Spec frozen there before the test run.

  python eval/a4_lunge.py dev    # smoke test on dev persons (in-sample, for debugging only)
  python eval/a4_lunge.py test   # the single test-person run

Candidate score (higher = worse): front-shin lean = the smaller of the two legs' maximum shank angle from vertical
during the rep (deg). The rear shank goes to about horizontal in a lunge, so the smaller value is the front leg; no
left/right annotation is needed. Threshold: Youden on dev persons (2 and 3) of the same input.
Secondary arm: the same score minus the per-video baseline of the first 3 reps in time (item 1)."""
import sys, os, json
from scipy import stats
sys.path.insert(0, os.path.dirname(__file__))
from a4_lib import *
from e3_fisher import table_2x2, cmh_test

EX, K = 5, 3


def front_shin(df):
    return df[['w_tibia_lean_max', 'o_tibia_lean_max']].min(axis=1).astype(float)


def block(y, g, s_old, s_new, t_old, t_new, persons):
    p_old, p_new = s_old > t_old, s_new > t_new
    one = np.ones(len(persons), int)

    def stat(cnt):
        w = weights(g, persons, cnt)
        a0, b0 = w_sens_spec(y, p_old, w); a1, b1 = w_sens_spec(y, p_new, w)
        u0, u1 = w_wp_auroc(y, s_old, g, persons, cnt), w_wp_auroc(y, s_new, g, persons, cnt)
        return dict(auroc_old=u0, auroc_new=u1, d_auroc=u1 - u0, sens_old=a0, spec_old=b0, sens_new=a1, spec_new=b1,
                    d_J=(a1 + b1) - (a0 + b0))
    pt = stat(one)
    t = table_2x2(p_new, y)
    odds, p = stats.fisher_exact(t, alternative='two-sided')
    cmh = cmh_test([table_2x2(p_new[g == q], y[g == q]) for q in persons])
    r = {k: round(float(v), 3) for k, v in pt.items()}
    r.update(n=int(len(y)), n_incorrect=int(y.sum()), n_persons_both_classes=int(sum(len(set(y[g == q])) == 2 for q in persons)),
             thr_old=round(float(t_old), 3), thr_new=round(float(t_new), 3), ci=person_boot(persons, stat),
             fisher_table=t.tolist(), fisher_or=('inf' if np.isinf(odds) else None if np.isnan(odds) else round(float(odds), 2)), fisher_p=float(p),
             supported=bool(p < 0.05 and t[0, 0] / max(1, t[:, 0].sum()) > t[0, 1] / max(1, t[:, 1].sum())),
             cmh_or=('inf' if np.isinf(cmh['or_mh']) else None if np.isnan(cmh['or_mh']) else round(cmh['or_mh'], 2)), cmh_p=cmh['p'])
    return r


def run(which):
    out = {}
    for inp in INPUTS:
        dev = load(inp, DEV_PERSONS); dev = dev[dev.ex == EX].copy()
        ev = dev.copy() if which == 'dev' else load(inp, TEST_PERSONS)
        ev = ev[ev.ex == EX].copy()
        dev['old'], ev['old'] = dev.score, ev.score
        dev['score'], ev['score'] = front_shin(dev), front_shin(ev)   # add_baseline works on column 'score'
        persons = np.array(sorted(set(ev.person)))
        t_new = youden_threshold(dev.score, dev.incorrect)
        m = (np.isfinite(ev.score) & np.isfinite(ev.old)).values
        e = ev[m]
        out[f'fixed|{inp}'] = block(e.incorrect.values, e.person.values, e.old.values, e.score.values, 0.0, t_new, persons)
        # secondary: per-video baseline on the candidate score; 'old' = candidate with fixed threshold, same reps
        db, eb = add_baseline(dev, K, 'time'), add_baseline(ev, K, 'time')
        dfit = db[~db.is_cal & np.isfinite(db.shifted)]
        t_shift = youden_threshold(dfit.shifted, dfit.incorrect)
        e2 = eb[~eb.is_cal & np.isfinite(eb.shifted)]
        out[f'baseline|{inp}'] = block(e2.incorrect.values, e2.person.values, e2.score.values, e2.shifted.values, t_new, t_shift, persons)
    return out


def fmt(v, c):
    return f'{v:.2f} [{c[0]:.2f}, {c[1]:.2f}]' if c[0] is not None else f'{v:.2f} [n/a]'


def fp(p):
    return '<0.001' if p < 0.001 else f'{p:.3f}'


def markdown(out, which):
    L = [f'# Amendment 4, item 2: lunge rule front_knee_over_ankle ({which} persons), EXPLORATORY', '',
         'Designed after the original test results were known. The frozen results in results/SUMMARY.md are unchanged.',
         'old = frozen rear_knee_90 (literature threshold 90 deg); new = front-shin lean, threshold fitted on dev persons 2 and 3. '
         'Same reps for both. 95% CI: person bootstrap, 2,000 resamples, seed 0.', '',
         '## Fixed threshold (primary arm)', '',
         '| input | reps (incorrect) | within-person AUROC old | within-person AUROC new | difference [95% CI] | sens / spec old | sens new | spec new | threshold new (deg) | Fisher OR, p | supported | CMH OR, p |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for inp in INPUTS:
        r = out[f'fixed|{inp}']; c = r['ci']
        L.append(f"| {inp} | {r['n']} ({r['n_incorrect']}) | {fmt(r['auroc_old'], c['auroc_old'])} | {fmt(r['auroc_new'], c['auroc_new'])} | "
                 f"{fmt(r['d_auroc'], c['d_auroc'])} | {r['sens_old']:.2f} / {r['spec_old']:.2f} | {fmt(r['sens_new'], c['sens_new'])} | "
                 f"{fmt(r['spec_new'], c['spec_new'])} | {r['thr_new']:.1f} | {r['fisher_or']}, {fp(r['fisher_p'])} | {'yes' if r['supported'] else 'no'} | {r['cmh_or']}, {fp(r['cmh_p'])} |")
    L += ['', '## New rule with per-video baseline of the first 3 reps (secondary arm)', '',
          'before = new rule with the fixed threshold; after = new rule minus the per-video baseline. Calibration reps removed from both.', '',
          '| input | reps (incorrect) | sens / spec before | sens / spec after | delta J [95% CI] | within-person AUROC before / after |', '|---|---|---|---|---|---|']
    for inp in INPUTS:
        r = out[f'baseline|{inp}']; c = r['ci']
        L.append(f"| {inp} | {r['n']} ({r['n_incorrect']}) | {r['sens_old']:.2f} / {r['spec_old']:.2f} | {r['sens_new']:.2f} / {r['spec_new']:.2f} | "
                 f"{fmt(r['d_J'], c['d_J'])} | {r['auroc_old']:.2f} / {r['auroc_new']:.2f} |")
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    which = sys.argv[1]
    assert which in ('dev', 'test')
    out = run(which)
    d = os.path.join(ROOT, 'results', 'amendment4'); os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, f'lunge_{which}.json'), 'w', encoding='utf-8'), indent=1)
    open(os.path.join(d, f'lunge_{which}.md'), 'w', encoding='utf-8').write(markdown(out, which))
    print(markdown(out, which))
