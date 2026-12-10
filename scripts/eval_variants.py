"""Score each tracking variant on REHAB24-6 with the repo's own evaluation code (E1 angle error against mocap,
E2-stream rep counting, E3 rule AUROC), by pointing MP_CACHE at the variant's landmark folder. Each variant runs in
its own working folder runs/eval/<variant>/ so results/ in the repo is never written.
E3 note: calibrated thresholds are re-fitted on dev persons 1-3 for each variant (as eval/e3_mp.py does for every
input); literature thresholds stay fixed. So E3 compares how well each input separates reps, not the demo's frozen
thresholds; sens/spec at the deployed threshold are reported too.
Usage: python scripts/eval_variants.py LANDMARK_DIR [variant ...]   (REHAB_ROOT defaults to data/rehab24-6)"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PY = sys.executable


def run(variant, lm_dir):
    wd = os.path.join(REPO, 'runs', 'eval', variant); os.makedirs(os.path.join(wd, 'results', 'cache'), exist_ok=True)
    env = dict(os.environ, MP_CACHE=os.path.abspath(os.path.join(lm_dir, variant)),
               REHAB_ROOT=os.environ.get('REHAB_ROOT', os.path.join(REPO, 'data', 'rehab24-6')))
    for args in (['e1_angles.py'], ['e2_reps.py', 'mp_c17', 'mp_c18'], ['e2_stream.py', 'mp_c17', 'mp_c18'], ['e3_mp.py', 'mp_c17', 'mp_c18']):
        if args[0] == 'e1_angles.py' and os.path.exists(os.path.join(wd, 'results', 'e1_angles.json')):
            continue
        if args[0] == 'e3_mp.py' and os.path.exists(os.path.join(wd, 'results', 'e3_mp_c18.json')):
            continue
        print('>>', variant, *args, flush=True)
        subprocess.run([PY, os.path.join(REPO, 'eval', args[0]), *args[1:]], cwd=wd, env=env, check=True,
                       stdout=subprocess.DEVNULL)


def summary(variants):
    R = lambda v, f: json.load(open(os.path.join(REPO, 'runs', 'eval', v, 'results', f), encoding='utf-8'))
    L = ['| variant | E1 MAE | E1 median | E1 p90 | E1 MAE vis>=0.5 | elbow MAE c17/c18 | shoulder MAE c17/c18 | knee MAE c17/c18 | '
         'E2 count MAE mean c17/c18 | E2 squat c18 / leg abd c17 (signed) | E3 mean AUROC c17/c18 | squat AUROC c17/c18 | leg abd AUROC c17/c18 | squat sens/spec c18 | leg abd sens/spec c17 |',
         '|' + '---|' * 16]
    for v in variants:
        e1 = R(v, 'e1_angles.json'); o = e1['overall']
        ba = {(r['angle_type'], r['cam']): r['mae'] for r in e1['by_angle']}
        e2 = R(v, 'e2_stream.json')
        # the demo's counter: smoothed streaming counter, min_depth re-selected on dev persons (E2-stream 'stream_dev')
        sd = lambda src: e2[src]['smoothed']['stream_dev']
        cnt = lambda src: sd(src)['mean_over_exercises']['count_mae']
        cex = lambda src, name: next(f"{v['count_mae']} ({v['mean_signed_err']:+})" for k, v in sd(src).items() if name in k)
        e3 = {c: R(v, f'e3_mp_c{c}.json') for c in (17, 18)}
        au = lambda c, ex: e3[c][ex]['rule_auc']['within_auroc']
        ss = lambda c, ex: f"{e3[c][ex]['sens_deployed']:.2f} / {e3[c][ex]['spec_deployed']:.2f}"
        exk = lambda name: next(k for k in e3[17] if k.startswith('Ex') and name in k)
        sq, la = exk('squat'), exk('leg abduction')
        L.append(f"| {v} | {o['mae']} | {o['median']} | {o['p90']} | {o['mae_vis_ok']} | {ba[('elbow', 17)]} / {ba[('elbow', 18)]} | "
                 f"{ba[('shoulder', 17)]} / {ba[('shoulder', 18)]} | {ba[('knee', 17)]} / {ba[('knee', 18)]} | {cnt('mp_c17')} / {cnt('mp_c18')} | {cex('mp_c18', 'squat')} / {cex('mp_c17', 'leg abduction')} | "
                 f"{e3[17]['mean_rule_within_auroc']:.3f} / {e3[18]['mean_rule_within_auroc']:.3f} | {au(17, sq):.2f} / {au(18, sq):.2f} | "
                 f"{au(17, la):.2f} / {au(18, la):.2f} | {ss(18, sq)} | {ss(17, la)} |")
    return '\n'.join(L)


if __name__ == '__main__':
    lm_dir, variants = sys.argv[1], sys.argv[2:]
    for v in variants:
        run(v, lm_dir)
    s = summary(variants)
    open(os.path.join(REPO, 'runs', 'eval', 'summary.md'), 'w', encoding='utf-8').write(s + '\n')
    print(s)
