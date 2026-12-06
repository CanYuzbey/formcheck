import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'eval'))
from features_mocap import rename_sides  # noqa: E402
from formcheck.features import rep_features, working_side  # noqa: E402
from formcheck.rules import score  # noqa: E402


def test_rename_right_working():
    f = {'r_knee_min': 1, 'l_knee_min': 2, 'trunk_lean_range': 3, 'duration_s': 4}
    assert rename_sides(f, 'r') == {'w_knee_min': 1, 'o_knee_min': 2, 'trunk_lean_range': 3, 'duration_s': 4}


def test_rename_left_working():
    f = {'r_knee_min': 1, 'l_knee_min': 2, 'trunk_lean_range': 3}
    assert rename_sides(f, 'l') == {'w_knee_min': 2, 'o_knee_min': 1, 'trunk_lean_range': 3}


def test_rename_bilateral_unchanged():
    f = {'r_knee_min': 1, 'l_knee_min': 2}
    assert rename_sides(f, None) is f


def test_rename_feeds_lunge_rule_rear_knee():
    # front leg left -> working 'l' -> rear (other) knee is right; right knee min 100 -> rule 5 score 10
    sig = {'l_knee': np.array([170., 95., 170.]), 'r_knee': np.array([170., 100., 170.])}
    f = rename_sides(rep_features(sig, 0, 2), working_side(5, 'front leg left'))
    assert f['w_knee_min'] == 95.0 and f['o_knee_min'] == 100.0
    assert score(5, f) == 10.0


def test_rename_feeds_arm_abduction_rule():
    sig = {'r_bodyline': np.array([170., 160., 175.]), 'l_bodyline': np.array([0., 90., 0.])}
    f = rename_sides(rep_features(sig, 0, 2), working_side(1, 'right arm'))
    assert score(1, f) == 15.0
