"""Amendment 4, item 5: streaming rep counter with a threshold relative to the person's own rep size. EXPLORATORY.

The demo counter (src/formcheck/stream_reps.py, unchanged) starts and ends a rep when the smoothed signal moves more
than min_depth degrees, one fixed value per exercise fitted on dev persons. Candidate: the threshold is
D = max(floor, f * H), where H summarises the heights (peak minus starting valley) of the reps counted so far in this
set (H = 0 before the first rep). Everything else (0.3 s causal smoothing, 1.0 s minimum period, counting signal,
protocol, matching) is as in eval/e2_stream.py.

  python eval/a4_reps.py dev     # grid on dev persons + leave-one-dev-person-out
  python eval/a4_reps.py test    # single test-person run with the configuration frozen below (docs/prereg.md 4.11)
"""
import sys, os, json, math
NLJ = chr(10)
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a4_reps_lib import *
from a4_lib import N_BOOT, SEED
from formcheck.data import DEV_PERSONS, TEST_PERSONS, EXERCISES
from formcheck.stream_reps import SMOOTH_MS, MIN_PERIOD_MS, stream_reps
from e2_reps import counting_signal, signals, match

AGG = {'median': np.median, 'max': np.max}
F_FROZEN, AGG_FROZEN, FLOOR_FROZEN = 0.3, 'median', 'frozen'   # candidate configuration; floor = the demo's stream_min_depth
DEMO_CAM = {1: 17, 2: 17, 3: 17, 4: 17, 5: 18, 6: 18}


def stream_reps_rel(signal, direction, floor, f, agg, fps=30):
    """[(start_frame, end_frame)] per counted rep. Same state machine as formcheck.stream_reps.step, except that the
    threshold D is recomputed after every counted rep."""
    buf, out, heights = [], [], []
    phase, valley, peak, start, start_valley, last_t = 'rest', None, None, None, None, -math.inf
    D = floor
    for i, x in enumerate(signal):
        t = i * 1000 / fps
        if not math.isfinite(x):
            continue
        buf.append((t, x))
        while len(buf) > 1 and t - buf[0][0] > SMOOTH_MS - 1:
            buf.pop(0)
        xs = sum(v for _, v in buf) / len(buf)
        y = -xs if direction == 'min' else xs
        if phase == 'rest':
            if valley is None or y <= valley:
                valley, start = y, i
            if y - valley > D:
                phase, peak, start_valley = 'rep', y, valley
            continue
        peak = max(peak, y)
        if peak - y > D and t - last_t >= MIN_PERIOD_MS - 1:
            out.append((start, i)); heights.append(peak - start_valley)
            phase, valley, start, last_t = 'rest', y, i, t
            D = max(floor, f * float(AGG[agg](heights)))
    return out


def per_set(source, counter, persons=None):
    """counter(x, direction, ex) -> [(s, e)]. One row per set (video), E2 protocol."""
    seg = e2_reps.segmentation(); fn = signals(source); rows = []
    if persons is not None:
        seg = seg[seg.person_id.isin(persons)]
    for (vid, ex), reps in seg.groupby(['video_id', 'exercise_id']):
        sig = fn(vid, ex)
        x, direction = counting_signal(ex, sig, str(reps.exercise_subtype.iloc[0]))
        a, b = max(0, reps.first_frame.min() - 30), min(len(x) - 1, reps.last_frame.max() + 30)
        gt = list(zip(reps.first_frame, reps.last_frame))
        det = [(s + a, e + a) for s, e in counter(x[a:b + 1], direction, ex)]
        full = counter(x, direction, ex)
        ious = match(gt, det)
        rows.append(dict(video=vid, ex=ex, person=reps.person_id.iloc[0], n_gt=len(gt), n_det=len(det), n_det_full=len(full),
                         mean_iou=float(ious.mean()), err=len(det) - len(gt), err_full=len(full) - len(gt)))
    return pd.DataFrame(rows)


def frozen_depths(source):
    es = json.load(open(os.path.join(FROZEN, 'e2_stream.json'), encoding='utf-8'))
    return {ex: es[source]['smoothed']['stream_dev'][f'Ex{ex} {EXERCISES[ex]}']['min_depth'] for ex in range(1, 7)}


