"""Run MediaPipe Pose Landmarker over videos under several tracking settings, to compare jitter, background lock-on and
accuracy. Output per variant: <out>/<variant>/<video_stem>.npz with the same fields as scripts/extract_pose.py
(img2d px, world m, vis, fps, size) plus ms (per-frame inference time) and rejected (frames dropped by the guard),
so the REHAB24-6 evaluation code can read a variant folder through MP_CACHE.

Variants
  base     VIDEO mode, full model, default thresholds 0.5 / 0.5 / 0.5: what the demo and the published evaluation use.
  pres07   VIDEO mode, minPosePresenceConfidence 0.7: a weak track is dropped sooner, so the detector runs again.
  pres08   VIDEO mode, minPosePresenceConfidence 0.8 and minPoseDetectionConfidence 0.7.
  image    IMAGE mode: detector + landmarks on every frame, no tracking and no built-in smoothing.
  heavy    VIDEO mode, heavy model.
  guard    VIDEO mode + a causal plausibility check (GUARD below). A frame that fails is dropped (NaN) and the tracker
           is rebuilt, which forces the detector to run on the next frame (tasks-vision has no reset call).
  base_euro  not a MediaPipe run: base landmarks passed through the demo's display One Euro filter (derive command).

Usage
  python scripts/track_variants.py run VIDEO_DIR OUT_DIR --variants base,pres07,... [--workers 8] [--glob '**/*.mp4']
  python scripts/track_variants.py derive OUT_DIR   (writes OUT_DIR/base_euro from OUT_DIR/base)
Videos under VIDEO_DIR are matched recursively; output names are the video file stems, so REHAB24-6 videos produce the
names formcheck.mp expects. Existing outputs are skipped (delete them to re-run)."""
import argparse, glob, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
VARIANTS = {
    'base': dict(model='full', mode='video'),
    'pres07': dict(model='full', mode='video', pres=0.7),
    'pres08': dict(model='full', mode='video', pres=0.8, det=0.7),
    'image': dict(model='full', mode='image'),
    'heavy': dict(model='heavy', mode='video'),
    'guard': dict(model='full', mode='video', guard=True),
}
CORE = [11, 12, 23, 24, 25, 26, 27, 28]   # shoulders, hips, knees, ankles
# guard: fail when the trunk (shoulder centre to hip centre) is < 0.6x or > 1.6x its running median, when a core joint
# moves more than 0.5 trunk lengths in one frame, or when mean core visibility < 0.3. At most one rebuild per 10 frames.
GUARD = dict(trunk_lo=0.6, trunk_hi=1.6, jump=0.5, vis=0.3, ref_frames=60, ref_min=15, rebuild_gap=10)
# demo/index.html display filter (DISP)
EURO = dict(min_cutoff=1.0, beta=1.5, d_cutoff=1.0)


def make_landmarker(cfg):
    import mediapipe as mp
    from mediapipe.tasks import python as mpt
    from mediapipe.tasks.python import vision
    mode = vision.RunningMode.VIDEO if cfg['mode'] == 'video' else vision.RunningMode.IMAGE
    opts = vision.PoseLandmarkerOptions(
        base_options=mpt.BaseOptions(model_asset_path=os.path.join(REPO, 'models', f"pose_landmarker_{cfg['model']}.task")),
        running_mode=mode, num_poses=1, min_pose_detection_confidence=cfg.get('det', 0.5),
        min_pose_presence_confidence=cfg.get('pres', 0.5), min_tracking_confidence=cfg.get('track', 0.5))
    return vision.PoseLandmarker.create_from_options(opts)


def trunk_len(p):
    return float(np.hypot(*((p[11] + p[12]) / 2 - (p[23] + p[24]) / 2)))


class Guard:
    def __init__(self):
        self.ref, self.prev, self.last_rebuild = [], None, -10 ** 9

    def check(self, p, vis):
        """p (33,2) px. True = plausible."""
        tl = trunk_len(p)
        ok = float(np.mean(vis[CORE])) >= GUARD['vis']
        if len(self.ref) >= GUARD['ref_min']:
            r = float(np.median(self.ref))
            ok = ok and GUARD['trunk_lo'] * r <= tl <= GUARD['trunk_hi'] * r
            if self.prev is not None:
                ok = ok and float(np.max(np.linalg.norm(p[CORE] - self.prev[CORE], axis=1))) <= GUARD['jump'] * r
        if ok:
            self.ref = (self.ref + [tl])[-GUARD['ref_frames']:]
            self.prev = p
        return ok


