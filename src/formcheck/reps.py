"""Repetition segmentation from a single joint-angle signal."""
import numpy as np
from scipy.signal import find_peaks, savgol_filter


def _fill_nans(x):
    x = np.asarray(x, float).copy()
    bad = ~np.isfinite(x)
    if bad.all():
        return x
    idx = np.arange(len(x))
    x[bad] = np.interp(idx[bad], idx[~bad], x[~bad])
    return x


def segment_reps(signal, fps=30, direction='min', min_depth=20.0, min_period_s=1.0):
    """Return [(start, bottom, end)] frame indices, one per repetition.
    direction='min': a rep is a dip (e.g. knee angle in a squat); 'max': a rise (arm abduction)."""
    x = _fill_nans(signal)
    if not np.isfinite(x).any() or len(x) < 5:
        return []
    win = max(5, int(fps * 0.3) | 1)
    if win < len(x):
        x = savgol_filter(x, win, 2)
    y = -x if direction == 'min' else x
    peaks, _ = find_peaks(y, prominence=min_depth, distance=int(fps * min_period_s))
    reps = []
    for p in peaks:
        # walk outwards to where the signal returns near the local baseline
        left = y[:p]
        right = y[p:]
        thr = y[p] - min_depth * 0.5  # half-depth crossing
        l = np.flatnonzero(left < thr)
        r = np.flatnonzero(right < thr)
        start = int(l[-1]) if len(l) else 0
        end = int(p + r[0]) if len(r) else len(y) - 1
        reps.append((start, int(p), end))
    return reps
