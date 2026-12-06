"""Python/JS parity of the browser demo (demo/index.html) against formcheck.features / formcheck.rules / stream_reps.
scripts/js_parity.mjs extracts frameSignals, countSignal, ruleScore, newState, step from the live demo/index.html and
runs them under Node on the MediaPipe landmarks of PM_105 camera 18 (pixel coordinates); this file runs the Python side
on the same landmarks (counter timestamps i*1000/30 ms on both sides) and compares per-frame signals, per-rep rule scores (on identical frame sets) and rep counts.
Sequences: the full video, and the demo's sample clip (frames 780-1300 + 1690-2380, eval/export_demo_config.py).
Run directly (python tests/test_js_parity.py) to write results/js_parity.json. Skips when node is missing."""
import json, os, shutil, subprocess, sys, tempfile
import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'src')); sys.path.insert(0, os.path.join(ROOT, 'eval'))
NPZ = os.path.join(ROOT, 'results', 'cache', 'mp_full', 'PM_105-Camera18-30fps-transposed.npz')
MPI = dict(nose=0, l_shoulder=11, r_shoulder=12, l_elbow=13, r_elbow=14, l_wrist=15, r_wrist=16,
           l_hip=23, r_hip=24, l_knee=25, r_knee=26, l_ankle=27, r_ankle=28)  # as in demo/index.html
SAMPLE_CUTS = [(780, 1300), (1690, 2380)]
SIDE = 'r'  # demo default; only side 'r' is compared (the side selector is being added to the demo in parallel)
TOL = 1e-6
UNILATERAL = (1, 4, 5)  # exercises with a working side in Segmentation.csv (exercise_subtype)


def find_node():
    n = shutil.which('node')
    if n:
        return n
    p = 'C:/Program Files/nodejs/node.exe'
    return p if os.path.exists(p) else None


def run_parity(node):
    from formcheck.data import MP, to_common
    from formcheck.features import frame_angles, rep_features
    from formcheck.rules import score
    from formcheck.stream_reps import stream_rep_frames
    from e2_reps import counting_signal
    from features_mocap import rename_sides

    z = np.load(NPZ); img = z['img2d'].astype(float); T = len(img)
    cfg = json.load(open(os.path.join(ROOT, 'demo', 'config.json'), encoding='utf-8'))
    exs = [int(k) for k in cfg['exercises']]
    seqs = {'full_video': list(range(T)), 'sample_clip': [i for a, b in SAMPLE_CUTS for i in range(a, b + 1)]}
    jl = lambda p: None if not np.isfinite(p).all() else [float(p[0]), float(p[1])]
    joints = [{k: jl(img[t, i]) for k, i in MPI.items()} for t in range(T)]

    with tempfile.TemporaryDirectory() as tmp:
        ip, op = os.path.join(tmp, 'in.json'), os.path.join(tmp, 'out.json')
        with open(ip, 'w', encoding='utf-8') as fh:
            json.dump(dict(joints=joints, sequences=seqs, exercises=exs, side=SIDE), fh)
        subprocess.run([node, os.path.join(ROOT, 'scripts', 'js_parity.mjs'), ip, op], check=True, cwd=ROOT)
        js = json.load(open(op, encoding='utf-8'))

    sig = frame_angles(to_common(img, MP), 2)
    keys = sorted(js['signals'][0].keys())
    nan_ = lambda v: np.nan if v is None else v
    sig_diff, nan_mismatch = {}, 0
    for k in keys:
        a = np.array([nan_(s[k]) for s in js['signals']], float); b = np.asarray(sig[k], float)
        nan_mismatch += int((np.isfinite(a) != np.isfinite(b)).sum())
        m = np.isfinite(a) & np.isfinite(b)
        sig_diff[k] = float(np.max(np.abs(a[m] - b[m]))) if m.any() else 0.0

    out = dict(clip='PM_105 camera 18 (MediaPipe pixel coords)', side=SIDE, n_frames=T, extracted=js['extracted'],
               signals_max_abs_diff=max(sig_diff.values()), signals_max_abs_diff_per_key=sig_diff,
               signals_nan_mismatch=nan_mismatch, runs={})
    worst_score, all_counts_equal, all_frames_equal = 0.0, True, True
    for seq, idx in seqs.items():
        idx = np.asarray(idx)
        for ex in exs:
            e = cfg['exercises'][str(ex)]
            x, direction = counting_signal(ex, sig, 'right' if SIDE == 'r' else 'left')
            assert direction == e['direction']
            py_reps = [[int(idx[i]) for i in f] for f in stream_rep_frames(x[idx], direction, e['stream_min_depth'], fps=30)]
            jr = js['runs'][seq][str(ex)]
            js_reps = [r['frames'] for r in jr['reps']]
            frames_equal = py_reps == js_reps
            # rule scores of every exercise's rule on each JS rep's frames (identical frame sets on both sides)
            sdiff = 0.0; nan_mm = 0
            for r in jr['reps']:
                fr = np.asarray(r['frames'])
                f0 = rep_features({k: np.asarray(v)[fr] for k, v in sig.items()}, 0, len(fr) - 1)
                for ee in exs:
                    # as eval/features_mocap.build: sides renamed to w_/o_ only for unilateral exercises (1, 4, 5)
                    f = rename_sides(f0, SIDE if ee in UNILATERAL else None)
                    p, j = score(ee, f), nan_(r['scores'][str(ee)])
                    if np.isfinite(p) != np.isfinite(j):
                        nan_mm += 1
                    elif np.isfinite(p):
                        sdiff = max(sdiff, abs(p - j))
            out['runs'][f'{seq} ex{ex}'] = dict(stream_min_depth=e['stream_min_depth'], count_js=jr['count'], count_py=len(py_reps),
                                               rep_frames_identical=frames_equal, rule_score_max_abs_diff=sdiff,
                                               rule_score_nan_mismatch=nan_mm)
            worst_score = max(worst_score, sdiff)
            all_counts_equal &= jr['count'] == len(py_reps); all_frames_equal &= frames_equal
    out['rule_score_max_abs_diff'] = worst_score
    out['counts_equal'] = bool(all_counts_equal); out['rep_frames_identical'] = bool(all_frames_equal)
    out['count_max_abs_diff'] = max(abs(r['count_js'] - r['count_py']) for r in out['runs'].values())
    out['squat_counts'] = {s: out['runs'][f'{s} ex6']['count_js'] for s in seqs}
    out['sample_clip_annotated_reps'] = len(cfg['sample']['reps'])
    return out


@pytest.mark.skipif(find_node() is None, reason='node not installed')
@pytest.mark.skipif(not os.path.exists(NPZ), reason='MediaPipe cache missing')
def test_js_python_parity():
    r = run_parity(find_node())
    assert r['signals_max_abs_diff'] < TOL and r['signals_nan_mismatch'] == 0
    assert r['counts_equal'] and r['rep_frames_identical']
    assert r['rule_score_max_abs_diff'] < TOL
    assert all(v['rule_score_nan_mismatch'] == 0 for v in r['runs'].values())


if __name__ == '__main__':
    node = find_node()
    if node is None:
        sys.exit('node not found')
    res = run_parity(node)
    with open(os.path.join(ROOT, 'results', 'js_parity.json'), 'w', encoding='utf-8') as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ('runs', 'signals_max_abs_diff_per_key')}, indent=1))
    for k, v in res['runs'].items():
        print(k, v)
