"""Amendment 4, item 3b: two single-feature rules suggested by inspecting the dev-trained regression (dev persons only).
EXPLORATORY (docs/prereg.md, Amendment 4.7). Spec frozen there before the test run.

  python eval/a4_arm.py dev    # smoke test (in-sample)
  python eval/a4_arm.py test   # the single test-person run

Candidate D, arm abduction `body_line_max`: score = maximum working-side shoulder-hip-ankle angle in the rep (deg).
Candidate E, arm VW `not_rushed`: score = minus rep duration (s), from the annotated rep boundaries.
Threshold: Youden on dev persons, per input. Compared with the frozen rule on the same reps.
Secondary arm: candidate minus the per-video baseline of the first 3 reps in time (as in 4.1)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from a4_lib import *
from a4_lunge import block, fmt, fp

CAND = {1: ('D body_line_max', lambda d: d.w_bodyline_max.astype(float)),
        2: ('E not_rushed', lambda d: -d.duration_s.astype(float))}
K = 3


def run(which):
    out = {}
    for ex, (name, f) in CAND.items():
        for inp in INPUTS:
            dev = load(inp, DEV_PERSONS); dev = dev[dev.ex == ex].copy()
            ev = dev.copy() if which == 'dev' else (lambda t: t[t.ex == ex].copy())(load(inp, TEST_PERSONS))
            t_old = youden_threshold(dev.score, dev.incorrect)          # frozen rule, frozen procedure
            dev['old'], ev['old'] = dev.score, ev.score
            dev['score'], ev['score'] = f(dev), f(ev)
            t_new = youden_threshold(dev.score, dev.incorrect)
            persons = np.array(sorted(set(ev.person)))
            e = ev[np.isfinite(ev.score) & np.isfinite(ev.old)]
            out[f'Ex{ex}|fixed|{inp}'] = block(e.incorrect.values, e.person.values, e.old.values, e.score.values, t_old, t_new, persons)
            db, eb = add_baseline(dev, K, 'time'), add_baseline(ev, K, 'time')
            dfit = db[~db.is_cal & np.isfinite(db.shifted)]
            t_shift = youden_threshold(dfit.shifted, dfit.incorrect)
            e2 = eb[~eb.is_cal & np.isfinite(eb.shifted)]
            out[f'Ex{ex}|baseline|{inp}'] = block(e2.incorrect.values, e2.person.values, e2.score.values, e2.shifted.values, t_new, t_shift, persons)
            e3 = e2[np.isfinite(e2.old)]
            out[f'Ex{ex}|baseline_vs_frozen|{inp}'] = block(e3.incorrect.values, e3.person.values, e3.old.values, e3.shifted.values, t_old, t_shift, persons)
    return out


def markdown(out, which):
    L = [f'# Amendment 4, item 3b: arm abduction and arm VW candidates ({which} persons), EXPLORATORY', '',
         'Designed after the original test results were known, from an inspection of the dev-trained regression on dev '
         'persons. The frozen results in results/SUMMARY.md are unchanged. old = frozen rule with its dev-fitted threshold; '
         'new = candidate with its dev-fitted threshold; same reps. 95% CI: person bootstrap, 2,000 resamples, seed 0.', '']
    for ex, (name, _) in CAND.items():
        L += [f'## Ex{ex} {EXERCISES[ex]}: candidate {name}', '', '### Fixed threshold (primary arm)', '',
              '| input | reps (incorrect) | within-person AUROC old | within-person AUROC new | difference [95% CI] | sens / spec old | sens new | spec new | threshold new | Fisher OR, p | supported | CMH OR, p |',
              '|---|---|---|---|---|---|---|---|---|---|---|---|']
        for inp in INPUTS:
            r = out[f'Ex{ex}|fixed|{inp}']; c = r['ci']
            L.append(f"| {inp} | {r['n']} ({r['n_incorrect']}) | {fmt(r['auroc_old'], c['auroc_old'])} | {fmt(r['auroc_new'], c['auroc_new'])} | "
                     f"{fmt(r['d_auroc'], c['d_auroc'])} | {r['sens_old']:.2f} / {r['spec_old']:.2f} | {fmt(r['sens_new'], c['sens_new'])} | "
                     f"{fmt(r['spec_new'], c['spec_new'])} | {r['thr_new']:.2f} | {r['fisher_or']}, {fp(r['fisher_p'])} | {'yes' if r['supported'] else 'no'} | {r['cmh_or']}, {fp(r['cmh_p'])} |")
        L += ['', '### Candidate with per-video baseline of the first 3 reps (secondary arm)', '',
              'Reps after the 3 calibration reps of each video. frozen = frozen rule, fixed threshold; fixed = candidate, fixed threshold; '
              'baseline = candidate minus the per-video baseline.', '',
              '| input | reps (incorrect) | sens / spec frozen | sens / spec fixed | sens [95% CI] baseline | spec [95% CI] baseline | delta J baseline - frozen [95% CI] | delta J baseline - fixed [95% CI] | within-person AUROC frozen / fixed / baseline | AUROC baseline - frozen [95% CI] |',
              '|---|---|---|---|---|---|---|---|---|---|']
        for inp in INPUTS:
            r = out[f'Ex{ex}|baseline|{inp}']; c = r['ci']; q = out[f'Ex{ex}|baseline_vs_frozen|{inp}']; qc = q['ci']
            L.append(f"| {inp} | {q['n']} ({q['n_incorrect']}) | {q['sens_old']:.2f} / {q['spec_old']:.2f} | {r['sens_old']:.2f} / {r['spec_old']:.2f} | "
                     f"{fmt(q['sens_new'], qc['sens_new'])} | {fmt(q['spec_new'], qc['spec_new'])} | {fmt(q['d_J'], qc['d_J'])} | {fmt(r['d_J'], c['d_J'])} | "
                     f"{q['auroc_old']:.2f} / {r['auroc_old']:.2f} / {q['auroc_new']:.2f} | {fmt(q['d_auroc'], qc['d_auroc'])} |")
        L.append('')
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    which = sys.argv[1]
    assert which in ('dev', 'test')
    out = run(which)
    d = os.path.join(ROOT, 'results', 'amendment4')
    json.dump(out, open(os.path.join(d, f'arm_de_{which}.json'), 'w', encoding='utf-8'), indent=1)
    open(os.path.join(d, f'arm_de_{which}.md'), 'w', encoding='utf-8').write(markdown(out, which))
    print(markdown(out, which))
