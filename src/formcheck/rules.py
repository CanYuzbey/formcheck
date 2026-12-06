"""Frozen guideline rules (designed on development persons 1-3 only; see docs/rules.md, docs/prereg.md).
Each rule maps per-rep features to a violation score (higher = worse). A rep is flagged when score > threshold.
'literature' thresholds come from the cited source; 'calibrated' ones were fitted on dev persons (Youden)."""
import numpy as np

RULES = {
    1: dict(name='keep_body_still', source='common physiotherapy cue; not found in the cited S4 leaflet',
            feedback_tr='Kolunu kaldırırken gövdeni sabit tut, yana yatma.',
            score=lambda f: f['w_bodyline_range'], threshold=None, kind='calibrated', unit='deg'),
    2: dict(name='full_arm_raise', source='common physiotherapy cue; not found in the cited S4 leaflet',
            feedback_tr='Kollarını daha yukarı kaldır.',
            score=lambda f: -np.nanmean([f['l_wrist_height_max'], f['r_wrist_height_max']]),
            threshold=None, kind='calibrated', unit='-wrist height / arm length'),
    3: dict(name='straight_body_line', source='S5 (FitnessGram: straight line head to toes); the 160 deg threshold is our own choice',
            feedback_tr='Kalçanı düşürme ya da kaldırma; omuz-kalça-ayak bileği düz bir çizgi olsun.',
            score=lambda f: 160.0 - np.nanmean([f['l_bodyline_min'], f['r_bodyline_min']]),
            threshold=0.0, kind='literature', unit='deg below 160'),
    4: dict(name='no_trunk_lean', source='S3 (NHS hip abduction: keep upper body straight, do not lean)',
            feedback_tr='Bacağını açarken gövdeni dik tut, yana eğilme.',
            score=lambda f: f['trunk_lean_range'], threshold=None, kind='calibrated', unit='deg'),
    5: dict(name='rear_knee_90', source='S2 (NSCA lunge: lower until both knees ~90 deg)',
            feedback_tr='Arka dizini daha çok bük, yaklaşık 90 dereceye kadar in.',
            score=lambda f: f['o_knee_min'] - 90.0, threshold=0.0, kind='literature', unit='deg above 90'),
    6: dict(name='knee_over_ankle', source='common coaching cue; not supported by S1; S2 states it for the lunge',
            feedback_tr='Dizlerini ayak parmaklarının önüne çok taşıma, kalçanı geriye it.',
            score=lambda f: np.nanmean([f['l_knee_over_ankle_max'], f['r_knee_over_ankle_max']]),
            threshold=None, kind='calibrated', unit='knee-ankle horizontal / shank'),
}


def score(ex, feats):
    return float(RULES[ex]['score'](feats))


def youden_threshold(scores, incorrect):
    s, y = np.asarray(scores, float), np.asarray(incorrect)
    m = np.isfinite(s); s, y = s[m], y[m]
    best, thr = -1, None
    for t in np.unique(s):
        pred = s > t
        tpr = (pred & (y == 1)).sum() / max(1, (y == 1).sum())
        tnr = (~pred & (y == 0)).sum() / max(1, (y == 0).sum())
        if tpr + tnr - 1 > best:
            best, thr = tpr + tnr - 1, t
    return float(thr)
