"""Amendment 4, item 1: per-video baseline calibration vs the frozen fixed threshold. EXPLORATORY: designed after the
original test results were known (docs/prereg.md, Amendment 4). Spec frozen there before the test run.

  python eval/a4_calib.py dev    # smoke test: thresholds from dev, evaluated on dev (optimistic, for debugging only)
  python eval/a4_calib.py test   # the single test-person run

Per video, baseline = median frozen rule score of the first K=3 reps ('time': first in time, no labels; 'correct':
first reps labelled correct). Calibrated decision: score - baseline > t, t = Youden on dev persons (non-calibration
reps). 'Before' = frozen rule and frozen deployed threshold on the same evaluation reps (calibration reps removed)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from a4_lib import *

K = 3
PRIMARY = {1: 'mp_c17', 2: 'mp_c17', 3: 'mp_c17', 4: 'mp_c17', 5: 'mp_c18', 6: 'mp_c18'}  # demo SOURCE_CAMERA


def run(which):
    persons_eval = DEV_PERSONS if which == 'dev' else TEST_PERSONS
    out = {}
    for mode in ('time', 'correct'):
        for inp in INPUTS:
            dev_all = load(inp, DEV_PERSONS)
            ev_all = dev_all if which == 'dev' else load(inp, TEST_PERSONS)
            persons = np.array(sorted(set(ev_all.person)))
            per_ex = {}
            for ex in range(1, 7):
                dev = add_baseline(dev_all[dev_all.ex == ex], K, mode)
                ev = add_baseline(ev_all[ev_all.ex == ex], K, mode)
                dfit = dev[~dev.is_cal & np.isfinite(dev.shifted)]
                t_cal = youden_threshold(dfit.shifted, dfit.incorrect)
                d0 = dev_all[dev_all.ex == ex]
                t_fix = RULES[ex]['threshold'] if RULES[ex]['kind'] == 'literature' else youden_threshold(d0.score, d0.incorrect)
                e = ev[~ev.is_cal & np.isfinite(ev.shifted)]
                y, g = e.incorrect.values, e.person.values
                s0, s1 = e.score.values, e.shifted.values
                p0, p1 = s0 > t_fix, s1 > t_cal
                per_ex[ex] = (y, g, s0, s1, p0, p1)
                se0, sp0 = sens_spec(y, p0); se1, sp1 = sens_spec(y, p1)
                one = np.ones(len(persons), int)

                def stat(cnt, y=y, g=g, s0=s0, s1=s1, p0=p0, p1=p1):
                    w = weights(g, persons, cnt)
                    a0, b0 = w_sens_spec(y, p0, w); a1, b1 = w_sens_spec(y, p1, w)
                    u0, u1 = w_wp_auroc(y, s0, g, persons, cnt), w_wp_auroc(y, s1, g, persons, cnt)
                    return dict(sens_before=a0, spec_before=b0, sens_after=a1, spec_after=b1, d_sens=a1 - a0,
                                d_spec=b1 - b0, d_J=(a1 + b1) - (a0 + b0), auroc_before=u0, auroc_after=u1, d_auroc=u1 - u0)
                ci = person_boot(persons, stat)
                out[f'{mode}|{inp}|Ex{ex}'] = dict(
                    exercise=EXERCISES[ex], rule=RULES[ex]['name'], n_eval=int(len(e)), n_incorrect=int(y.sum()),
                    n_videos=int(e.video.nunique()), n_persons=int(e.person.nunique()),
                    n_cal_reps_incorrect=int(ev[ev.is_cal].incorrect.sum()), n_cal_reps=int(ev.is_cal.sum()),
                    thr_fixed=round(float(t_fix), 3), thr_shifted=round(float(t_cal), 3),
                    sens_before=round(se0, 3), spec_before=round(sp0, 3), sens_after=round(se1, 3), spec_after=round(sp1, 3),
                    J_before=round(se0 + sp0 - 1, 3), J_after=round(se1 + sp1 - 1, 3), d_J=round(se1 + sp1 - se0 - sp0, 3),
                    auroc_before=round(w_wp_auroc(y, s0, g, persons, one), 3),
                    auroc_after=round(w_wp_auroc(y, s1, g, persons, one), 3), ci=ci)

            def mean_stat(cnt):
                d = []
                for ex in range(1, 7):
                    y, g, s0, s1, p0, p1 = per_ex[ex]
                    w = weights(g, persons, cnt)
                    a0, b0 = w_sens_spec(y, p0, w); a1, b1 = w_sens_spec(y, p1, w)
                    d.append([a0 + b0 - 1, a1 + b1 - 1])
                d = np.array(d)
                return dict(J_before=d[:, 0].mean(), J_after=d[:, 1].mean(), d_J=(d[:, 1] - d[:, 0]).mean())
            pt = mean_stat(np.ones(len(persons), int))
            out[f'{mode}|{inp}|mean'] = dict({k: round(float(v), 3) for k, v in pt.items()}, ci=person_boot(persons, mean_stat))
        # primary: MediaPipe 2D from the demo's source camera of each exercise
        pk = [out[f'{mode}|{PRIMARY[ex]}|Ex{ex}'] for ex in range(1, 7)]
        out[f'{mode}|primary|mean_point'] = dict(J_before=round(float(np.mean([r['J_before'] for r in pk])), 3),
                                                 J_after=round(float(np.mean([r['J_after'] for r in pk])), 3))
    return out


def fmt(v, c):
    return f'{v:.2f} [{c[0]:.2f}, {c[1]:.2f}]' if c[0] is not None else f'{v:.2f} [n/a]'


def markdown(out, which):
    L = [f'# Amendment 4, item 1: per-video baseline calibration ({which} persons), EXPLORATORY', '',
         'Designed after the original test results were known. The frozen results in results/SUMMARY.md are unchanged.',
         f'Baseline = median frozen rule score of the first {K} reps of each video; those reps are removed from the '
         'evaluation set for both arms. before = frozen fixed threshold; after = (score - baseline) > threshold fitted on '
         'dev persons. 95% CI: person bootstrap, 2,000 resamples, seed 0. J = sensitivity + specificity - 1.', '']
    for mode, title in (('time', 'Primary arm: first 3 reps in time (no labels used)'),
                        ('correct', 'Secondary arm: first 3 reps labelled correct (supervised calibration set)')):
        L += [f'## {title}', '', '### MediaPipe 2D, demo source camera per exercise (primary input)', '',
              '| Exercise | input | eval reps (incorrect) | calibration reps that were incorrect | sens before | sens after | spec before | spec after | J before | J after | delta J [95% CI] | within-person AUROC before / after |',
              '|---|---|---|---|---|---|---|---|---|---|---|---|']
        for ex in range(1, 7):
            r = out[f'{mode}|{PRIMARY[ex]}|Ex{ex}']; c = r['ci']
            L.append(f"| Ex{ex} {r['exercise']} | {PRIMARY[ex]} | {r['n_eval']} ({r['n_incorrect']}) | {r['n_cal_reps_incorrect']}/{r['n_cal_reps']} | "
                     f"{fmt(r['sens_before'], c['sens_before'])} | {fmt(r['sens_after'], c['sens_after'])} | {fmt(r['spec_before'], c['spec_before'])} | "
                     f"{fmt(r['spec_after'], c['spec_after'])} | {r['J_before']:.2f} | {r['J_after']:.2f} | {fmt(r['d_J'], c['d_J'])} | {r['auroc_before']:.2f} / {r['auroc_after']:.2f} |")
        m = out[f'{mode}|primary|mean_point']
        L += [f"| **Mean of 6** | | | | | | | | **{m['J_before']:.2f}** | **{m['J_after']:.2f}** | {m['J_after'] - m['J_before']:+.2f} (no CI: mixes two cameras) | |", '',
              '### All inputs: sensitivity / specificity before -> after, and delta J [95% CI]', '',
              '| Exercise | ' + ' | '.join(INPUTS) + ' |', '|---|' + '---|' * len(INPUTS)]
        for ex in range(1, 7):
            cells = []
            for inp in INPUTS:
                r = out[f'{mode}|{inp}|Ex{ex}']
                cells.append(f"{r['sens_before']:.2f}/{r['spec_before']:.2f} -> {r['sens_after']:.2f}/{r['spec_after']:.2f}; {fmt(r['d_J'], r['ci']['d_J'])}")
            L.append(f'| Ex{ex} {EXERCISES[ex]} | ' + ' | '.join(cells) + ' |')
        cells = []
        for inp in INPUTS:
            r = out[f'{mode}|{inp}|mean']
            cells.append(f"J {r['J_before']:.2f} -> {r['J_after']:.2f}; {fmt(r['d_J'], r['ci']['d_J'])}")
        L += ['| **Mean of 6** | ' + ' | '.join(cells) + ' |', '']
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    which = sys.argv[1]
    assert which in ('dev', 'test')
    out = run(which)
    d = os.path.join(ROOT, 'results', 'amendment4'); os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, f'calib_{which}.json'), 'w', encoding='utf-8'), indent=1)
    open(os.path.join(d, f'calib_{which}.md'), 'w', encoding='utf-8').write(markdown(out, which))
    print(markdown(out, which))
