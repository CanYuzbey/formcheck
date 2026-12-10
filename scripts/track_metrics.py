"""Tracking-quality metrics that need no ground truth, per video and per variant (output of scripts/track_variants.py).

  detected    share of frames with a pose (after the guard, if any)
  ms          median inference time per frame on this computer (relative between variants only; not phone speed)
  jitter      high-frequency landmark noise: median distance between each core landmark and a centred Savitzky-Golay fit
              (0.3 s window, order 2) of its own track, in % of the clip's median trunk length. Real movement is slow
              compared with 0.3 s and is mostly kept by the fit, so this measures shiver, not motion.
  ang_jitter  the same on the 2D knee, hip, elbow and shoulder angles, in degrees
  jumps       share of consecutive detected frame pairs where a core landmark moves > 0.5 trunk lengths (implausible at
              30 fps: a typical sign of the track jumping to something else)
  drift       share of detected frames whose hip centre is > 1 trunk length from the clip's median hip centre. For
              exercises done on the spot this flags the skeleton sitting on someone or something else (lock-on).
  rejected    share of frames the guard variant dropped; rebuilds = times it restarted the tracker
  bad_trunk   share of detected frames whose trunk length is < 0.6x or > 1.6x the clip median (skeleton shrunk or
              stretched over background)
Optional manifest CSV (columns clip,kind,start_s,end_s,expected_reps,exercise) for your own recordings:
  kind=still  -> still_sd: SD of each core landmark over [start_s, end_s] while the person holds still, % trunk
  kind=absent -> lockon_s: seconds with a skeleton between start_s + 0.5 s and end_s (person out of frame);
                 reacquire_s: seconds from end_s until a pose is found again
  kind=reps   -> rep count of the demo's streaming counter (demo/config.json) against expected_reps
Usage: python scripts/track_metrics.py OUT_DIR [--manifest m.csv] [--group-by REGEX] > table.md"""
import argparse, glob, json, os, re, sys
import numpy as np, pandas as pd
from scipy.signal import savgol_filter

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, 'src')); sys.path.insert(0, os.path.join(REPO, 'eval'))
from formcheck.data import MP, to_common
from formcheck.features import frame_angles

CORE = [11, 12, 23, 24, 25, 26, 27, 28, 13, 14, 15, 16]
ANG = ['l_knee', 'r_knee', 'l_hip', 'r_hip', 'l_elbow', 'r_elbow', 'l_shoulder', 'r_shoulder']


def runs(mask):
    """(start, end) index pairs of True runs."""
    d = np.diff(np.r_[0, mask.astype(int), 0]); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def sg_resid(x, win):
    """|x - SG fit| on finite runs of length >= 2*win; NaN elsewhere."""
    out = np.full(len(x), np.nan)
    for a, b in runs(np.isfinite(x)):
        if b - a >= 2 * win:
            out[a:b] = np.abs(x[a:b] - savgol_filter(x[a:b], win, 2))
    return out


def metrics(z):
    img = z['img2d'].astype(float); fps = float(z['fps']); T = len(img)
    win = max(5, int(round(0.3 * fps)) | 1)
    det = np.isfinite(img[:, CORE, 0]).all(1)
    tr = np.hypot(*((img[:, 11] + img[:, 12]) / 2 - (img[:, 23] + img[:, 24]) / 2).T)
    trm = np.nanmedian(tr) if det.any() else np.nan
    res = np.array([sg_resid(img[:, j, c], win) for j in CORE for c in range(2)])
    A = frame_angles(to_common(img, MP), 2)
    ares = np.array([sg_resid(np.asarray(A[k], float), win) for k in ANG])
    pair = det[1:] & det[:-1]
    # jumps only count landmarks the model itself calls visible (>= 0.5) in both frames, so an occluded far-side arm
    # swinging around does not count as the track jumping
    vis = z['vis'][:, CORE] >= 0.5; step = np.linalg.norm(img[1:, CORE] - img[:-1, CORE], axis=2)
    step[~(vis[1:] & vis[:-1])] = np.nan
    mv = np.nanmax(np.where(np.isfinite(step).any(1)[:, None], step, 0), axis=1)
    hip = (img[:, 23] + img[:, 24]) / 2; hc = np.nanmedian(hip[det], axis=0) if det.any() else np.array([np.nan, np.nan])
    return dict(frames=T, detected=det.mean(), ms=float(np.median(z['ms'])) if 'ms' in z else np.nan,
                jitter=100 * np.nanmedian(res) / trm if np.isfinite(res).any() else np.nan,
                ang_jitter=np.nanmedian(ares) if np.isfinite(ares).any() else np.nan,
                jumps=float((mv[pair] > 0.5 * trm).mean()) if pair.any() else np.nan,
                bad_trunk=float(((tr[det] < 0.6 * trm) | (tr[det] > 1.6 * trm)).mean()) if det.any() else np.nan,
                drift=float((np.linalg.norm(hip[det] - hc, axis=1) > trm).mean()) if det.any() else np.nan,
                rejected=float(z['rejected'].mean()) if 'rejected' in z else 0.0,
                rebuilds=int(z['rebuilds']) if 'rebuilds' in z else 0)


