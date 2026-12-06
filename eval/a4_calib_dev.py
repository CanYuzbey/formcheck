"""Amendment 4, item 1, DEV PERSONS ONLY: choose the number of calibration reps k by leave-one-dev-person-out.
Usage: python eval/a4_calib_dev.py"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from a4_lib import *

rows = []
for inp in INPUTS:
    dev = load(inp, DEV_PERSONS)
    for mode in ('time', 'correct'):
        for ex in range(1, 7):
            d = dev[dev.ex == ex]
            em = eval_mask(d, mode)
            for k in (1, 2, 3):
                b = add_baseline(d, k, mode)
                for held in DEV_PERSONS:
                    tr, te = b[(b.person != held) & em], b[(b.person == held) & em]
                    if len(te) == 0 or te.incorrect.nunique() < 2 or tr.incorrect.nunique() < 2:
                        continue
                    lit = RULES[ex]['kind'] == 'literature'
                    t_fix = RULES[ex]['threshold'] if lit else youden_threshold(tr.score, tr.incorrect)
                    t_cal = youden_threshold(tr.shifted, tr.incorrect)
                    sf, pf = sens_spec(te.incorrect.values, (te.score > t_fix).values)
                    sc, pc = sens_spec(te.incorrect.values, (te.shifted > t_cal).values)
                    rows.append(dict(inp=inp, mode=mode, ex=ex, k=k, held=held, n=len(te), sens_fix=sf, spec_fix=pf,
                                     J_fix=sf + pf - 1, sens_cal=sc, spec_cal=pc, J_cal=sc + pc - 1))
r = pd.DataFrame(rows)
r.to_csv(os.path.join(ROOT, 'results', 'amendment4', 'calib_dev_lopo.csv'), index=False)
pd.set_option('display.width', 250)
print('LOPO folds available (held-out person has both classes in the evaluation set):')
print(r[(r.k == 1)].groupby(['mode', 'inp', 'ex']).size().unstack().to_string())
print('\nMean Youden J over folds, then over exercises; fixed vs per-video-baseline, by k')
a = r.groupby(['mode', 'inp', 'ex', 'k'])[['J_fix', 'J_cal']].mean().groupby(['mode', 'inp', 'k']).mean().round(3)
print(a.unstack('k').to_string())
print('\nPrimary input (MediaPipe 2D, demo source camera: c17 Ex1-4, c18 Ex5-6), per exercise')
prim = r[((r.inp == 'mp_c17') & r.ex.isin([1, 2, 3, 4])) | ((r.inp == 'mp_c18') & r.ex.isin([5, 6]))]
print(prim.groupby(['mode', 'ex', 'k'])[['sens_fix', 'spec_fix', 'J_fix', 'sens_cal', 'spec_cal', 'J_cal']].mean().round(2).to_string())
print('\nPrimary input, mean over exercises:')
print(prim.groupby(['mode', 'ex', 'k'])[['J_fix', 'J_cal']].mean().groupby(['mode', 'k']).mean().round(3).to_string())
