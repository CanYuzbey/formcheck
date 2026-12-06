"""Amendment 4 (exploratory, after test results were known). Shared helpers.
Nothing here writes to the frozen results/e3_*.json or results/SUMMARY.md."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from formcheck.data import DEV_PERSONS, TEST_PERSONS, EXERCISES
from formcheck.rules import RULES, youden_threshold
from formcheck.metrics import within_person_auroc, subject_bootstrap_ci

INPUTS = ['mocap_3d', 'mocap2d_c17', 'mocap2d_c18', 'mp_c17', 'mp_c18', 'mpworld_c17', 'mpworld_c18']
ROOT = os.path.join(os.path.dirname(__file__), '..')


def load(inp, persons):
    """Load cached per-rep features, restricted to `persons` at load time."""
    df = pd.read_pickle(os.path.join(ROOT, 'results', 'cache', f'features_{inp}.pkl'))
    df = df[df.person.isin(persons)].copy()
    df['score'] = np.nan
    for ex in range(1, 7):
        m = df.ex == ex
        df.loc[m, 'score'] = df[m].apply(lambda r: RULES[ex]['score'](r), axis=1).astype(float)
    return df.sort_values(['person', 'ex', 'video', 'start']).reset_index(drop=True)


def sens_spec(y, pred):
    y, pred = np.asarray(y), np.asarray(pred)
    sens = (pred & (y == 1)).sum() / max(1, (y == 1).sum())
    spec = (~pred & (y == 0)).sum() / max(1, (y == 0).sum())
    return float(sens), float(spec)


KMAX = 3  # largest calibration size considered; the common evaluation set drops the first KMAX reps of every video


def add_baseline(df, k, mode='time'):
    """Per-video baseline = median rule score of the first k reps of that video.
    mode='time': first k reps in time, no label used (deployable).
    mode='correct': first k reps labelled correct (supervised calibration set; uses labels).
    Adds columns base, shifted (= score - base), is_cal (rep was used for the baseline)."""
    df = df.copy(); df['base'] = np.nan; df['is_cal'] = False
    for _, g in df.groupby(['person', 'ex', 'video'], sort=False):
        pool = g if mode == 'time' else g[g.incorrect == 0]
        cal = pool[np.isfinite(pool.score)].head(k)
        if len(cal) < k:
            continue  # no baseline for this video: its reps stay NaN and are dropped from both arms
        df.loc[g.index, 'base'] = cal.score.median()
        df.loc[cal.index, 'is_cal'] = True
    df['shifted'] = df.score - df.base
    return df


def eval_mask(df, mode='time'):
    """Common evaluation set for every k: reps that are not among the first KMAX (time or correct) reps of their
    video, in videos that have a baseline, with a finite score."""
    ref = add_baseline(df, KMAX, mode)
    return (~ref.is_cal & np.isfinite(ref.base) & np.isfinite(ref.score)).values


N_BOOT, SEED = 2000, 0


def person_boot(persons, stat, n=N_BOOT, seed=SEED):
    """Person bootstrap. stat(counts) -> dict of floats, where counts[i] is how often persons[i] was drawn.
    Returns {key: [lo, hi]} (95% percentile CI over finite replicates)."""
    rng = np.random.default_rng(seed)
    vals = {}
    for _ in range(n):
        cnt = np.bincount(rng.integers(0, len(persons), len(persons)), minlength=len(persons))
        for k, v in stat(cnt).items():
            vals.setdefault(k, []).append(v)
    out = {}
    for k, v in vals.items():
        v = np.asarray(v, float); v = v[np.isfinite(v)]
        out[k] = [round(float(np.quantile(v, 0.025)), 3), round(float(np.quantile(v, 0.975)), 3)] if len(v) else [None, None]
    return out


def weights(g, persons, cnt):
    """Per-rep weight = number of times the rep's person was drawn."""
    w = np.zeros(len(g))
    for p, c in zip(persons, cnt):
        w[g == p] = c
    return w


def w_sens_spec(y, pred, w):
    with np.errstate(invalid='ignore', divide='ignore'):
        sens = (w * (pred & (y == 1))).sum() / (w * (y == 1)).sum()
        spec = (w * (~pred & (y == 0))).sum() / (w * (y == 0)).sum()
    return sens, spec


def w_wp_auroc(y, s, g, persons, cnt):
    """Within-person AUROC over the multiset of persons given by cnt."""
    num = den = 0.0
    for p, c in zip(persons, cnt):
        if c == 0:
            continue
        m = (g == p) & np.isfinite(s)
        pos, neg = s[m & (y == 1)], s[m & (y == 0)]
        if len(pos) and len(neg):
            d = pos[:, None] - neg[None, :]
            num += c * ((d > 0).sum() + 0.5 * (d == 0).sum()); den += c * d.size
    return num / den if den else float('nan')
