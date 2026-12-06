"""Evaluation metrics. Within-person AUROC is primary: pooled AUROC can reward telling people apart rather than reps; arXiv 2610.01188
reports such a gap for one learner but does not claim either metric is universally right."""
import numpy as np
from sklearn.metrics import roc_auc_score


def pooled_auroc(y, s):
    return float(roc_auc_score(y, s))


def within_person_auroc(y, s, groups):
    """Probability that, within the same person, an incorrect rep (y=1) scores above a correct one.
    Pairs are counted only within each person; ties count 0.5."""
    y, s, groups = map(np.asarray, (y, s, groups))
    num = den = 0.0
    for g in np.unique(groups):
        m = groups == g
        pos, neg = s[m & (y == 1)], s[m & (y == 0)]
        if len(pos) == 0 or len(neg) == 0:
            continue
        d = pos[:, None] - neg[None, :]
        num += (d > 0).sum() + 0.5 * (d == 0).sum()
        den += d.size
    return float(num / den) if den else float('nan')


def temporal_iou(a, b):
    inter = max(0.0, min(a[1], b[1]) - max(a[0], b[0]))
    union = max(a[1], b[1]) - min(a[0], b[0])
    return inter / union if union > 0 else 0.0


def subject_bootstrap_ci(stat, y, s, groups, n=1000, seed=0, alpha=0.05):
    """Resample subjects with replacement; stat(y, s, groups) -> float."""
    y, s, groups = map(np.asarray, (y, s, groups))
    rng = np.random.default_rng(seed)
    subs = np.unique(groups)
    vals = []
    for _ in range(n):
        pick = rng.choice(subs, len(subs), replace=True)
        idx = np.concatenate([np.flatnonzero(groups == g) for g in pick])
        # relabel duplicates as distinct subjects
        gg = np.concatenate([np.full((groups == g).sum(), k) for k, g in enumerate(pick)])
        v = stat(y[idx], s[idx], gg)
        if np.isfinite(v):
            vals.append(v)
    return float(np.quantile(vals, alpha / 2)), float(np.quantile(vals, 1 - alpha / 2))
