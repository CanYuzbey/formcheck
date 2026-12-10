"""E2-stream: the demo's streaming rep counter (formcheck.stream_reps, a port of newState/step in demo/index.html)
evaluated with the E2 protocol of eval/e2_reps.py (same counting signal, sets, counting window, matching, GRID).
Exploratory (added after the first full run; not in the prereg).
Two counter variants: 'smoothed' = the current demo counter (causal 0.3 s moving average + 1.0 s minimum period
between counts, both fixed a priori from the offline method's Savitzky-Golay window and min_period_s; not tuned) and
'raw' = the earlier demo counter (raw per-frame signal, no smoothing, no minimum period). Both are causal (no
look-ahead) and do not interpolate NaNs. Frame drops in the browser are not modelled (the demo processes the sample
clip frame by frame); the working side for leg abduction / lunge is the annotated one (the user selects it).
Two min_depth choices per exercise and input:
  (a) 'offline' = min_depth_dev of the offline counter in results/e2_reps.json (the demo uses the values of each exercise's source camera, see SOURCE_CAMERA in eval/export_demo_config.py);
  (b) 'stream_dev' = picked on development persons 1-3 for that streaming counter (lowest mean |count error|, GRID,
      ties -> smallest). For 'smoothed' this is the demo's stream_min_depth for the exercises whose source camera is that input (eval/export_demo_config.py).
Test persons 4-10 are reported.
Usage: python eval/e2_stream.py [3d mp_c17 mp_c18 ...]"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, os.path.dirname(__file__))
from formcheck.data import segmentation, DEV_PERSONS, TEST_PERSONS, EXERCISES
from formcheck.stream_reps import stream_reps

VARIANTS = {'smoothed': {}, 'raw': dict(smooth_ms=0, min_period_ms=0)}
from e2_reps import counting_signal, signals, match, GRID


def per_set(source, depths, kw):
    seg = segmentation(); fn = signals(source); rows = []
    for (vid, ex), reps in seg.groupby(['video_id', 'exercise_id']):
        sig = fn(vid, ex)
        if sig is None:
            continue
        x, direction = counting_signal(ex, sig, str(reps.exercise_subtype.iloc[0]))
        a, b = max(0, reps.first_frame.min() - 30), min(len(x) - 1, reps.last_frame.max() + 30)
        gt = list(zip(reps.first_frame, reps.last_frame))
        for d in sorted(set(depths(ex))):
            det = [(s + a, e + a) for s, e in stream_reps(x[a:b + 1], direction, d, **kw)]
            full = stream_reps(x, direction, d, **kw)
            ious = match(gt, det)
            rows.append(dict(video=vid, ex=ex, person=reps.person_id.iloc[0], min_depth=d, n_gt=len(gt), n_det=len(det),
                             n_det_full=len(full), mean_iou=float(ious.mean()), recall_iou50=float((ious >= 0.5).mean())))
    df = pd.DataFrame(rows)
    df['err'] = df.n_det - df.n_gt; df['err_full'] = df.n_det_full - df.n_gt
    return df


def summarise(t, d):
    return dict(min_depth=int(d), n_sets=int(len(t)), n_reps=int(t.n_gt.sum()),
                count_mae=round(float(t.err.abs().mean()), 2), mean_signed_err=round(float(t.err.mean()), 2),
                exact=round(float((t.err == 0).mean()), 2), within1=round(float((t.err.abs() <= 1).mean()), 2),
                count_mae_full_video=round(float(t.err_full.abs().mean()), 2),
                mean_iou=round(float((t.mean_iou * t.n_gt).sum() / t.n_gt.sum()), 2),
                recall_iou50=round(float((t.recall_iou50 * t.n_gt).sum() / t.n_gt.sum()), 2))


def run_variant(source, off, kw):
    df = per_set(source, lambda ex: list(GRID) + [off[ex]], kw)
    out = {'offline': {}, 'stream_dev': {}}
    for ex in range(1, 7):
        k = f'Ex{ex} {EXERCISES[ex]}'; d = df[df.ex == ex]
        dev = d[d.person.isin(DEV_PERSONS) & d.min_depth.isin(GRID)].groupby('min_depth').err.apply(lambda e: e.abs().mean())
        test = d[d.person.isin(TEST_PERSONS)]
        out['offline'][k] = summarise(test[test.min_depth == off[ex]], off[ex])
        best = int(dev.idxmin())  # index sorted ascending: ties -> smallest min_depth
        out['stream_dev'][k] = summarise(test[test.min_depth == best], best)
    for m in out.values():
        v = list(m.values())
        m['mean_over_exercises'] = {k: round(float(np.mean([r[k] for r in v])), 2)
                                    for k in ('count_mae', 'exact', 'within1', 'count_mae_full_video', 'mean_iou', 'recall_iou50')}
    return out


def run(source, offline):
    off = {ex: offline[f'Ex{ex} {EXERCISES[ex]}']['min_depth_dev'] for ex in range(1, 7)}
    out = {name: run_variant(source, off, kw) for name, kw in VARIANTS.items()}
    out['offline_counter'] = offline  # segment_reps numbers from results/e2_reps.json, for comparison
    return out


def to_md(res):
    lines = ['# E2-stream: demo streaming rep counter vs offline counter (test persons 4-10; exploratory)', '',
             'Streaming = port of the browser counter; smoothed = current demo (0.3 s causal moving average, 1.0 s minimum '
             'period, fixed a priori), raw = earlier demo (no smoothing, no minimum period). Frame drops not modelled. '
             'min_depth (a) = offline counter\'s dev pick (results/e2_reps.json; the demo uses the values of each exercise\'s source camera), '
             '(b) = dev pick for the streaming counter. Window = 1 s before first to 1 s after last annotated rep '
             '(derived from annotations, optimistic); full video given alongside.', '']
    cols = ('min_depth', 'count_mae', 'exact', 'within1', 'count_mae_full_video', 'mean_iou')
    for src, r in res.items():
        lines += [f'## {src}', '',
                  '| exercise | counter | min_depth | count MAE | exact | within 1 | full-video MAE | IoU |',
                  '|---|---|---|---|---|---|---|---|']
        for k in list(r['smoothed']['offline'].keys()):
            for name, m in (('offline (segment_reps)', r['offline_counter']),
                            ('stream raw, min_depth (a)', r['raw']['offline']), ('stream raw, min_depth (b)', r['raw']['stream_dev']),
                            ('stream smoothed, min_depth (a)', r['smoothed']['offline']),
                            ('stream smoothed, min_depth (b)', r['smoothed']['stream_dev'])):
                e = m[k]
                md = e.get('min_depth', e.get('min_depth_dev', ''))
                vals = [md] + [e.get(c, '') for c in cols[1:]]
                lines.append(f'| {k} | {name} | ' + ' | '.join(str(v) for v in vals) + ' |')
        lines.append('')
    return '\n'.join(lines)


if __name__ == '__main__':
    srcs = sys.argv[1:] or ['3d', 'mp_c17', 'mp_c18']
    e2 = json.load(open('results/e2_reps.json', encoding='utf-8'))
    res = {s: run(s, e2[s]) for s in srcs}
    os.makedirs('results', exist_ok=True)
    with open('results/e2_stream.json', 'w', encoding='utf-8') as fh:
        json.dump(res, fh, indent=1)
    with open('results/e2_stream.md', 'w', encoding='utf-8') as fh:
        fh.write(to_md(res) + '\n')
    print(to_md(res))
