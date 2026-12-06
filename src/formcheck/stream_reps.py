"""Streaming repetition counter: a line-by-line Python port of `newState`/`step` in demo/index.html.

The browser sees one frame at a time and cannot look ahead, so it cannot use segment_reps (smoothing + find_peaks +
boundary search over the whole signal). Its causal version (y = -x for direction 'min', y = x for 'max'; a rep is a
rise of y):
- non-finite samples are skipped without any state change (the browser returns before touching the state);
- smoothing: x is replaced by the mean of the raw samples whose timestamp is within SMOOTH_MS = 300 ms of the current
  one (t - t_j <= SMOOTH_MS - 1 ms; the 1 ms absorbs timestamp rounding), i.e. the last 9 frames at 30 fps, the same
  window length as the offline Savitzky-Golay window. Fixed a priori from the offline method, not tuned;
- rest phase: track the lowest y since the last rep (the valley); frames from the valley onward are buffered.
  A rep starts when y rises more than min_depth above the valley;
- rep phase: track the highest y (the peak). The rep is counted at the first frame where BOTH y is more than
  min_depth below the peak AND at least MIN_PERIOD_MS = 1000 ms (minus the 1 ms tolerance) have passed since the
  previous count (offline: min_period_s = 1.0). If the fall happens earlier, the counter stays in the rep phase
  (frames keep accumulating, the peak keeps updating) and counts as soon as both conditions hold; if y rises again
  before that, the two movements merge into one rep. That frame becomes the new valley candidate.
Timestamps are in ms (browser: media time x 1000 for the sample clip, performance.now() for the camera; here
frame * 1000 / fps). smooth_ms=0, min_period_ms=0 reproduces the earlier raw counter exactly.
Frame drops in the browser are not modelled (the sample clip is processed frame by frame in the demo).
"""
import math

SMOOTH_MS = 300
MIN_PERIOD_MS = 1000


def new_state():
    # JS: { count:0, phase:'rest', valley:null, peakVal:null, frames:[], vis:[], pre:[], buf:[], lastCountT:-Infinity }
    return dict(count=0, phase='rest', valley=None, peak_val=None, frames=[], pre=[], buf=[], last_count_t=-math.inf)


def step(state, x, direction, min_depth, frame, t, smooth_ms=SMOOTH_MS, min_period_ms=MIN_PERIOD_MS):
    """Feed one sample (raw counting-signal value x at time t ms). Returns the frames kept for a finished rep or None."""
    D = min_depth
    if x is None or not math.isfinite(x) or not math.isfinite(t):
        return None
    state['buf'].append((t, x))
    while len(state['buf']) > 1 and t - state['buf'][0][0] > smooth_ms - 1:
        state['buf'].pop(0)
    xs = sum(v for _, v in state['buf']) / len(state['buf'])
    y = -xs if direction == 'min' else xs
    if state['phase'] == 'rest':
        if state['valley'] is None or y <= state['valley']:
            state['valley'] = y; state['pre'] = []
        state['pre'].append(frame)
        if y - state['valley'] > D:
            state['phase'] = 'rep'; state['peak_val'] = y
            state['frames'] = list(state['pre'])
        return None
    state['frames'].append(frame)
    state['peak_val'] = max(state['peak_val'], y)
    if state['peak_val'] - y > D and t - state['last_count_t'] >= min_period_ms - 1:
        state['phase'] = 'rest'; state['valley'] = y; state['pre'] = [frame]
        state['count'] += 1; state['last_count_t'] = t
        return list(state['frames'])
    return None


def stream_rep_frames(signal, direction, min_depth, fps=30, smooth_ms=SMOOTH_MS, min_period_ms=MIN_PERIOD_MS):
    """List of frame-index lists, one per finished rep (only frames with a finite signal, as the browser keeps)."""
    st, out = new_state(), []
    for i, x in enumerate(signal):
        r = step(st, float(x), direction, min_depth, i, i * 1000 / fps, smooth_ms, min_period_ms)
        if r is not None:
            out.append(r)
    return out


def stream_reps(signal, direction, min_depth, fps=30, smooth_ms=SMOOTH_MS, min_period_ms=MIN_PERIOD_MS):
    """[(start_frame, end_frame)] per counted rep; start = valley frame, end = frame where the rep was counted."""
    return [(f[0], f[-1]) for f in stream_rep_frames(signal, direction, min_depth, fps, smooth_ms, min_period_ms)]
