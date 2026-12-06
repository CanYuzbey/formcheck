import numpy as np
from formcheck.metrics import within_person_auroc, pooled_auroc, temporal_iou, subject_bootstrap_ci

def test_offset_inflates_pooled_not_within():
    rng=np.random.default_rng(0)
    subj=np.repeat(np.arange(10),40); y=np.tile([0,1],200)
    s=y*0.2+rng.normal(0,1,len(y))  # weak true signal
    offset=subj*3.0
    # make label prevalence vary by subject so offset correlates with label
    y2=(rng.random(len(y))<(subj/10)).astype(int)
    s2=y2*0.2+rng.normal(0,1,len(y))+offset
    assert pooled_auroc(y2,s2) > within_person_auroc(y2,s2,subj)+0.1

def test_within_perfect():
    subj=np.array([0,0,1,1]); y=np.array([0,1,0,1]); s=np.array([5,6,0,1])
    assert within_person_auroc(y,s,subj)==1.0
    assert pooled_auroc(y,s)<1.0

def test_temporal_iou():
    assert temporal_iou((0,10),(5,15))==5/15
    assert temporal_iou((0,1),(2,3))==0

def test_bootstrap_ci_contains_point():
    rng=np.random.default_rng(1); subj=np.repeat(np.arange(8),20); y=rng.integers(0,2,160); s=y+rng.normal(0,1,160)
    lo,hi=subject_bootstrap_ci(lambda yy,ss,gg: within_person_auroc(yy,ss,gg),y,s,subj,n=200,seed=0)
    pt=within_person_auroc(y,s,subj); assert lo<=pt<=hi
