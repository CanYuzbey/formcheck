import numpy as np
from formcheck.features import frame_angles, rep_features, working_side


def skel(points):
    """points: name -> coordinate tuple; returns dict name -> (1, D) array."""
    return {k: np.array([v], float) for k, v in points.items()}


def base_2d():
    # image coords (y down). Upright body: shoulders above hips, straight legs, arms hanging straight down.
    return {
        'l_shoulder': (-1, 0), 'r_shoulder': (1, 0),
        'l_elbow': (-1, 3), 'r_elbow': (1, 3),
        'l_wrist': (-1, 6), 'r_wrist': (1, 6),
        'l_hip': (-1, 10), 'r_hip': (1, 10),
        'l_knee': (-1, 15), 'r_knee': (1, 15),
        'l_ankle': (-1, 20), 'r_ankle': (1, 20),
    }


def base_3d():
    # y up, z depth
    return {
        'l_shoulder': (-1, 10, 0), 'r_shoulder': (1, 10, 0),
        'l_elbow': (-1, 7, 0), 'r_elbow': (1, 7, 0),
        'l_wrist': (-1, 4, 0), 'r_wrist': (1, 4, 0),
        'l_hip': (-1, 0, 0), 'r_hip': (1, 0, 0),
        'l_knee': (-1, -5, 0), 'r_knee': (1, -5, 0),
        'l_ankle': (-1, -10, 0), 'r_ankle': (1, -10, 0),
    }


def test_upright_2d_straight_limbs():
    a = frame_angles(skel(base_2d()), dim=2)
    np.testing.assert_allclose(a['trunk_lean'], [0], atol=1e-6)
    for s in 'lr':
        np.testing.assert_allclose(a[f'{s}_knee'], [180], atol=1e-6)
        np.testing.assert_allclose(a[f'{s}_elbow'], [180], atol=1e-6)
        np.testing.assert_allclose(a[f'{s}_hip'], [180], atol=1e-6)
        np.testing.assert_allclose(a[f'{s}_bodyline'], [180], atol=1e-6)
        np.testing.assert_allclose(a[f'{s}_shoulder'], [0], atol=1e-6)  # arm hangs along trunk
        np.testing.assert_allclose(a[f'{s}_tibia_lean'], [0], atol=1e-6)
        np.testing.assert_allclose(a[f'{s}_knee_over_ankle'], [0], atol=1e-6)


def test_upright_3d_straight_limbs():
    a = frame_angles(skel(base_3d()), dim=3)
    np.testing.assert_allclose(a['trunk_lean'], [0], atol=1e-6)
    for s in 'lr':
        np.testing.assert_allclose(a[f'{s}_knee'], [180], atol=1e-6)
        np.testing.assert_allclose(a[f'{s}_elbow'], [180], atol=1e-6)
        np.testing.assert_allclose(a[f'{s}_tibia_lean'], [0], atol=1e-6)


def test_right_angle_knee_and_elbow_2d():
    p = base_2d()
    p['r_ankle'] = (6, 15)   # shank horizontal, thigh vertical -> 90 deg
    p['l_wrist'] = (-4, 3)   # forearm horizontal, upper arm vertical -> 90 deg
    a = frame_angles(skel(p), dim=2)
    np.testing.assert_allclose(a['r_knee'], [90], atol=1e-6)
    np.testing.assert_allclose(a['l_elbow'], [90], atol=1e-6)
    np.testing.assert_allclose(a['l_knee'], [180], atol=1e-6)


def test_right_angle_knee_3d_in_depth():
    p = base_3d()
    p['l_ankle'] = (-1, -5, 5)  # shank along z
    a = frame_angles(skel(p), dim=3)
    np.testing.assert_allclose(a['l_knee'], [90], atol=1e-6)


def test_trunk_lean_45_2d_and_3d():
    p = base_2d()
    # shoulder midpoint moves to (10, 0) while hip midpoint is (0, 10): up-and-right at 45 deg
    p['l_shoulder'], p['r_shoulder'] = (9, 0), (11, 0)
    a = frame_angles(skel(p), dim=2)
    np.testing.assert_allclose(a['trunk_lean'], [45], atol=1e-6)
    q = base_3d()
    q['l_shoulder'], q['r_shoulder'] = (-1, 10, 10), (1, 10, 10)  # lean forward in z
    b = frame_angles(skel(q), dim=3)
    np.testing.assert_allclose(b['trunk_lean'], [45], atol=1e-6)


def test_trunk_lean_upside_down_is_180_in_image_coords():
    # in image coords a shoulder BELOW the hip (larger y) means inverted trunk
    p = base_2d()
    p['l_shoulder'], p['r_shoulder'] = (-1, 20), (1, 20)
    a = frame_angles(skel(p), dim=2)
    np.testing.assert_allclose(a['trunk_lean'], [180], atol=1e-6)


