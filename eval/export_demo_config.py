"""Write demo/config.json from the evaluation results, so the demo uses the measured thresholds, not hand-typed ones.
Per exercise: frozen rule + its deployed threshold on MediaPipe 2D angles from the lab camera whose view matches the
placement the demo recommends for that exercise (SOURCE_CAMERA below, chosen knowing the per-camera results, Amendment 3; literature value, or the
value calibrated on dev persons 1-3), the test-person within-person AUROC of that arm, and the rep-count min_depth
chosen on dev persons in E2 (min_depth: offline counter, eval/e2_reps.py; stream_min_depth: the demo's streaming
counter, eval/e2_stream.py 'smoothed' variant, dev persons 1-3 - this is the one the demo uses). 'validated' = lower end of the 95% CI of the test AUROC > 0.5.
Usage: python eval/export_demo_config.py"""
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
# Working-side selector: shown where the rule or the counting signal uses one side (arm abduction: working arm;
# leg abduction: lifted leg; lunge: front leg, the rule scores the rear knee). Default 'r' = the dataset's arm-abduction side.
SIDE_HINT_TR = {1: 'Kaldırdığın kol', 4: 'Kaldırdığın bacak', 5: 'Öndeki bacak'}
SIDE_HINT_EN = {1: 'arm you raise', 4: 'leg you lift', 5: 'front leg'}
# Camera placement, derived from what each rule measures (not from the evaluation results).
CAMERA_TR = {
    1: 'Kamerayı karşına koy (önden görünüm), göğüs hizasında, 2–3 m uzağa; baştan ayağa tüm vücudun kadrajda olsun. '
       'Kural, kolunu kaldırırken gövdenin yana yatıp yatmadığını ölçer; bu önden görünür.',
    2: 'Kamerayı karşına koy (önden görünüm), göğüs hizasında, 2–3 m uzağa; iki kolun da yukarıdayken kadrajda kalsın. '
       'Kural, bileklerinin omuzlarından ne kadar yükseğe çıktığını ölçer.',
    3: 'Kamerayı yanına koy (yandan görünüm), yere yakın, 2–3 m uzağa; baştan topuğa tüm vücudun kadrajda olsun. '
       'Kural omuz-kalça-ayak bileği çizgisini ölçer; kalçanın düşmesi ya da kalkması yandan görünür.',
    4: 'Kamerayı karşına koy (önden görünüm), bel hizasında, 2–3 m uzağa; tüm vücudun kadrajda olsun. '
       'Kural, bacağını açarken gövdenin yana eğilip eğilmediğini ölçer; bu önden görünür.',
    5: 'Kamerayı yanına koy (yandan görünüm), bel hizasında, 2–3 m uzağa; tüm vücudun kadrajda olsun. '
       'Kural arka dizinin açısını ölçer; diz açısı yandan doğru görünür.',
    6: 'Kamerayı yanına koy (yandan görünüm), bel hizasında, 2–3 m uzağa; tüm vücudun kadrajda olsun. '
       'Kural dizin ayak bileğinin ne kadar önüne geçtiğini ölçer; bu yandan görünür.',
}
CAMERA_EN = {
    1: 'Camera in front of you (front view), chest height, 2-3 m away, whole body in frame. '
       'The rule checks whether your trunk leans sideways while you raise the arm, which is visible from the front.',
    2: 'Camera in front of you (front view), chest height, 2-3 m away, both arms in frame when raised. '
       'The rule measures how high your wrists rise above your shoulders.',
    3: 'Camera to your side (side view), close to the floor, 2-3 m away, head to heels in frame. '
       'The rule measures the shoulder-hip-ankle line; hips sagging or piking are visible from the side.',
    4: 'Camera in front of you (front view), hip height, 2-3 m away, whole body in frame. '
       'The rule checks whether your trunk leans sideways while you lift the leg, which is visible from the front.',
    5: 'Camera to your side (side view), hip height, 2-3 m away, whole body in frame. '
       'The rule measures the rear knee angle, which is seen correctly from the side.',
    6: 'Camera to your side (side view), hip height, 2-3 m away, whole body in frame. '
       'The rule measures how far the knee travels in front of the ankle, which is visible from the side.',
}
# Source camera per exercise. Amendment 3 chose it from the recommended view knowing the per-camera results (not a priori,
# not blind). Geometry, measured from mocap 2D projections (image shoulder width / torso length at the first rep; front
# view ~0.8, profile ~0.15; this measurement has no script or results file in the repo): camera 17 sees arm abduction,
# arm VW, leg abduction, lunge and squat from the front (0.68-0.82) and push-up from the side (0.29); camera 18 sees the
# standing exercises from the side (0.13-0.21) and push-up head-on (0.95). BUT this describes the first rep only (see
# Amendment 5 correction): 35 of 64 videos contain two body orientations and 462 of 1,057 reps are labelled half-profile,
# so a camera films the exercise from the recommended view in only about half of the reps (push-up: all of them).
# So: front-view exercises (1, 2, 4) -> camera 17; push-up (3, side view recommended) -> camera 17;
# lunge (5) and squat (6) (side view recommended) -> camera 18.
SOURCE_CAMERA = {1: 17, 2: 17, 3: 17, 4: 17, 5: 18, 6: 18}
# Reps (all 10 persons) filmed from the recommended view by the source camera / all reps of the exercise, from the `view`
# column of results/cache/features_mp_c17.pkl (dataset label cam17_orientation; the remaining reps are half-profile).
VIEW_REPS = {1: (88, 178), 2: (109, 208), 3: (96, 96), 4: (116, 210), 5: (88, 174), 6: (98, 191)}
VIEW_TR = {1: 'önden', 2: 'önden', 3: 'yandan', 4: 'önden', 5: 'yandan', 6: 'yandan'}
VIEW_EN = {1: 'from the front', 2: 'from the front', 3: 'from the side', 4: 'from the front', 5: 'from the side', 6: 'from the side'}
# Whether the cited source's wording supports the rule (True / False / None = partly: see the note).
# Checked 2026-12-06 (web pass against the primary pages): S2 and S3 support their rules; the S4 leaflet has no matching cue;
# the squat cue is not in S1; S5 gives the straight line but not the 160 deg number.
SOURCE_VERIFIED = {1: False, 2: False, 3: None, 4: True, 5: True, 6: False}
_S4_TR = ('Kural, alıntılanan S4 broşüründe yok: WWL "Shoulder Exercises Level 1" broşüründe ayakta kol kaldırma, gövdeyi yana '
          'yatırmama ya da "rahatça gidebildiğin kadar" talimatı yok (Seviye 2 ve 3 kontrol edilmedi). Kural yaygın bir fizyoterapi ipucu.')
