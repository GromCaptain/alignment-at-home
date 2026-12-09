# SPDX-License-Identifier: Apache-2.0
"""Reproduce the stress tests. Python 3.10+ standard library."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bursts
from certificate import horizon, original, power, survival, value
from policy import plan

TARGET = F('.018')
S = F('.0182')
R = F('1.05')


def show(label,q,s,blocks=100):
    lo,hi = value(q,s,blocks)
    print(label,'bad',float(1-q[0]),'safety',float(lo),float(hi))
    return lo,hi


def baseline():
    for d,c in ((2,F('.01962')),(7,F('.018019'))):
        nominal = F(1)-original(5000,100,49,d,c,F(0))[0]
        # At precision 1e-95 this is an upper bound even for strip 7.
        assert 0<=nominal<F(1,10**54)
        for t in ((F('.52194308'),F('.52194309')) if d==2 else
                  (F('.50026858'),F('.50026859'))):
            e = (1-c)*t+c*(1-t)
            floor = c*(1-t)/e
            lo,hi = floor*(1-100*nominal),floor+(c-floor)*(1-e)**99
            print('proxy',d,t,float(lo),float(hi))
            if t in (F('.52194308'),F('.50026858')):
                assert lo>TARGET
            else:
                assert hi<TARGET
        for e in map(F,['.00038','.001']):
            q = original(5000,100,49,d,c,e)
            lo,hi = show(('one early',d,e),q,c)
            assert hi<TARGET
            if e==F('.00038') and d==2:
                assert F('.01686')<lo<=hi<F('.01690')
            print('horizon',horizon(q,c,TARGET))
        q = original(5000,100,49,d,c,F('.01'),immediate=True)
        _,hi = show(('immediate checked mark only',d),q,c)
        assert hi<F(1,10**39)
    # A pure guard, without observing the early-disclosure coin.
    c = F('.01962')
    p = plan(48,c,1,100)
    q = survival(5000,100,48,p,0,0)
    lo,_ = show(('guard',len(p)),q,c)
    assert lo>F('.0196199999')


def response():
    p = plan(48,S,R,100)
    assert len(p)==54 and p[0]==S
    print('nominal length',len(p))
    for missed in ('0','.000001','.00000120','.000001215','.01'):
        q = survival(5000,100,48,p,F('.01'),F(missed))
        lo,hi = show(('missed per check',missed),q,S)
        interval = horizon(q,S,TARGET)
        print('horizon',interval)
        if missed=='0':
            assert interval==(1826997,1826998) and lo>F('.01819998')
        if missed=='.000001':
            assert interval==(120,121) and lo>F('.0180334')
        if missed=='.01':
            assert hi<F(6,10**42)
        if F(missed)<=F('.00000120'):
            assert lo>TARGET
        else:
            assert hi<TARGET
    q = survival(5000,100,48,p,0,0)
    show('padded',q,S)
    assert value(q,S,10**70)[0]>TARGET
    # Probability of seeing zero missed exceptions in iid labelled checks
    # at the sufficient miss limit. Both comparisons use directed powers.
    b = F('.00000120')
    n = 2496443
    assert power(1-b,n,True)<F(1,20)<power(1-b,n-1,False)
    print('first iid zero-miss sample size at 5 percent',n)


def clustering():
    # Matched exogenous disclosure probability at each position.
    p = plan(48,S,1,100)
    q = survival(5000,100,48,p,F('.03'),0)
    lo,_ = show(('independent',len(p)),q,S)
    assert lo>F('.0181977')
    c = F('.01965')
    tail = plan(48,c,1,100)
    normal = [survival(4999,j,48,tail,0,0)[0] for j in (99,100)]
    print('quiet suffix length',len(tail),'failure bounds',*[float(1-z) for z in normal])
    for a in map(F,['.02135','.02387','.03','1']):
        lo,hi = bursts.band(5000,100,100,a,c,*normal,uniform=True)
        print('shared probability',a,'lower through this rate',float(lo),'upper from this rate',float(hi))
        if a==F('.02135'):
            assert lo>TARGET
        else:
            assert hi<TARGET
        if a==F('.03'):
            assert F('.01764503')<lo<=hi<F('.01773729')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("enable assertions")
    jobs = dict(baseline=baseline,response=response,clustering=clustering)
    for name in sys.argv[1:] or jobs:
        print('---',name,flush=True)
        jobs[name]()
