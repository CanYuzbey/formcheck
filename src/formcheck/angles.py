"""Joint-angle geometry shared by MediaPipe and motion-capture skeletons."""
import numpy as np


def angle_at(a, b, c):
    """Angle ABC in degrees (vertex at b). Works for 2D/3D points and batches (..., D)."""
    a, b, c = (np.asarray(x, float) for x in (a, b, c))
    v1, v2 = a - b, c - b
    n = np.linalg.norm(v1, axis=-1) * np.linalg.norm(v2, axis=-1)
    cos = np.sum(v1 * v2, axis=-1) / np.where(n == 0, np.nan, n)
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))


def angle_to_vertical(lower, upper, up=(0, -1)):
    """Angle in degrees between segment lower->upper and the 'up' direction.
    Default up=(0,-1) is image coordinates (y grows downward)."""
    lower, upper = np.asarray(lower, float), np.asarray(upper, float)
    v = upper - lower
    u = np.broadcast_to(np.asarray(up, float), v.shape)
    n = np.linalg.norm(v, axis=-1) * np.linalg.norm(u, axis=-1)
    cos = np.sum(v * u, axis=-1) / np.where(n == 0, np.nan, n)
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))