def run_one(args):
    path, out_dir, name = args
    import cv2, mediapipe as mp
    cfg = VARIANTS[name]
    out = os.path.join(out_dir, name, os.path.splitext(os.path.basename(path))[0] + '.npz')
    if os.path.exists(out):
        return out, 'cached'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    lm = make_landmarker(cfg)
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w, h = cap.get(cv2.CAP_PROP_FRAME_WIDTH), cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    img2d, world, vis, ms, rejected = [], [], [], [], []
    guard = Guard() if cfg.get('guard') else None
    i, t_off, rebuilds = 0, 0, 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        im = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        t0 = time.perf_counter()
        r = lm.detect_for_video(im, int(i * 1000 / fps) - t_off) if cfg['mode'] == 'video' else lm.detect(im)
        ms.append((time.perf_counter() - t0) * 1000)
        rej = False
        if r.pose_landmarks:
            p = np.array([[l.x * w, l.y * h] for l in r.pose_landmarks[0]]); v = np.array([l.visibility for l in r.pose_landmarks[0]])
            q = np.array([[l.x, l.y, l.z] for l in r.pose_world_landmarks[0]])
            if guard is not None and not guard.check(p, v):
                rej = True
                if i - guard.last_rebuild >= GUARD['rebuild_gap']:
                    lm.close(); lm = make_landmarker(cfg); t_off = int(i * 1000 / fps); guard.last_rebuild = i; rebuilds += 1
                    guard.prev = None
        if r.pose_landmarks and not rej:
            img2d.append(p); world.append(q); vis.append(v)
        else:
            img2d.append(np.full((33, 2), np.nan)); world.append(np.full((33, 3), np.nan)); vis.append(np.zeros(33))
        rejected.append(rej)
        i += 1
    cap.release(); lm.close()
    tmp = out[:-4] + '.part.npz'   # write then rename, so a stopped run never leaves a truncated file that counts as done
    np.savez_compressed(tmp, img2d=np.array(img2d, np.float32), world=np.array(world, np.float32), vis=np.array(vis, np.float32),
                        fps=fps, size=np.array([w, h]), ms=np.array(ms, np.float32), rejected=np.array(rejected), rebuilds=rebuilds)
    os.replace(tmp, out)
    return out, i


def one_euro(x, t, scale, min_cutoff=EURO['min_cutoff'], beta=EURO['beta'], d_cutoff=EURO['d_cutoff']):
    """Causal One Euro filter, a port of oneEuro() in demo/index.html. x (T,) with NaN gaps (a gap restarts the filter),
    t (T,) seconds, scale (T,) trunk length in x's units (speed is measured in trunk lengths / s)."""
    a = lambda c, dt: 1 / (1 + 1 / (2 * np.pi * c * dt))
    y = np.full_like(x, np.nan); fx = None
    for k in range(len(x)):
        if not np.isfinite(x[k]):
            fx = None; continue
        if fx is None:
            fx, dx, ft = x[k], 0.0, t[k]
        else:
            dt = t[k] - ft
            if dt > 0:
                ft = t[k]; dx += a(d_cutoff, dt) * ((x[k] - fx) / dt - dx)
                fx += a(min_cutoff + beta * abs(dx) / scale[k], dt) * (x[k] - fx)
        y[k] = fx
    return y


def euro_landmarks(img, fps, **kw):
    T = len(img); t = np.arange(T) / fps
    tr = np.hypot(*((img[:, 11] + img[:, 12]) / 2 - (img[:, 23] + img[:, 24]) / 2).T)
    out = np.full_like(img, np.nan)
    for j in range(img.shape[1]):
        for c in range(2):
            out[:, j, c] = one_euro(img[:, j, c].astype(float), t, tr, **kw)
    return out


def derive(out_dir, name='base_euro', **kw):
    src, dst = os.path.join(out_dir, 'base'), os.path.join(out_dir, name)
    os.makedirs(dst, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(src, '*.npz'))):
        z = dict(np.load(f)); z['img2d'] = euro_landmarks(z['img2d'].astype(float), float(z['fps']), **kw).astype(np.float32)
        np.savez_compressed(os.path.join(dst, os.path.basename(f)), **z)
    print('derived', name, flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['run', 'derive'])
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--variants', default='base'); ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--glob', default='**/*.mp4')
    a = ap.parse_args()
    if a.cmd == 'derive':
        derive(a.paths[0]); sys.exit()
    vdir, odir = a.paths
    vids = sorted(glob.glob(os.path.join(vdir, a.glob), recursive=True))
    jobs = [(v, odir, n) for n in a.variants.split(',') for v in vids]
    print(len(vids), 'videos x', a.variants, flush=True)
    with ProcessPoolExecutor(a.workers) as ex:
        for out, n in ex.map(run_one, jobs):
            print(out, n, flush=True)
