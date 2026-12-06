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
    if len(peaks) == 0:
        return []
    # A rep runs from the rest position before its peak to the rest position after it. Between two peaks the rest
    # position is the lowest point of y (furthest from the peak); before the first / after the last peak we search
    # back / forward by one typical rep period (or 3 s if there is a single rep).
    span = int(np.median(np.diff(peaks))) if len(peaks) > 1 else int(3 * fps)
    bounds = [int(np.argmin(y[max(0, peaks[0] - span):peaks[0] + 1])) + max(0, peaks[0] - span)]
    for a, b in zip(peaks[:-1], peaks[1:]):
        bounds.append(int(a + np.argmin(y[a:b + 1])))
    last = peaks[-1]
    bounds.append(int(last + np.argmin(y[last:min(len(y), last + span + 1)])))
    return [(bounds[i], int(p), bounds[i + 1]) for i, p in enumerate(peaks)]