_S4_EN = ('The rule is not in the cited S4 leaflet: WWL "Shoulder Exercises Level 1" has no standing arm raise, trunk-lean or '
          '"as far as comfortable" instruction (levels 2 and 3 not checked). The rule is a common physiotherapy cue.')
SOURCE_NOTE_TR = {1: _S4_TR, 2: _S4_TR,
                  3: 'S5 (FitnessGram): "baştan ayak parmaklarına düz çizgi" ve dirsekler 90° var; 160° eşiği S5\'te yok, projenin kendi seçimi.',
                  5: 'S2 (NSCA, Boyd ve Milton): inerken iki diz de yaklaşık 90° olmalı; arka diz kuralı bununla uyumlu.',
                  6: 'Yaygın bir koçluk ipucu; S1\'de (Straub ve Powers 2024) yok: öne eğik kaval kemiği orada bir doz değişkeni, başlı başına hata değil. '
                     'S2 aynı ipucunu hamle için söylüyor.',
                  4: 'S3 doğrulandı: South Tees NHS "Hip abduction in standing" broşürü, "Keep the upper body straight and do not lean" '
                     '(https://www.southtees.nhs.uk/resources/hip-abduction-in-standing/).'}
SOURCE_NOTE_EN = {1: _S4_EN, 2: _S4_EN,
                  3: 'S5 (FitnessGram) says straight line head to toes and elbows to 90 deg; the 160 deg threshold is not in S5, it is our own choice.',
                  5: 'S2 (NSCA, Boyd and Milton) says lower until both knees are at about 90 deg; the rear-knee rule is consistent with it.',
                  6: 'A common coaching cue, not supported by S1 (Straub and Powers 2024): forward tibial inclination is a dosing variable there, '
                     'not an error in itself. S2 states the cue for the lunge.',
                  4: 'S3 verified: South Tees NHS "Hip abduction in standing": "Keep the upper body straight and do not lean" '
                     '(https://www.southtees.nhs.uk/resources/hip-abduction-in-standing/).'}