def frozen_counter(source):
    md = frozen_depths(source)
    return lambda x, direction, ex: stream_reps(x, direction, md[ex])


def cand_counter(source, f, agg, floor):
    md = frozen_depths(source)
    return lambda x, direction, ex: stream_reps_rel(x, direction, md[ex] if floor == 'frozen' else float(floor), f, agg)


def mae_by_ex(df):
    return df.groupby('ex').err.apply(lambda e: e.abs().mean())


def dev():
    grid = [(f, a, fl) for fl in ('frozen', 10) for a in ('median', 'max') for f in (0.3, 0.4, 0.5, 0.6)]
    tabs = {}
    for src in ('mp_c17', 'mp_c18'):
        base = per_set(src, frozen_counter(src)); base = base[base.person.isin(DEV_PERSONS)]
        tabs[src, 'frozen counter'] = base
        for g in grid:
            d = per_set(src, cand_counter(src, *g)); tabs[src, g] = d[d.person.isin(DEV_PERSONS)]
    print('DEV persons: count MAE per exercise (window), mean of 6, per camera; then mean over both cameras')
    rows = []
    for cfg in ['frozen counter'] + grid:
        r = {'config': str(cfg)}
        for src in ('mp_c17', 'mp_c18'):
            m = mae_by_ex(tabs[src, cfg])
            r.update({f'{src[-3:]} Ex{ex}': round(m[ex], 2) for ex in range(1, 7)}); r[f'{src[-3:]} mean'] = round(m.mean(), 2)
        r['both'] = round((r['c17 mean'] + r['c18 mean']) / 2, 2); rows.append(r)
    print(pd.DataFrame(rows).to_string(index=False))
    print('\nLeave-one-dev-person-out: configuration chosen on two dev persons (lowest mean-of-6 MAE over both cameras), scored on the third')
    for p in DEV_PERSONS:
        def score(cfg, persons):
            return np.mean([mae_by_ex(tabs[s, cfg][tabs[s, cfg].person.isin(persons)]).mean() for s in ('mp_c17', 'mp_c18')])
        tr = [q for q in DEV_PERSONS if q != p]
        best = min(grid, key=lambda g: score(g, tr))
        print(f'  held-out person {p}: chosen {best}; frozen counter {score("frozen counter", [p]):.2f} -> candidate {score(best, [p]):.2f}')


def dev_fair():
    """Fair leave-one-dev-person-out: the fixed min_depth is fitted per exercise on two dev persons (lowest count MAE of
    the FIXED counter, ties -> smallest, as in e2_stream) and both counters are scored at that value on the third
    person; the candidate uses it as its floor, exactly as specified."""
    from e2_reps import GRID
    print()
    print('Fair leave-one-dev-person-out (mean-of-6 count MAE on the held-out dev person; floor = fixed counter pick on the other two)')
    for src in ('mp_c17', 'mp_c18'):
        T = {}
        for D in GRID:
            T[D, 'fixed'] = per_set(src, lambda x, d, ex, D=D: stream_reps(x, d, D), DEV_PERSONS)
            T[D, 'zero'] = per_set(src, lambda x, d, ex, D=D: stream_reps_rel(x, d, D, 0.0, AGG_FROZEN), DEV_PERSONS)
            T[D, 'rel'] = per_set(src, lambda x, d, ex, D=D: stream_reps_rel(x, d, D, F_FROZEN, AGG_FROZEN), DEV_PERSONS)
            assert (T[D, 'fixed'][['n_det', 'n_det_full', 'mean_iou']].values == T[D, 'zero'][['n_det', 'n_det_full', 'mean_iou']].values).all(), 'f=0 must equal the demo counter'
            assert (T[D, 'rel'].n_det <= T[D, 'fixed'].n_det).all() and (T[D, 'rel'].n_det_full <= T[D, 'fixed'].n_det_full).all(), 'candidate counted more reps'
        for p in DEV_PERSONS:
            tr = [q for q in DEV_PERSONS if q != p]; res = {'fixed': [], 'rel': []}
            for ex in range(1, 7):
                def m(D, kind, persons):
                    t = T[D, kind]; t = t[(t.ex == ex) & t.person.isin(persons)]
                    return t.err.abs().mean() if len(t) else np.nan
                cand = [D for D in GRID if np.isfinite(m(D, 'fixed', tr))]
                if not cand or not np.isfinite(m(GRID[0], 'fixed', [p])):
                    continue
                D = min(cand, key=lambda D: (m(D, 'fixed', tr), D))
                for k in res:
                    res[k].append(m(D, k, [p]))
            print(f"  {src} held-out person {p}: fixed threshold {np.mean(res['fixed']):.2f} -> relative (f={F_FROZEN}, {AGG_FROZEN}) {np.mean(res['rel']):.2f}")
    print('  checked on all dev sets and all grid values: f = 0 reproduces the demo counter exactly; the candidate never counts more reps than the fixed counter at the same floor')


