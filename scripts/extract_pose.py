"""Run MediaPipe Pose Landmarker over videos; save per-frame 2D image landmarks, 3D world landmarks
and visibility to <out>/<video_stem>.npz. Usage: python scripts/extract_pose.py VIDEO_DIR OUT_DIR [--model full|heavy] [--workers 4]"""
import argparse, os, sys, glob
from concurrent.futures import ProcessPoolExecutor
import numpy as np


def run_one(args):
    path, out_dir, model = args
    import cv2, mediapipe as mp
    from mediapipe.tasks import python as mpt
    from mediapipe.tasks.python import vision
    out = os.path.join(out_dir, os.path.splitext(os.path.basename(path))[0] + '.npz')
    if os.path.exists(out):
        return out, 'cached'
    opts = vision.PoseLandmarkerOptions(
        base_options=mpt.BaseOptions(model_asset_path=f'models/pose_landmarker_{model}.task'),
        running_mode=vision.RunningMode.VIDEO, num_poses=1)
    lm = vision.PoseLandmarker.create_from_options(opts)
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w, h = cap.get(cv2.CAP_PROP_FRAME_WIDTH), cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    img2d, world, vis = [], [], []
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        r = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), int(i * 1000 / fps))
        if r.pose_landmarks:
            p = r.pose_landmarks[0]; q = r.pose_world_landmarks[0]
            img2d.append([[l.x * w, l.y * h] for l in p])
            world.append([[l.x, l.y, l.z] for l in q])
            vis.append([l.visibility for l in p])
        else:
            img2d.append(np.full((33, 2), np.nan)); world.append(np.full((33, 3), np.nan)); vis.append(np.zeros(33))
        i += 1
    cap.release(); lm.close()
    np.savez_compressed(out, img2d=np.array(img2d, np.float32), world=np.array(world, np.float32),
                        vis=np.array(vis, np.float32), fps=fps, size=np.array([w, h]))
    return out, i


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('video_dir'); ap.add_argument('out_dir')
    ap.add_argument('--model', default='full'); ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    vids = sorted(glob.glob(os.path.join(a.video_dir, '**', '*.mp4'), recursive=True) +
                  glob.glob(os.path.join(a.video_dir, '**', '*.avi'), recursive=True))
    print(len(vids), 'videos', flush=True)
    with ProcessPoolExecutor(a.workers) as ex:
        for out, n in ex.map(run_one, [(v, a.out_dir, a.model) for v in vids]):
            print(out, n, flush=True)
