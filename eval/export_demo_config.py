"""Write demo/config.json from the evaluation results, so the demo uses the measured thresholds, not hand-typed ones.
Per exercise: frozen rule + its deployed threshold on MediaPipe 2D angles from camera CAM (literature value, or the
value calibrated on dev persons 1-3), the test-person within-person AUROC of that arm, and the rep-count min_depth
chosen on dev persons in E2. 'validated' = lower end of the 95% CI of the test AUROC > 0.5.
Usage: python eval/export_demo_config.py [CAM=18]"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from formcheck.rules import RULES
from formcheck.data import segmentation, EXERCISES

NAMES_TR = {1: 'Kol yana açma', 2: 'Kol V-W', 3: 'Şınav', 4: 'Bacak yana açma', 5: 'Hamle (lunge)', 6: 'Squat (çömelme)'}
FEEDBACK_EN = {1: 'Keep your trunk still while raising the arm; do not lean.', 2: 'Raise your arms higher.',
               3: 'Do not let the hips sag or pike; keep shoulder-hip-ankle in a straight line.',
               4: 'Keep your upper body upright while lifting the leg; do not lean sideways.',
               5: 'Bend the rear knee more, down to about 90 degrees.',
               6: 'Do not push the knees far past the toes; sit the hips back.'}
VIS_JOINTS = {1: ['r_shoulder', 'r_hip', 'r_ankle'], 2: ['l_shoulder', 'r_shoulder', 'l_wrist', 'r_wrist'],
              3: ['l_shoulder', 'l_hip', 'l_ankle', 'r_shoulder', 'r_hip', 'r_ankle'], 4: ['l_shoulder', 'r_shoulder', 'l_hip', 'r_hip'],
              5: ['l_hip', 'l_knee', 'l_ankle', 'r_hip', 'r_knee', 'r_ankle'], 6: ['l_knee', 'l_ankle', 'r_knee', 'r_ankle']}
DIRECTION = {1: 'max', 2: 'max', 3: 'min', 4: 'min', 5: 'min', 6: 'min'}
# demo clip: demo/assets/squat_PM105_c18.mp4 = frames 780-1300 and 1690-2380 of PM_105 camera 18 (see README)
SAMPLE = dict(video='PM_105', exercise=6, cuts=[(780, 1300), (1690, 2380)], src='assets/squat_PM105_c18.mp4')


def sample_reps():
    s = segmentation(); s = s[s.video_id == SAMPLE['video']]
    out, offset = [], 0
    for a, b in SAMPLE['cuts']:
        for _, r in s[(s.first_frame >= a) & (s.last_frame <= b)].iterrows():
            out.append([int(r.first_frame - a + offset), int(r.last_frame - a + offset), int(r.correctness)])
        offset += b - a + 1
    return out


def main(cam=18):
    e3 = json.load(open(f'results/e3_mp_c{cam}.json', encoding='utf-8'))
    e2 = json.load(open('results/e2_reps.json', encoding='utf-8'))[f'mp_c{cam}']
    cfg = dict(visibility_min=0.5, source_camera=cam, exercises={})
    for ex, rule in RULES.items():
        k = f'Ex{ex} {EXERCISES[ex]}'; r = e3[k]
        cfg['exercises'][ex] = dict(
            name_tr=NAMES_TR[ex], name_en=EXERCISES[ex], rule=rule['name'], source=rule['source'],
            feedback_tr=rule['feedback_tr'], feedback_en=FEEDBACK_EN[ex], threshold=r['threshold'], threshold_kind=r['threshold_kind'],
            auroc=r['rule_auc']['within_auroc'], auroc_ci=r['rule_auc']['ci'], auroc_source=f'camera {cam}, test persons 4-10',
            validated=bool(r['rule_auc']['ci'][0] > 0.5), sens=r['sens_deployed'], spec=r['spec_deployed'], direction=DIRECTION[ex], min_depth=e2[k]['min_depth_dev'],
            side='r', vis_joints=VIS_JOINTS[ex])
    reps = sample_reps()
    cfg['sample'] = dict(src=SAMPLE['src'], exercise=SAMPLE['exercise'], reps=reps,
                         caption=f"Örnek: REHAB24-6, kişi 6 (test kişisi), squat, kamera 18; {sum(r[2] for r in reps)} doğru + "
                                 f"{sum(1 - r[2] for r in reps)} yanlış tekrar (veri etiketi). Sample: REHAB24-6 person 6 (held-out), squat, camera 18.")
    with open('demo/config.json', 'w', encoding='utf-8') as fh:
        json.dump(cfg, fh, indent=1, ensure_ascii=False)
    print(json.dumps(cfg, indent=1, ensure_ascii=False)[:3000])


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 18)
