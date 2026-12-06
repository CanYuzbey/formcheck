"""Amendment 4, item 3b, DEV PERSONS ONLY: what moves with the maximum body-line angle in arm abduction?
Spearman correlations and per-person AUROCs cited in docs/prereg.md 4.7. Usage: python eval/a4_arm_mech_dev.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from a4_lib import *
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
cols = ['w_shoulder_max', 'w_wrist_height_max', 'w_elbow_min', 'trunk_lean_max', 'trunk_lean_range', 'w_bodyline_min', 'w_bodyline_range', 'o_bodyline_max', 'w_hip_max', 'w_knee_max']
for inp in ('mocap_3d', 'mp_c17'):
    d = load(inp, DEV_PERSONS); d = d[d.ex == 1]
    print('==', inp, 'Spearman of w_bodyline_max with ... per dev person (all reps | correct reps only)')
    for c in cols:
        if c not in d: continue
        print(' ', c.ljust(20), ' | '.join(f"p{p} {spearmanr(g.w_bodyline_max, g[c])[0]:+.2f} ({spearmanr(g.w_bodyline_max[g.incorrect==0], g[c][g.incorrect==0])[0]:+.2f})" for p, g in d.groupby('person')))
    print('  AUROC per person:', ' | '.join(f"p{p} " + ' '.join(f"{c[2:] if c[1]=='_' else c}={roc_auc_score(g.incorrect, g[c]):.2f}" for c in ['w_bodyline_max', 'o_bodyline_max', 'w_hip_max', 'w_shoulder_max']) for p, g in d.groupby('person')))
    print('  medians corr/incorr:', ' | '.join(f"p{p} " + ' '.join(f"{c}={g[c][g.incorrect==0].median():.1f}/{g[c][g.incorrect==1].median():.1f}" for c in ['w_bodyline_max', 'w_bodyline_min', 'o_bodyline_max', 'w_hip_max']) for p, g in d.groupby('person')))
