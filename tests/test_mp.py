import numpy as np
from formcheck.mp import load_mp, mp_joints, mp_signals
from formcheck.data import MP


def write_npz(tmp_path, vid, cam, img2d, world, vis):
    name = f'{vid}-Camera17-30fps.npz' if cam == 17 else f'{vid}-Camera18-30fps-transposed.npz'
    np.savez(tmp_path / name, img2d=img2d, world=world, vis=vis)


def fake(T=2):
    rng = np.random.default_rng(0)
    return (rng.normal(size=(T, 33, 2)).astype(np.float32), rng.normal(size=(T, 33, 3)).astype(np.float32),
            rng.random((T, 33)).astype(np.float32))


def test_load_mp_missing_returns_none(tmp_path):
    assert load_mp('PM_000', 18, cache=str(tmp_path)) is None
    assert mp_joints('PM_000', 18, cache=str(tmp_path)) is None
    assert mp_signals(18, cache=str(tmp_path))('PM_000', 6) is None


def test_load_mp_file_names_per_camera(tmp_path):
    img, w, v = fake()
    write_npz(tmp_path, 'PM_001', 17, img, w, v)
    d = load_mp('PM_001', 17, cache=str(tmp_path))
    np.testing.assert_array_equal(d['img2d'], img)
    np.testing.assert_array_equal(d['world'], w)
    np.testing.assert_array_equal(d['vis'], v)
    assert load_mp('PM_001', 18, cache=str(tmp_path)) is None


def test_mp_joints_2d_maps_landmarks(tmp_path):
    img, w, v = fake()
    write_npz(tmp_path, 'PM_002', 18, img, w, v)
    J = mp_joints('PM_002', 18, mode='2d', cache=str(tmp_path))
    assert set(J) == set(MP)
    np.testing.assert_allclose(J['l_shoulder'], img[:, 11])
    np.testing.assert_allclose(J['r_ankle'], img[:, 28])
    assert J['l_shoulder'].dtype == float


def test_mp_joints_world_flips_y_only(tmp_path):
    img, w, v = fake()
    write_npz(tmp_path, 'PM_003', 18, img, w, v)
    J = mp_joints('PM_003', 18, mode='world', cache=str(tmp_path))
    np.testing.assert_allclose(J['r_wrist'][:, 0], w[:, 16, 0], rtol=1e-6)
    np.testing.assert_allclose(J['r_wrist'][:, 1], -w[:, 16, 1], rtol=1e-6)
    np.testing.assert_allclose(J['r_wrist'][:, 2], w[:, 16, 2], rtol=1e-6)


def test_world_flip_gives_positive_wrist_height_for_raised_arm(tmp_path):
    # MediaPipe world is y-down: a wrist raised above the shoulder has a more negative y.
    w = np.zeros((1, 33, 3), np.float32)
    pts = {11: (-.2, -.5, 0), 12: (.2, -.5, 0), 23: (-.1, 0, 0), 24: (.1, 0, 0),
           25: (-.1, .4, 0), 26: (.1, .4, 0), 27: (-.1, .8, 0), 28: (.1, .8, 0),
           13: (-.2, -.8, 0), 15: (-.2, -1.1, 0),       # left arm straight up: arm 0.6, wrist 0.6 above shoulder
           14: (.2, -.2, 0), 16: (.2, .1, 0)}            # right arm straight down
    for i, p in pts.items():
        w[0, i] = p
    img = np.zeros((1, 33, 2), np.float32)
    write_npz(tmp_path, 'PM_004', 17, img, w, np.ones((1, 33), np.float32))
    sig = mp_signals(17, mode='world', cache=str(tmp_path))('PM_004', 2)
    np.testing.assert_allclose(sig['l_wrist_height'], [1.0], atol=1e-6)
    np.testing.assert_allclose(sig['r_wrist_height'], [-1.0], atol=1e-6)
    np.testing.assert_allclose(sig['trunk_lean'], [0.0], atol=1e-4)
    np.testing.assert_allclose(sig['l_knee'], [180.0], atol=1e-3)


def test_mp_signals_2d_uses_image_convention(tmp_path):
    # image px, y down: wrist above shoulder = smaller y
    img = np.zeros((1, 33, 2), np.float32)
    pts = {11: (100, 100), 12: (140, 100), 23: (105, 200), 24: (135, 200), 25: (105, 250), 26: (135, 250),
           27: (105, 300), 28: (135, 300), 13: (100, 70), 15: (100, 40), 14: (140, 130), 16: (140, 160)}
    for i, p in pts.items():
        img[0, i] = p
    write_npz(tmp_path, 'PM_005', 18, img, np.zeros((1, 33, 3), np.float32), np.ones((1, 33), np.float32))
    sig = mp_signals(18, mode='2d', cache=str(tmp_path))('PM_005', 2)
    np.testing.assert_allclose(sig['l_wrist_height'], [1.0], atol=1e-6)
    np.testing.assert_allclose(sig['r_wrist_height'], [-1.0], atol=1e-6)
    np.testing.assert_allclose(sig['trunk_lean'], [0.0], atol=1e-6)
