import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'eval'))
from e2_reps import match, counting_signal  # noqa: E402


def test_perfect_match():
    np.testing.assert_allclose(match([(0, 10), (20, 30)], [(20, 30), (0, 10)]), [1, 1])


def test_partial_overlap_iou():
    # inter 5, union 15
    np.testing.assert_allclose(match([(0, 10)], [(5, 15)]), [5 / 15])


def test_unmatched_gt_is_zero():
    np.testing.assert_allclose(match([(0, 10), (100, 110)], [(0, 10)]), [1, 0])
    np.testing.assert_allclose(match([(0, 10)], []), [0])
    assert len(match([], [(0, 10)])) == 0


def test_disjoint_detection_does_not_match():
    np.testing.assert_allclose(match([(0, 10)], [(20, 30)]), [0])


def test_one_to_one_detection_used_once():
    # one detection covering two GT reps: only the better-overlapping GT gets it
    # det (0,12): IoU with (0,10)=10/12, with (10,20)=2/20
    np.testing.assert_allclose(match([(0, 10), (10, 20)], [(0, 12)]), [10 / 12, 0])


def test_one_to_one_gt_used_once():
    # two detections on one GT: best one wins, the other is a false positive
    np.testing.assert_allclose(match([(0, 10)], [(0, 5), (0, 9)]), [9 / 10])


def test_greedy_takes_highest_iou_first():
    # det A (0,10) overlaps g0 (0,10) IoU 1 and g1 (5,15) IoU 5/15; det B (6,15) overlaps g1 IoU 9/10
    np.testing.assert_allclose(match([(0, 10), (5, 15)], [(0, 10), (6, 15)]), [1, 9 / 10])


def test_counting_signal_side_selection():
    sig = {k: np.full(3, float(i)) for i, k in enumerate(
        ['l_shoulder', 'r_shoulder', 'l_elbow', 'r_elbow', 'l_thigh_trunk', 'r_thigh_trunk', 'l_knee', 'r_knee'])}
    x, d = counting_signal(4, sig, 'left leg'); assert d == 'min' and x[0] == 4
    x, d = counting_signal(5, sig, 'front leg right'); assert d == 'min' and x[0] == 7
    x, d = counting_signal(1, sig, 'right arm'); assert d == 'max' and x[0] == 1
    x, d = counting_signal(6, sig, 'nan'); assert d == 'min' and x[0] == 6.5