def summarise(t):
    return dict(n_sets=int(len(t)), n_reps=int(t.n_gt.sum()), count_mae=float(t.err.abs().mean()), mean_signed_err=float(t.err.mean()),
                exact=float((t.err == 0).mean()), within1=float((t.err.abs() <= 1).mean()), count_mae_full_video=float(t.err_full.abs().mean()),
                mean_iou=float((t.mean_iou * t.n_gt).sum() / t.n_gt.sum()))


def test():
    es = json.load(open(os.path.join(FROZEN, 'e2_stream.json'), encoding='utf-8'))
    out, B, C = {}, {}, {}
    for src in ('mp_c17', 'mp_c18'):
        B[src] = per_set(src, frozen_counter(src), TEST_PERSONS)
        C[src] = per_set(src, cand_counter(src, F_FROZEN, AGG_FROZEN, FLOOR_FROZEN), TEST_PERSONS)
        assert (B[src][['video', 'ex']].values == C[src][['video', 'ex']].values).all()
        for ex in range(1, 7):
            k = f'Ex{ex} {EXERCISES[ex]}'; b, c = B[src][B[src].ex == ex], C[src][C[src].ex == ex]
            sb, fz = summarise(b), es[src]['smoothed']['stream_dev'][k]
            for q in ('count_mae', 'exact', 'within1', 'count_mae_full_video', 'mean_iou', 'mean_signed_err'):
                assert round(sb[q], 2) == fz[q], (src, k, q, sb[q], fz[q])      # baseline reproduces the frozen E2-stream numbers
            d = c.err.abs().values - b.err.abs().values
            out[f'{src}|{k}'] = dict(floor=fz['min_depth'], frozen=sb, candidate=summarise(c),
                                     sets_improved=int((d < 0).sum()), sets_worse=int((d > 0).sum()), sets_same=int((d == 0).sum()))

    def paired(pick):
        """Mean over the 6 exercises of count MAE (window and full video); pick(ex) -> source. Paired person bootstrap."""
        b = pd.concat([B[pick(ex)][B[pick(ex)].ex == ex] for ex in range(1, 7)]); c = pd.concat([C[pick(ex)][C[pick(ex)].ex == ex] for ex in range(1, 7)])
        persons = np.array(sorted(set(b.person)))

        def stat(bb, cc, col):
            return cc.groupby('ex')[col].apply(lambda e: e.abs().mean()).mean() - bb.groupby('ex')[col].apply(lambda e: e.abs().mean()).mean()
        r = {}
        for col, name in (('err', 'window'), ('err_full', 'full_video')):
            rng = np.random.default_rng(SEED); boot = []
            for _ in range(N_BOOT):
                pp = rng.choice(persons, len(persons))
                bb = pd.concat([b[b.person == q] for q in pp]); cc = pd.concat([c[c.person == q] for q in pp])
                if bb.ex.nunique() == 6:
                    boot.append(stat(bb, cc, col))
            mb = b.groupby('ex')[col].apply(lambda e: e.abs().mean()).mean(); mc = c.groupby('ex')[col].apply(lambda e: e.abs().mean()).mean()
            r[name] = dict(frozen=float(mb), candidate=float(mc), diff=float(mc - mb), ci=[float(np.quantile(boot, .025)), float(np.quantile(boot, .975))], n_boot=len(boot))
        d = c.err.abs().values - b.err.abs().values
        r.update(n_sets=int(len(b)), n_persons=int(len(persons)), sets_improved=int((d < 0).sum()), sets_worse=int((d > 0).sum()), sets_same=int((d == 0).sum()))
        return r
    out['mean6|demo_camera'] = paired(lambda ex: f'mp_c{DEMO_CAM[ex]}')
    out['mean6|mp_c17'] = paired(lambda ex: 'mp_c17'); out['mean6|mp_c18'] = paired(lambda ex: 'mp_c18')
    L = ['# Amendment 4, item 5: streaming rep counter with a relative threshold (test persons), EXPLORATORY', '',
         f'Candidate: D = max(floor, {F_FROZEN} x {AGG_FROZEN} height of the reps counted so far); floor = the frozen stream_min_depth. '
         'frozen = the demo counter (E2-stream "smoothed", min_depth (b)); its numbers reproduce results/e2_stream.json (asserted). '
         'One set = one video; window = 1 s before the first to 1 s after the last annotated rep. 95% CI: paired person bootstrap, 2,000 resamples, seed 0.', '',
         '## Mean over the 6 exercises', '',
         '| input | sets, persons | count MAE frozen | candidate | difference [95% CI] | full-video MAE frozen | candidate | difference [95% CI] | sets improved / worse / same |', '|---|---|---|---|---|---|---|---|---|']
    for k, name in (('demo_camera', 'demo camera per exercise (primary)'), ('mp_c17', 'MediaPipe 2D cam17'), ('mp_c18', 'MediaPipe 2D cam18')):
        r = out[f'mean6|{k}']; w, f = r['window'], r['full_video']
        L.append(f"| {name} | {r['n_sets']}, {r['n_persons']} | {w['frozen']:.2f} | {w['candidate']:.2f} | {w['diff']:+.2f} [{w['ci'][0]:+.2f}, {w['ci'][1]:+.2f}] | "
                 f"{f['frozen']:.2f} | {f['candidate']:.2f} | {f['diff']:+.2f} [{f['ci'][0]:+.2f}, {f['ci'][1]:+.2f}] | {r['sets_improved']} / {r['sets_worse']} / {r['sets_same']} |")
    L += ['', '## Per exercise', '', '| input | exercise | floor (deg) | sets | count MAE frozen -> candidate | signed error | exact | within 1 | full-video MAE | IoU | sets improved / worse / same |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for src in ('mp_c17', 'mp_c18'):
        for ex in range(1, 7):
            k = f'Ex{ex} {EXERCISES[ex]}'; r = out[f'{src}|{k}']; b, c = r['frozen'], r['candidate']
            star = ' (demo camera)' if DEMO_CAM[ex] == int(src[-2:]) else ''
            L.append(f"| {src}{star} | {k} | {r['floor']} | {b['n_sets']} | {b['count_mae']:.2f} -> {c['count_mae']:.2f} | {b['mean_signed_err']:+.2f} -> {c['mean_signed_err']:+.2f} | "
                     f"{b['exact']:.2f} -> {c['exact']:.2f} | {b['within1']:.2f} -> {c['within1']:.2f} | {b['count_mae_full_video']:.2f} -> {c['count_mae_full_video']:.2f} | "
                     f"{b['mean_iou']:.2f} -> {c['mean_iou']:.2f} | {r['sets_improved']} / {r['sets_worse']} / {r['sets_same']} |")
    md = NLJ.join(L) + NLJ
    d = os.path.join(ROOT, 'results', 'amendment4')
    json.dump(out, open(os.path.join(d, 'reps_test.json'), 'w', encoding='utf-8'), indent=1)
    open(os.path.join(d, 'reps_test.md'), 'w', encoding='utf-8').write(md)
    print(md)


if __name__ == '__main__':
    if sys.argv[1] == 'dev':
        dev()
        dev_fair()
    elif sys.argv[1] == 'test':
        test()