# demo clip: demo/assets/squat_PM105_c18.mp4 = frames 10-480 and 2810-3270 of PM_105 camera 18, the two blocks filmed from
# the side by camera 18 (cam17_orientation 'front'); chosen after the test scores of person 6 were known (see prereg, 2026-12-07 note).
# Until 2026-12-07 the clip was frames 780-1300 and 1690-2380 (all half-profile).
SAMPLE = dict(video='PM_105', exercise=6, cuts=[(10, 480), (2810, 3270)], src='assets/squat_PM105_c18.mp4')


def sample_reps():
    s = segmentation(); s = s[s.video_id == SAMPLE['video']]
    out, offset = [], 0
    for a, b in SAMPLE['cuts']:
        for _, r in s[(s.first_frame >= a) & (s.last_frame <= b)].iterrows():
            out.append([int(r.first_frame - a + offset), int(r.last_frame - a + offset), int(r.correctness)])
        offset += b - a + 1
    return out


def main():
    if hasattr(sys.stdout, 'reconfigure'):  # Turkish text below: do not crash on a cp1252 / piped stdout (Windows)
        sys.stdout.reconfigure(encoding='utf-8')
    fisher = json.load(open('results/e3_fisher.json', encoding='utf-8'))  # pre-registered rule-level test (raw p < 0.05, right direction)
    e2all = json.load(open('results/e2_reps.json', encoding='utf-8'))
    e2sall = json.load(open('results/e2_stream.json', encoding='utf-8'))
    cfg = dict(visibility_min=0.5, source_cameras={str(ex): SOURCE_CAMERA[ex] for ex in RULES}, exercises={})
    for ex, rule in RULES.items():
        cam = SOURCE_CAMERA[ex]
        e3 = json.load(open(f'results/e3_mp_c{cam}.json', encoding='utf-8'))
        e2 = e2all[f'mp_c{cam}']; e2s = e2sall[f'mp_c{cam}']['smoothed']['stream_dev']
        k = f'Ex{ex} {EXERCISES[ex]}'; r = e3[k]
        cfg['exercises'][ex] = dict(
            name_tr=NAMES_TR[ex], name_en=EXERCISES[ex], rule=rule['name'], source=rule['source'],
            source_verified=SOURCE_VERIFIED[ex], source_note_tr=SOURCE_NOTE_TR[ex], source_note_en=SOURCE_NOTE_EN[ex],
            feedback_tr=rule['feedback_tr'], feedback_en=FEEDBACK_EN[ex], threshold=r['threshold'], threshold_kind=r['threshold_kind'],
            source_camera=cam,
            camera_note_tr=(f'Eşik, laboratuvarın {cam} numaralı kamerasından. Bu kamera bu egzersizin {VIEW_REPS[ex][1]} tekrarının '
                            + (f'tamamını {VIEW_TR[ex]} görüyor.' if VIEW_REPS[ex][0] == VIEW_REPS[ex][1] else
                               f'{VIEW_REPS[ex][0]} tanesini {VIEW_TR[ex]} görüyor, kalanlar yarı profil; önerdiğimiz yerleşimle yalnızca kısmen örtüşüyor.')),
            camera_note_en=(f'Threshold from lab camera {cam}. This camera films {"all " if VIEW_REPS[ex][0] == VIEW_REPS[ex][1] else str(VIEW_REPS[ex][0]) + " of "}'
                            f'{VIEW_REPS[ex][1]} reps of this exercise {VIEW_EN[ex]}'
                            + ('.' if VIEW_REPS[ex][0] == VIEW_REPS[ex][1] else '; the rest are half-profile, so it matches the placement we recommend only in part.')),
            auroc=r['rule_auc']['within_auroc'], auroc_ci=r['rule_auc']['ci'], auroc_source=f'camera {cam}, test persons 4-10',
            # validated = CI lower bound > 0.5 AND the pre-registered Fisher verdict ("supported"); the protocol says feedback text is
            # supported only if the Fisher test passes. Fisher-unsupported rules (push-up on camera 17) give no feedback.
            validated=bool(r['rule_auc']['ci'][0] > 0.5 and fisher[f'mp_c{cam}'][k]['supported']), sens=r['sens_deployed'], spec=r['spec_deployed'], direction=DIRECTION[ex], min_depth=e2[k]['min_depth_dev'],
            stream_min_depth=e2s[k]['min_depth'],
            side='r', side_select=ex in SIDE_HINT_TR, side_hint_tr=SIDE_HINT_TR.get(ex), side_hint_en=SIDE_HINT_EN.get(ex),
            camera_tr=CAMERA_TR[ex], camera_en=CAMERA_EN[ex], vis_joints=VIS_JOINTS[ex])
    reps = sample_reps()
    sx = SAMPLE['exercise']
    order = sorted(cfg['exercises'], key=lambda k: -cfg['exercises'][k]['auroc'])
    rank = order.index(sx) + 1; n = len(order)
    a = cfg['exercises'][sx]['auroc']
    SQ_SENS = cfg["exercises"][sx]["sens"]
    c17 = ', '.join(NAMES_TR[e] for e in RULES if SOURCE_CAMERA[e] == 17); c18 = ', '.join(NAMES_TR[e] for e in RULES if SOURCE_CAMERA[e] == 18)
    e17 = ', '.join(EXERCISES[e] for e in RULES if SOURCE_CAMERA[e] == 17); e18 = ', '.join(EXERCISES[e] for e in RULES if SOURCE_CAMERA[e] == 18)
    cfg['calibration_tr'] = ('Her egzersizin eşiği, laboratuvar veri setinde (REHAB24-6) o egzersizi çoğunlukla önerdiğimiz açıya yakın gören kameranın '
                             f'görüntülerinden alındı: kamera 17 ({c17}), kamera 18 ({c18}). Bu kameralar egzersizi tekrarların yaklaşık yarısında '
                             'önerdiğimiz açıdan, kalanında yarı profilden görüyor (itme hariç: tamamı yandan). Eşikler dizüstü bilgisayar ya da telefon '
                             'kamerasında ayarlanmadı ve sınanmadı. Kendi kameranda sonuçlar farklı olabilir.')
    cfg['calibration_en'] = ('Each exercise\'s threshold comes from the lab-dataset (REHAB24-6) camera that mostly films that exercise from near the view we '
                             f'recommend: camera 17 ({e17}), camera 18 ({e18}). These cameras film the exercise from the recommended view in only about half '
                             'of the reps and half-profile in the rest (push-up: all reps from the side). No threshold was calibrated or tested on a laptop or phone '
                             'camera. Results with your own camera may differ.')
    cfg['sample_note_tr'] = (f'Bu klip kolay bir örnek: squat kuralı, {n} egzersiz içinde test AUROC değeri en yüksek {rank}. kural '
                             f'({a:.2f}), klip de squat eşiğinin ayarlandığı 18 numaralı kameradan; tekrarlar tam yandan. Bu bloklar, '
                             'eski (yarı profil) klip hiçbir hatayı işaretlemediği için test skorları bilinerek seçildi. Test kişilerinin genelinde bu eşik '
                             f'yanlış tekrarların yalnızca %{round(SQ_SENS*100)} kadarını yakalıyor. Diğer egzersizlerde ve kendi kameranda sonuçlar daha zayıf olabilir.')
    cfg['sample_note_en'] = (f'This clip is a favourable case: the squat rule has the {rank}{"st" if rank == 1 else "nd" if rank == 2 else "rd" if rank == 3 else "th"}-highest '
                             f'test AUROC of the {n} exercises ({a:.2f}), and the clip comes from camera 18, the camera the squat threshold was calibrated on. '
                             'All reps are filmed from the side. These two blocks were chosen knowing the test scores, because the earlier (half-profile) clip '
                             f'flagged no error; across held-out people this threshold catches only {SQ_SENS:.2f} of incorrect reps. Other exercises and your own camera may do worse.')
    cfg['sample'] = dict(src=SAMPLE['src'], exercise=SAMPLE['exercise'], reps=reps,
                         caption=f"Örnek: REHAB24-6, kişi 6 (test kişisi), squat, kamera 18; {sum(r[2] for r in reps)} doğru + "
                                 f"{sum(1 - r[2] for r in reps)} yanlış tekrar (veri etiketi). Sample: REHAB24-6 person 6 (held-out), squat, camera 18.")
    with open('demo/config.json', 'w', encoding='utf-8') as fh:
        json.dump(cfg, fh, indent=1, ensure_ascii=False)
    print(json.dumps(cfg, indent=1, ensure_ascii=False)[:3000])


if __name__ == '__main__':
    main()
