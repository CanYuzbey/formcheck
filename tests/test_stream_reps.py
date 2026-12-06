import numpy as np
from formcheck.stream_reps import stream_reps, stream_rep_frames, new_state, step

RAW = dict(smooth_ms=0, min_period_ms=0)  # the earlier raw counter (no smoothing, no minimum period)


def _squat(n_reps=5, period=4.0, fps=30, noise=0.0, seed=0):
    t = np.arange(0, n_reps * period, 1 / fps)
    sig = 130 + 40 * np.cos(2 * np.pi * t / period)  # 170 standing, dips to 90
    if noise:
        sig = sig + np.random.default_rng(seed).normal(0, noise, len(sig))
    return sig


def test_counts_sinusoid_reps():
    assert len(stream_reps(_squat(5), 'min', 20)) == 5


def test_counts_with_noise_below_depth():
    assert len(stream_reps(_squat(5, noise=2.0), 'min', 20)) == 5


def test_ignores_small_wiggles():
    sig = 170 + 3 * np.sin(np.arange(300) / 5)
    assert stream_reps(sig, 'min', 20) == []


def test_direction_max():
    assert len(stream_reps(-_squat(4), 'max', 20)) == 4
    assert stream_reps(-_squat(4), 'min', 200) == []


def test_hand_trace_boundaries():
    # y = -x. valley at frame 1 (x=170), rise > 10 at frame 3, peak at frame 4 (x=150), fall > 10 at frame 6.
    x = [165, 170, 165, 158, 150, 155, 161, 170, 150, 140, 151]
    assert stream_rep_frames(x, 'min', 10, **RAW) == [[1, 2, 3, 4, 5, 6], [7, 8, 9, 10]]
    assert stream_reps(x, 'min', 10, **RAW) == [(1, 6), (7, 10)]


def test_threshold_is_strict():
    # rise of exactly D does not start a rep (JS uses '>')
    assert stream_reps([0, 10, 0, 10, 0], 'max', 10, **RAW) == []
    assert stream_reps([0, 10.001, 0], 'max', 10, **RAW) == [(0, 2)]


def test_nonfinite_skipped_without_state_change():
    x = [165, 170, 165, 158, 150, 155, 161, 170, 150, 140, 151]
    xn = [165, np.nan, 170, 165, np.inf, 158, 150, 155, np.nan, 161]
    assert stream_rep_frames(xn, 'min', 10, **RAW) == [[2, 3, 5, 6, 7, 9]]
    st = new_state(); step(st, 170.0, 'min', 10, 0, 0.0, **RAW)
    before = {k: (list(v) if isinstance(v, list) else v) for k, v in st.items()}
    assert step(st, float('nan'), 'min', 10, 1, 33.3, **RAW) is None
    assert st == before
    assert len(stream_reps(x, 'min', 10, **RAW)) == 2


def test_rep_not_closed_is_not_counted():
    # rises past D but never falls back: no rep counted
    assert stream_reps([0, 5, 30, 40, 35], 'max', 10, **RAW) == []


def test_end_frame_is_next_valley_candidate():
    # the frame that closes a rep can be the valley of the next rep
    assert stream_reps([0, 20, 0, 20, 0], 'max', 10, **RAW) == [(0, 2), (2, 4)]


def test_smoothing_is_mean_of_last_9_frames():
    # a one-frame spike of +90 is averaged over 9 frames (+10), which does not exceed min_depth 15
    x = np.full(60, 100.0); x[30] = 190.0
    assert stream_reps(x, 'max', 15) == []
    assert len(stream_reps(x, 'max', 15, **RAW)) == 1
    st = new_state()
    for i in range(12):
        step(st, float(i), 'max', 1000, i, i * 1000 / 30)
    assert [v for _, v in st['buf']] == [3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0]


def test_min_period_delays_count():
    # rises at frames 5-9, 15-19, 25-29 (0.33 s apart). Rep 1 is counted at frame 10. The fall at frame 20 comes
    # < 1 s after that count, so the counter waits in the rep phase; the rise at 25-29 merges into the same rep,
    # which is counted at frame 40 (exactly 1 s after the previous count). Raw counter: 3 reps.
    y = np.full(120, 100.0); y[5:10] = 160; y[15:20] = 160; y[25:30] = 160
    assert len(stream_reps(y, 'max', 20, smooth_ms=0, min_period_ms=0)) == 3
    assert stream_reps(y, 'max', 20, smooth_ms=0) == [(4, 10), (14, 40)]  # valley = last frame at rest before the rise


def test_raw_mode_equals_previous_counter():
    sig = _squat(5, noise=3.0, seed=1)
    a = stream_reps(sig, 'min', 20, **RAW); b = stream_reps(sig, 'min', 20)
    assert len(a) >= len(b) == 5
