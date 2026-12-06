"""E3 on camera-derived angles. Builds per-rep features and runs eval/e3_correctness.py for:
  mocap2d_c17 / mocap2d_c18 : mocap joints projected into each camera (2D angles; isolates the 2D-projection cost)
  mp_c17 / mp_c18           : MediaPipe 2D image landmarks from each camera's video (the phone-camera arm, prereg)
  mpworld_c17 / mpworld_c18 : MediaPipe 3D world landmarks (exploratory, not pre-registered)
Rules and literature thresholds are the frozen ones; calibrated thresholds and ML baselines are refit on dev persons
of the same source, exactly as for the mocap arm. Usage: python eval/e3_mp.py [label ...]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, os.path.dirname(__file__))
from features_mocap import build
from e3_correctness import main as e3
from formcheck.mp import mp_signals

SOURCES = {
    'mocap2d_c17': dict(source='c17'), 'mocap2d_c18': dict(source='c18'),
    'mp_c17': dict(signals_fn=mp_signals(17, '2d')), 'mp_c18': dict(signals_fn=mp_signals(18, '2d')),
    'mpworld_c17': dict(signals_fn=mp_signals(17, 'world')), 'mpworld_c18': dict(signals_fn=mp_signals(18, 'world')),
}

if __name__ == '__main__':
    labels = sys.argv[1:] or list(SOURCES)
    os.makedirs('results/cache', exist_ok=True)
    for lab in labels:
        df = build(**SOURCES[lab])
        p = f'results/cache/features_{lab}.pkl'
        df.to_pickle(p)
        print(lab, df.shape, flush=True)
        e3(p, lab)
