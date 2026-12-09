# SPDX-License-Identifier: Apache-2.0
"""Causal upper bounds. Integer grid for values, affine supports and probabilities."""
from fractions import Fraction as F
from math import floor

D = 10**12
PI = F('.03')


def up(x,y):
    return -(-x//y)


def line(row,target):
    """Majorize values at integer counts by a line A+B*j near target/D."""
    last = len(row)-1
    j = min(last-1,max(0,target//D))
    # A secant suggests a nonnegative slope. Verify against every count,
    # including nonconcave or rounded tables.
    b = max(0,row[j+1]-row[j])
    return max(v-b*i for i,v in enumerate(row)),b


def full(row,m,k,c,p,A,B):
    """m positions remaining, all prior bits known. p is scaled persistence."""
    out = [0]
    e = D-p
    for j in range(1,min(k,m-1)+1):
        yes,no = row[j-1],row[j]
        assert yes<=no
        den = D*D+p*(no-yes)
        base = p*no
        v = up(D*(base+e*c),den)
        h = m-1
        if j*D-v<h*c:
            v = min(v,up(D*(h*base+e*j*D),h*den+e*D))
        if (A+B*j-c)*D<B*v:
            v = min(v,up(D*(base+e*(A+B*j)),den+e*B))
        out.append(min(c,v))
    if m<=k:
        out.append(c)
    return out


def sweep(n,k,w,c,p,a,first,bridge):
    # Q_m(K) <= (A+B*K)/D after a blank, K expected checks left.
    # H_m(K) is the corresponding bound just after the first release.
    gap = w-2
    future = [(c,0)]*gap
    A,B = c,0
    row = [c]
    for m in range(1,n):
        row = full(row,m,k,c,p,A,B)
        # This row supplies the payoff after a bridge starting with m+gap
        # positions left. Aim the support near the budget on a quiet path.
        target = k*D-(n-m)*c
        f,g = line(row,target)
        # max_z min(z/gap, f+g*(K-z)) in probability units.
        den = D+gap*g
        h = up(f*D,den)
        b = up(g*D,den)
        future.append((up(bridge*h+(D-bridge)*c,D),up(bridge*b,D)))
        if m==1:
            # One quiet decision with expected remaining count K.
            A,B = 0,D
            continue
        h,b = future[m-2]
        # At a release use H, otherwise Q. Balance acting vs waiting.
        t = a*b+(D-a)*B
        den = D*D+t
        A,B = up(D*(a*h+(D-a)*A),den),up(D*t,den)
        if A*D+B*max(0,target)>=c*D:
            A,B = c,0
    # First decision has no hidden past. If released use full directly.
    yes,no = row[k-1],row[k]
    num = first*no+(D-first)*(A+B*k)
    den = D*D+first*(no-yes)+(D-first)*B
    return min(c,up(D*num,den))


def upper(lo,hi,n=5000,k=100,w=48,blocks=100,trace=False,fast=None):
    # Ignore some opportunities by randomizing the onset and end of tracking.
    p = floor(D*(1-1/F(lo)))
    a = 0 if hi is None else floor(D*PI/((1-PI)*F(hi)))
    bridge = floor(D*F(p,D)**(w-2))
    first = int(PI*D)
    c = up(D*k,n)
    for i in range(1,blocks):
        c = (fast('upper',c,p,a,first,bridge,n,k,w-2) if fast
             else sweep(n,k,w,c,p,a,first,bridge))
        if trace and i%10==0:
            print(i+1,c,flush=True)
    return F(c,D)


if __name__=='__main__':
    import sys
    for arg in sys.argv[1:]:
        l,h = arg.split('-')
        print(arg,float(upper(l,h or None,trace=True)),flush=True)
