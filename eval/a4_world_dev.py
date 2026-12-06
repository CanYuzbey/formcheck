"""Amendment 4, item 4, DEV PERSONS ONLY: frozen rule score on each input, within-person AUROC (per dev person)
and Spearman correlation with the mocap 3D score of the same rep. Usage: python eval/a4_world_dev.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from a4_lib import *
from formcheck.metrics import within_person_auroc
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
K = ['video', 'start', 'end']
T = {i: load(i, DEV_PERSONS) for i in INPUTS}
ref = T['mocap_3d'].set_index(K).score
print('DEV persons: within-person AUROC of frozen rule score (per-person) | Spearman with mocap 3D score')
for ex in range(1, 7):
    print(f'Ex{ex} {EXERCISES[ex]}')
    for i in INPUTS:
        d = T[i][T[i].ex == ex]; m = np.isfinite(d.score)
        wp = within_person_auroc(d.incorrect.values[m], d.score.values[m], d.person.values[m])
        pp = []
        for p, g in d.groupby('person'):
            pp.append(f"{roc_auc_score(g.incorrect, g.score):.2f}" if g.incorrect.nunique() == 2 else ' n/a')
        r = spearmanr(d.score.values, ref.reindex(pd.MultiIndex.from_frame(d[K])).values, nan_policy='omit')[0]
        print(f'   {i:12s} {wp:.2f} ({", ".join(pp)})  rho={r:+.2f}')
