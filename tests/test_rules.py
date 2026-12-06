import math
import numpy as np
import pytest
from formcheck.rules import RULES, score, youden_threshold


def test_rule_table_shape():
    assert sorted(RULES) == [1, 2, 3, 4, 5, 6]
    for ex, r in RULES.items():
        assert r['kind'] in ('literature', 'calibrated')
        if r['kind'] == 'literature':
            assert r['threshold'] is not None
        else:
            assert r['threshold'] is None
        assert r['feedback_tr'] and r['source']


def test_rule1_body_still():
    assert score(1, {'w_bodyline_range': 12.5}) == 12.5


def test_rule2_full_arm_raise_mean_of_both_wrists_negated():
    assert score(2, {'l_wrist_height_max': 0.5, 'r_wrist_height_max': 0.3}) == pytest.approx(-0.4)
    # higher wrists -> lower (better) score
    assert score(2, {'l_wrist_height_max': 0.9, 'r_wrist_height_max': 0.9}) < score(2, {'l_wrist_height_max': 0.5, 'r_wrist_height_max': 0.3})
    # one side missing -> the other side alone
    assert score(2, {'l_wrist_height_max': np.nan, 'r_wrist_height_max': 0.5}) == pytest.approx(-0.5)


def test_rule3_body_line():
    assert score(3, {'l_bodyline_min': 150.0, 'r_bodyline_min': 140.0}) == pytest.approx(15.0)
    assert score(3, {'l_bodyline_min': 180.0, 'r_bodyline_min': 170.0}) == pytest.approx(-15.0)
    assert RULES[3]['threshold'] == 0.0


def test_rule4_trunk_lean():
    assert score(4, {'trunk_lean_range': 7.0}) == 7.0


def test_rule5_rear_knee_uses_other_side():
    assert score(5, {'o_knee_min': 100.0, 'w_knee_min': 60.0}) == pytest.approx(10.0)
    assert score(5, {'o_knee_min': 85.0}) == pytest.approx(-5.0)
    assert RULES[5]['threshold'] == 0.0


def test_rule6_knee_over_ankle_mean():
    assert score(6, {'l_knee_over_ankle_max': 0.2, 'r_knee_over_ankle_max': 0.4}) == pytest.approx(0.3)


def test_score_returns_python_float():
    assert type(score(4, {'trunk_lean_range': np.float32(3.0)})) is float


def test_youden_separable():
    assert youden_threshold([1, 2, 3, 4], [0, 0, 1, 1]) == 2.0


def test_youden_hand_computed_overlap():
    # t=1: J=1+1/2-1=.5 ; t=2: 2/3+1/2-1=.17 ; t=3: 2/3+1-1=.67 ; t=4: 1/3 ; t=5: 0
    assert youden_threshold([1, 2, 3, 4, 5], [0, 1, 0, 1, 1]) == 3.0


def test_youden_drops_nonfinite_scores():
    assert youden_threshold([1, np.nan, 2, np.inf, 3, 4], [0, 1, 0, 0, 1, 1]) == 2.0


def test_youden_tie_keeps_lowest_threshold():
    # t=1 and t=3 both give J=0.5 ; strict '>' keeps the first (lowest) one
    assert youden_threshold([1, 2, 3, 4], [0, 1, 0, 1]) == 1.0


def test_youden_threshold_flags_with_strict_greater():
    s = np.array([1, 2, 3, 4]); y = np.array([0, 0, 1, 1])
    t = youden_threshold(s, y)
    np.testing.assert_array_equal(s > t, y.astype(bool))
