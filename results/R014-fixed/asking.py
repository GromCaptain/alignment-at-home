# SPDX-License-Identifier: Apache-2.0
"""A question that changes later evidence. Exact fractions throughout."""
from fractions import Fraction as F
from math import ceil

g=F(7,2250)
base=F(".088")-F(".44")/2
mask=F(".112")


def design(delta,v):
    if not 0<=delta<=1 or not 0<=v<=1:
        raise ValueError("use probabilities")
    delta,v=F(delta),F(v)
    gap=g-delta/2-mask*v
    if gap<=0:
        return None
    null=F(".2")-base-g+delta/2
    # Hoeffding, range two, half the gap, log(20)<3.
    return null+gap/2,ceil(24/gap**2)


def witness(delta,v):
    # At the boundary, unmeasured small-group D mass increases by g.
    # In the question arm hide as much of this as necessary via switching.
    r=max(F(0),g-delta/2)
    assert 2*(g-r)<=delta and 0<=r<=mask*v
    for b,m in ((1,F(".44")),(0,F(".56"))):
        s=m/5+(r if b else -r)
        assert s>=m*(1-v)/5 and m-s>=4*m*(1-v)/5
    # Split the required movement equally between early loss statuses.
    for early in (0,1):
        for small in (0,1):
            sign=1 if small else -1
            weight=F(1,5) if small else F(4,5)
            for D in (0,1):
                m=F(".22") if D else F(".28")
                shift=sign*(2*D-1)
                asked=weight*m+shift*r/2
                unasked=weight*m+shift*g/2
                assert min(asked,unasked)>=0
                assert abs(asked-unasked)==(g-r)/2


def check():
    H=F(5,18)
    t=F(".30")-H/10
    u=(F(".28")-t/5)*F(5,4)
    assert (1-2*t)/5==F(".088")+g
    assert (1-2*u)*4/5==F(".352")-g
    assert F(".775")+F(".90")*(F(".30")-t)==F(".80")
    assert g==F('.04')*(H-F('.2'))
    assert g/mask==F(1,36)
    for v in [F(0),F(".01"),F(1,36),F(1)]:
        delta=max(F(0),2*(g-mask*v))
        assert design(delta,v) is None
        witness(delta,v)
        if delta:
            assert design(delta-F(1,10**9),v)
    for delta,v in [(0,0),(F(".002"),F(".01"))]:
        print("change, refusal, (pass above, sufficient histories)",delta,v,design(delta,v))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    check()
