import numpy as np
from formcheck.angles import angle_at, angle_to_vertical

def test_right_angle_2d():
    assert abs(angle_at([1,0],[0,0],[0,1]) - 90) < 1e-6

def test_straight_3d():
    assert abs(angle_at([0,0,1],[0,0,0],[0,0,-1]) - 180) < 1e-6

def test_vectorised():
    a=np.array([[1,0],[1,0]]); b=np.zeros((2,2)); c=np.array([[0,1],[-1,0]])
    np.testing.assert_allclose(angle_at(a,b,c),[90,180])

def test_vertical_image_coords():
    # image y grows downward; segment pointing straight up has 0 deg lean
    assert abs(angle_to_vertical([0,0],[0,-1])) < 1e-6
    assert abs(angle_to_vertical([0,0],[1,-1]) - 45) < 1e-6

def test_nan_propagates():
    assert np.isnan(angle_at([np.nan,0],[0,0],[0,1]))
