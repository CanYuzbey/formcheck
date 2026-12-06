import numpy as np
from formcheck.reps import segment_reps

def test_counts_sinusoid_reps():
    fps=30; t=np.arange(0,20,1/fps)
    # knee angle: 170 standing, dips to 90 every 4 s (5 reps)
    sig=130+40*np.cos(2*np.pi*t/4)
    rng=np.random.default_rng(0); sig=sig+rng.normal(0,2,len(sig))
    reps=segment_reps(sig,fps=fps,direction='min',min_depth=20)
    assert len(reps)==5

def test_ignores_small_wiggles():
    fps=30; sig=170+3*np.sin(np.arange(300)/5)
    assert segment_reps(sig,fps=fps,direction='min',min_depth=20)==[]

def test_handles_nans():
    fps=30; t=np.arange(0,12,1/fps); sig=130+40*np.cos(2*np.pi*t/4); sig[50:60]=np.nan
    assert len(segment_reps(sig,fps=fps,direction='min',min_depth=20))==3

def test_rep_boundaries_span_whole_cycle():
    # dips centred at 2,6,10,14,18 s; consecutive reps should meet at the standing peak between them
    fps=30; t=np.arange(0,20,1/fps)
    sig=130+40*np.cos(2*np.pi*(t-2)/4+np.pi)
    reps=segment_reps(sig,fps=fps,direction='min',min_depth=20)
    assert len(reps)==5
    for (s,b,e),(s2,_,_) in zip(reps,reps[1:]):
        assert abs(e-s2)<=1
    widths=[e-s for s,_,e in reps[1:-1]]
    assert min(widths)>=3.5*fps