def test_knee_over_ankle_2d_uses_x_only():
    p = base_2d()
    p['r_knee'] = (4, 16)   # knee - ankle(1,20) = (3, -4): shank 5, horizontal 3
    a = frame_angles(skel(p), dim=2)
    np.testing.assert_allclose(a['r_knee_over_ankle'], [0.6], atol=1e-9)
    # sign of the horizontal offset does not matter
    p['r_knee'] = (-2, 16)
    a = frame_angles(skel(p), dim=2)
    np.testing.assert_allclose(a['r_knee_over_ankle'], [0.6], atol=1e-9)


def test_knee_over_ankle_3d_uses_x_and_z():
    p = base_3d()
    # knee - ankle = (0.3, 1.2, 0.4): horizontal sqrt(.09+.16)=0.5, shank sqrt(1.69)=1.3
    p['l_knee'] = (-1 + 0.3, -10 + 1.2, 0.4)
    a = frame_angles(skel(p), dim=3)
    np.testing.assert_allclose(a['l_knee_over_ankle'], [0.5 / 1.3], atol=1e-9)
    # pure depth offset (z only): knee - ankle = (0, 4, 3) -> 3/5
    p['l_knee'] = (-1, -6, 3)
    a = frame_angles(skel(p), dim=3)
    np.testing.assert_allclose(a['l_knee_over_ankle'], [0.6], atol=1e-9)


def test_wrist_height_sign_image_coords():
    p = base_2d()
    # arm raised straight up-right: elbow (1,0)+(3,-4), wrist +(3,-4) again; arm length 10, wrist 8 px above shoulder
    p['r_elbow'], p['r_wrist'] = (4, -4), (7, -8)
    a = frame_angles(skel(p), dim=2)
    np.testing.assert_allclose(a['r_wrist_height'], [0.8], atol=1e-9)
    # arm hanging (wrist below shoulder in image = larger y): 6 px below, arm length 6 -> -1
    np.testing.assert_allclose(a['l_wrist_height'], [-1.0], atol=1e-9)


def test_wrist_height_sign_3d_y_up():
    p = base_3d()
    p['r_elbow'], p['r_wrist'] = (4, 14, 0), (7, 18, 0)
    a = frame_angles(skel(p), dim=3)
    np.testing.assert_allclose(a['r_wrist_height'], [0.8], atol=1e-9)
    np.testing.assert_allclose(a['l_wrist_height'], [-1.0], atol=1e-9)


def test_zero_length_shank_gives_nan_not_error():
    p = base_2d()
    p['r_knee'] = p['r_ankle']
    a = frame_angles(skel(p), dim=2)
    assert np.isnan(a['r_knee_over_ankle'][0])


def test_frame_angles_vectorised_over_time():
    p = base_2d()
    J = {k: np.array([v, v], float) for k, v in p.items()}
    J['r_ankle'][1] = (6, 15)
    a = frame_angles(J, dim=2)
    np.testing.assert_allclose(a['r_knee'], [180, 90], atol=1e-6)


def test_rep_features_window_inclusive():
    sig = {'x': np.array([0., 5., 1., 9., 3., 100.])}
    f = rep_features(sig, 1, 4)
    assert f['x_min'] == 1.0 and f['x_max'] == 9.0 and f['x_range'] == 8.0
    assert abs(f['duration_s'] - 4 / 30) < 1e-12


def test_rep_features_ignores_nan_and_all_nan_window():
    sig = {'x': np.array([np.nan, 2., np.nan, 6., np.nan, np.nan, np.nan])}
    f = rep_features(sig, 0, 3)
    assert f['x_min'] == 2.0 and f['x_max'] == 6.0 and f['x_range'] == 4.0
    g = rep_features(sig, 4, 6)
    assert np.isnan(g['x_min']) and np.isnan(g['x_max']) and np.isnan(g['x_range'])
    assert abs(g['duration_s'] - 3 / 30) < 1e-12


def test_rep_features_empty_window():
    f = rep_features({'x': np.arange(5.)}, 10, 12)
    assert np.isnan(f['x_min'])


def test_working_side_dataset_subtypes():
    assert working_side(1, 'right arm') == 'r'
    assert working_side(4, 'right leg') == 'r'
    assert working_side(4, 'left leg') == 'l'
    assert working_side(5, 'front leg left') == 'l'
    assert working_side(5, 'front leg right') == 'r'
    assert working_side(6, float('nan')) is None
    assert working_side(2, None) is None
