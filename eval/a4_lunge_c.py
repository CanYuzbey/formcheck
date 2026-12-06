"""Amendment 4, candidate C: lunge rule front_knee_over_ankle with a swap-proof bottom-phase statistic, MediaPipe only.
EXPLORATORY (docs/prereg.md, Amendment 4.4). Needs the landmarks release (env MP_CACHE).

  python eval/a4_lunge_c.py dev    # smoke test (in-sample)
  python eval/a4_lunge_c.py test   # the single test-person run

Score (higher = worse): median front-shin lean (deg) over the bottom phase of the rep; per frame, front = smaller and
rear = larger of the two shank leans; bottom phase = frames where the rear lean is in its top quartile for the rep
(statistic S3 in eval/a4_lunge_frames.py). Threshold: Youden on dev persons 2 and 3, per input.
Compared on the same reps with the frozen rear_knee_90 and with candidate B (per-rep maximum, eval/a4_lunge.py)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from a4_lunge_frames import *
from a4_lunge import block, front_shin, fmt, fp

MP_INPUTS = {'mp_c17': (17, '2d'), 'mp_c18': (18, '2d'), 'mpworld_c17': (17, 'world'), 'mpworld_c18': (18, 'world')}


def run(which):
    out = {}
    for inp, (cam, mode) in MP_INPUTS.items():
        dev = load(inp, DEV_PERSONS); dev = add_stats(dev[dev.ex == 5], cam, mode)
        ev = dev if which == 'dev' else add_stats((lambda t: t[t.ex == 5])(load(inp, TEST_PERSONS)), cam, mode)
        dev, ev = dev.assign(B=front_shin(dev)), ev.assign(B=front_shin(ev))
        t_b, t_c = youden_threshold(dev.B, dev.incorrect), youden_threshold(dev.S3, dev.incorrect)
        e = ev[np.isfinite(ev.S3) & np.isfinite(ev.B) & np.isfinite(ev.score)]
        persons = np.array(sorted(set(ev.person)))
        y, g = e.incorrect.values, e.person.values
        out[f'vs_frozen|{inp}'] = block(y, g, e.score.values, e.S3.values, 0.0, t_c, persons)
        out[f'vs_B|{inp}'] = block(y, g, e.B.values, e.S3.values, t_b, t_c, persons)
        out[f'vs_frozen|{inp}']['n_dropped_nonfinite'] = int(len(ev) - len(e))
    return out


def markdown(out, which):
    L = [f'# Amendment 4, candidate C: lunge front_knee_over_ankle, bottom-phase statistic ({which} persons), EXPLORATORY', '',
         'Designed after the original test results and after the test run of candidate B were known. The frozen results in '
         'results/SUMMARY.md are unchanged. Same reps for all three rules. 95% CI: person bootstrap, 2,000 resamples, seed 0.', '',
         '| input | reps (incorrect) | AUROC frozen rear_knee_90 | AUROC candidate B (per-rep max) | AUROC candidate C | C - frozen [95% CI] | C - B [95% CI] | sens C | spec C | threshold C (deg) | Fisher OR, p | supported | CMH OR, p |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for inp in MP_INPUTS:
        a, b = out[f'vs_frozen|{inp}'], out[f'vs_B|{inp}']; c = a['ci']
        L.append(f"| {inp} | {a['n']} ({a['n_incorrect']}) | {fmt(a['auroc_old'], c['auroc_old'])} | {fmt(b['auroc_old'], b['ci']['auroc_old'])} | "
                 f"{fmt(a['auroc_new'], c['auroc_new'])} | {fmt(a['d_auroc'], c['d_auroc'])} | {fmt(b['d_auroc'], b['ci']['d_auroc'])} | "
                 f"{fmt(a['sens_new'], c['sens_new'])} | {fmt(a['spec_new'], c['spec_new'])} | {a['thr_new']:.1f} | {a['fisher_or']}, {fp(a['fisher_p'])} | "
                 f"{'yes' if a['supported'] else 'no'} | {a['cmh_or']}, {fp(a['cmh_p'])} |")
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    which = sys.argv[1]
    assert which in ('dev', 'test')
    out = run(which)
    d = os.path.join(ROOT, 'results', 'amendment4')
    json.dump(out, open(os.path.join(d, f'lunge_c_{which}.json'), 'w', encoding='utf-8'), indent=1)
    open(os.path.join(d, f'lunge_c_{which}.md'), 'w', encoding='utf-8').write(markdown(out, which))
    print(markdown(out, which))
