"""Lock-on test clips: copy a video, but for one window of ABSENT_S seconds paint the person out of the picture
(OpenCV inpainting over their bounding box, padded), so the frame shows only background. A tracker that keeps drawing a
skeleton during that window has locked onto the background; the time to find the person again after the window is the
re-acquisition time. The person's box comes from existing landmarks (any track_variants.py output for the video).
Writes OUT_DIR/<stem>_drop.mp4 and appends rows to OUT_DIR/manifest.csv (kind=absent, start_s, end_s) for
scripts/track_metrics.py --manifest. The inpainted region is a smeared background, not a real empty room: this is a
proxy for "the person stepped out of frame".
Usage: python scripts/make_dropout_clips.py LANDMARK_DIR OUT_DIR VIDEO [VIDEO ...] [--start 0.4] [--absent 3]"""
import argparse, csv, os
import cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('lm_dir'); ap.add_argument('out_dir'); ap.add_argument('videos', nargs='+')
ap.add_argument('--start', type=float, default=0.4, help='window start as a fraction of the clip length')
ap.add_argument('--absent', type=float, default=3.0); ap.add_argument('--max-s', type=float, default=30.0)
a = ap.parse_args()
os.makedirs(a.out_dir, exist_ok=True)
man = os.path.join(a.out_dir, 'manifest.csv'); new = not os.path.exists(man)
with open(man, 'a', newline='') as fh:
    w = csv.writer(fh)
    if new:
        w.writerow(['clip', 'kind', 'start_s', 'end_s', 'expected_reps', 'exercise'])
    for v in a.videos:
        stem = os.path.splitext(os.path.basename(v))[0]
        img = np.load(os.path.join(a.lm_dir, stem + '.npz'))['img2d']
        cap = cv2.VideoCapture(v); fps = cap.get(cv2.CAP_PROP_FPS) or 30
        n = min(int(cap.get(cv2.CAP_PROP_FRAME_COUNT)), int(a.max_s * fps), len(img))
        s0 = int(a.start * n); s1 = min(n - int(2 * fps), s0 + int(a.absent * fps))
        W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        # one box covering the person over the whole window (+25% padding), from frames where they were detected
        pts = img[max(0, s0 - int(fps)):s1 + int(fps)].reshape(-1, 2); pts = pts[np.isfinite(pts).all(1)]
        if len(pts) == 0:
            print('no landmarks, skipped', stem); continue
        x0, y0 = np.percentile(pts, 1, axis=0); x1, y1 = np.percentile(pts, 99, axis=0)
        px, py = 0.25 * (x1 - x0) + 10, 0.15 * (y1 - y0) + 10
        x0, x1 = int(max(0, x0 - px)), int(min(W, x1 + px)); y0, y1 = int(max(0, y0 - py)), int(min(H, y1 + py))
        mask = np.zeros((H, W), np.uint8); mask[y0:y1, x0:x1] = 255
        out = os.path.join(a.out_dir, stem + '_drop.mp4')
        wr = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*'mp4v'), fps, (W, H))
        for i in range(n):
            ok, f = cap.read()
            if not ok:
                break
            if s0 <= i < s1:
                small = cv2.resize(f, (W // 4, H // 4)); m = cv2.resize(mask, (W // 4, H // 4))
                fill = cv2.resize(cv2.inpaint(small, m, 5, cv2.INPAINT_TELEA), (W, H))
                f = np.where(mask[..., None] > 0, fill, f)
            wr.write(f)
        wr.release(); cap.release()
        w.writerow([stem + '_drop', 'absent', round(s0 / fps, 3), round(s1 / fps, 3), '', ''])
        print('wrote', out, f'absent {s0 / fps:.1f}-{s1 / fps:.1f} s', flush=True)