def manifest_metrics(z, row, cfg):
    img = z['img2d'].astype(float); fps = float(z['fps'])
    a, b = int(row.start_s * fps), int(row.end_s * fps)
    det = np.isfinite(img[:, CORE, 0]).all(1)
    out = {}
    if row.kind == 'still':
        seg = img[a:b][det[a:b]][:, CORE]
        tr = np.nanmedian(np.hypot(*((seg[:, 0] + seg[:, 1]) / 2 - (seg[:, 2] + seg[:, 3]) / 2).T))
        out['still_sd'] = 100 * float(np.nanmedian(np.nanstd(seg, axis=0))) / tr
    elif row.kind == 'absent':
        out['lockon_s'] = float(np.isfinite(img[a + int(0.5 * fps):b, 11, 0]).sum()) / fps
        after = np.where(det[b:])[0]
        out['reacquire_s'] = float(after[0]) / fps if len(after) else np.nan
    elif row.kind == 'reps':
        from formcheck.stream_reps import stream_reps
        from e2_reps import counting_signal
        ex = int(row.exercise); e = cfg['exercises'][str(ex)]
        sig = frame_angles(to_common(img, MP), 2)
        x, direction = counting_signal(ex, sig, 'right')
        n = len(stream_reps(np.asarray(x, float)[a:b], direction, e.get('stream_min_depth', e['min_depth']), fps=fps))
        out['reps'] = n; out['rep_err'] = n - int(row.expected_reps)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out_dir'); ap.add_argument('--manifest'); ap.add_argument('--group-by', default=None,
                    help='regex with one group applied to the clip name, e.g. "_(V[A-Z]+)_" for MobiPhysio variations')
    ap.add_argument('--csv')
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(REPO, 'demo', 'config.json'), encoding='utf-8'))
    man = pd.read_csv(a.manifest) if a.manifest else None
    rows = []
    for vdir in sorted(d for d in glob.glob(os.path.join(a.out_dir, '*')) if os.path.isdir(d)):
        var = os.path.basename(vdir)
        for f in sorted(glob.glob(os.path.join(vdir, '*.npz'))):
            clip = os.path.splitext(os.path.basename(f))[0]; z = np.load(f)
            r = dict(variant=var, clip=clip, **metrics(z))
            if man is not None:
                for _, m in man[man['clip'] == clip].iterrows():
                    r.update(manifest_metrics(z, m, cfg))
            if a.group_by:
                g = re.search(a.group_by, clip); r['group'] = g.group(1) if g else 'other'
            rows.append(r)
    df = pd.DataFrame(rows)
    if a.csv:
        df.to_csv(a.csv, index=False)
    keys = ['variant'] + (['group'] if a.group_by else [])
    num = [c for c in df.columns if c not in ('variant', 'clip', 'group')]
    agg = df.groupby(keys)[num].agg(lambda s: s.sum() if s.name in ('frames', 'rebuilds') else s.mean()).reset_index()
    for c in ('detected', 'jumps', 'bad_trunk', 'drift', 'rejected'):
        agg[c] = (100 * agg[c]).round(2).astype(str) + '%'
    print(agg.round(3).to_markdown(index=False))


if __name__ == '__main__':
    main()
