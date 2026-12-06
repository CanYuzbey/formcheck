"""Amendment 4, item 5, DEV PERSONS ONLY: the demo streaming counter on dev sets: counted vs annotated reps at the
frozen threshold, and count MAE over the threshold grid. Usage: python eval/a4_reps_errors_dev.py"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a4_reps_lib import *
from formcheck.data import DEV_PERSONS, EXERCISES
from e2_reps import GRID
es = json.load(open(os.path.join(FROZEN, 'e2_stream.json'), encoding='utf-8'))
_all = e2_stream.segmentation
e2_stream.segmentation = lambda: (lambda t: t[t.person_id.isin(DEV_PERSONS)])(_all())   # dev videos only
for src in ('mp_c17', 'mp_c18'):
    df = e2_stream.per_set(src, lambda ex: GRID, {})
    df = df[df.person.isin(DEV_PERSONS)]
    print('==', src, 'stream smoothed, DEV sets: n_gt -> n_det at the frozen stream_dev min_depth | dev MAE over GRID')
    for ex in range(1, 7):
        k = f'Ex{ex} {EXERCISES[ex]}'; md = es[src]['smoothed']['stream_dev'][k]['min_depth']
        d = df[(df.ex == ex) & (df.min_depth == md)]
        grid = df[df.ex == ex].groupby('min_depth').err.apply(lambda e: round(e.abs().mean(), 2)).to_dict()
        print(f' {k:18s} D={md}: ' + ' '.join(f"p{r.person}:{r.n_gt}->{r.n_det}(iou {r.mean_iou:.2f})" for r in d.itertuples()))
        print('      grid MAE', grid)
