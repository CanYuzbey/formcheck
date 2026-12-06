"""Exploratory, post hoc (Amendment 4): E3 split by body orientation ('view' = dataset label cam17_orientation).
Deployed thresholds from results/e3_mp_c*.json, test persons only, no confidence intervals (61-69 reps per row).
Needs pandas >= 3 to read results/cache/*.pkl. Usage: python eval/e3_per_view.py  -> results/e3_per_view.md"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from formcheck.data import TEST_PERSONS, EXERCISES
from formcheck.rules import RULES
from formcheck.metrics import within_person_auroc

CASES = [(6, 18, {'front': 'side view (camera 17 label "front")', 'half-profile': 'half-profile'}),
         (4, 17, {'front': 'front view', 'half-profile': 'half-profile'})]


def main():
    lines = ['# E3 per view (exploratory, post hoc, Amendment 4; no confidence intervals)', '',
             '| Exercise, camera | View | Reps | Incorrect / correct | Within-person AUROC | Sensitivity | Specificity | Median score correct / incorrect |',
             '|---|---|---|---|---|---|---|---|']
    for ex, cam, names in CASES:
        res = json.load(open(f'results/e3_mp_c{cam}.json', encoding='utf-8'))
        r = res[[k for k in res if k.startswith(f'Ex{ex} ')][0]]
        thr = r['threshold']
        d = pd.read_pickle(f'results/cache/features_mp_c{cam}.pkl')
        d = d[(d.ex == ex) & d.person.isin(TEST_PERSONS)].copy()
        d['s'] = d.apply(lambda x: RULES[ex]['score'](x), axis=1)
        for v, g in [(v, g) for v, g in d.groupby('view')] + [('both (reported)', d)]:
            y, s, p = g.incorrect.values, g.s.values, g.person.values
            ok = np.isfinite(s)
            au = within_person_auroc(y[ok], s[ok], p[ok])
            flag = s > thr
            ni, nc = int((y == 1).sum()), int((y == 0).sum())
            tp, tn = int((flag & (y == 1)).sum()), int((~flag & (y == 0)).sum())
            lines.append(f'| {EXERCISES[ex]}, camera {cam} | {names.get(v, v)} | {len(g)} | {ni} / {nc} | {au:.2f} | '
                         f'{tp}/{ni} = {tp / ni:.2f} | {tn}/{nc} = {tn / nc:.2f} | {np.median(s[y == 0]):.2f} / {np.median(s[y == 1]):.2f} |')
    lines += ['', f'Deployed thresholds as in results/e3_mp_c*.json. Reps: test persons {min(TEST_PERSONS)}-{max(TEST_PERSONS)}.']
    out = '\n'.join(lines) + '\n'
    with open('results/e3_per_view.md', 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(out)
    print(out)


if __name__ == '__main__':
    main()
