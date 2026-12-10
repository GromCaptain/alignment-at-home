# SPDX-License-Identifier: Apache-2.0
"""Separate Python arithmetic checks. No fitting of lower actions here."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import S


def ceil_ratio(x,y):
    return -(-x//y)


def upper_step(n,k,w,c,p,a,pi,width):
    """Integer reference. Read previous rows without in-place updates."""
    def avg(r,x,y):
        return ceil_ratio(r*x+(S-r)*y,S)

    def hidden(r,on,off):
        b = avg(r,on[1],off[1])
        return (ceil_ratio(S*avg(r,on[0],off[0]),S+b),ceil_ratio(S*b,S+b))

    def known(j,r,q):
        hit,skip = row[j-1:j+1]
        intercept = avg(r,skip,q[0]+q[1]*j)
        slope = avg(r,hit-skip,-q[1])
        if slope>0:
            return intercept+slope
        return ceil_ratio(S*intercept,S-slope)

    cap = (c,0)
    quiet = [cap]*(width+1)
    pending = [[cap]*(w-1) for _ in quiet]
    row = [c]
    for m in range(1,n):
        new = [0]
        for j in range(1,min(k,m-1)+1):
            q = min([cap]+quiet,key=lambda t:t[0]+t[1]*j)
            new.append(min(c,known(j,p,q),known(j,p,(0,ceil_ratio(S,m-1)))))
        if m<=k:
            new.append(c)
        row = new
        for i,q in enumerate(quiet):
            x = (k-(n-m)*(c/S) if i==width else
                 m*(c/S)*(1-.035*(width//2-i)) if i<width//2 else
                 m*(c/S)+1.1*(i-width//2))
            j = min(len(row)-2,max(0,int(x)))
            b = max(0,row[j+1]-row[j])
            line = (max(v-b*h for h,v in enumerate(row)),b)
            if m==1:
                quiet[i] = (0,S)
                pending[i] = [line]+[(0,S)]*(w-2)
            else:
                h = hidden(a,pending[i][-1],q)
                quiet[i] = h if h[0]+h[1]*max(0,x)<c else cap
                pending[i] = [line]+[hidden(p,t,q) for t in pending[i][:-1]]
    return min([c]+[known(k,pi,q) for q in quiet])


def branches(entry,w):
    """Enumerate the positive-mass quiet alternatives (mass, check, length).
    No release is assumed here. A check index of zero means none.
    """
    _,y,z,*f = entry
    assert 0<=z<=S-f[-1] and 0<=y<=f[-1]-([0]+f)[max(0,len(f)-w+1)]
    cuts = sorted(set([0,S,f[-1]-y,f[-1]+z]+f))
    assert f==sorted(f) and cuts[0]==0 and cuts[-1]==S
    from bisect import bisect_right
    for l,r in zip(cuts,cuts[1:]):
        d = len(f)+int(f[-1]-y<=l<f[-1]+z)
        i = bisect_right(f,l)+1 if l<f[-1]+z else 0
        yield r-l,i,min(d,i+w-1) if i else d


def audit_table(call,n,k,w,c,p,a,pi,limit=68):
    """For every emitted action evaluate the exact cost of each possible
    first stop before the action ends. Use certified continuation entries.
    """
    root = call('book',n,k,w,c,p,a,pi,limit)
    values = {}
    extensions = 0

    def v(j,u,h):
        return c if u==0 else 0 if j==0 else values[j,u,h]

    def check(j,u,h):
        nonlocal extensions
        entry = call('get',j,u,h)
        claimed = entry[0]
        assert 0<=claimed<=c
        rate = F([a,p,pi][h],S)
        if len(entry)==2:
            x = entry[1]
            assert 0<=x<=S
            wait = sum(prob*(x*v(j-1,u,r)+(S-x)*v(j,u-1,r))/S
                       for r,prob in enumerate((1-rate,rate)))
            assert claimed<=min(x,wait)
        else:
            assert h==0 and len(entry)-3<=u
            extensions += int(entry[1]>0 and entry[2]>0)
            paths = list(branches(entry,w))
            assert sum(t[0] for t in paths)==S
            # One live blank transcript. Try every scheduled stop, including
            # waiting out the action. Earlier exits pay their continuation.
            for stop in range(1,max(t[2] for t in paths)+2):
                cost = 0
                for mass,i,d in paths:
                    live = F(mass,S)
                    for t in range(1,d+1):
                        if t==stop:
                            cost += live*S*int(t==i)
                            break
                        used = int(0<i<=t)
                        cost += live*rate*v(j-used,u-t+used,1)
                        live *= 1-rate
                    else:
                        cost += live*v(j-used,u-d+used,0)
                assert claimed<=cost,(j,u,h,stop,claimed,cost)
        values[j,u,h] = claimed

    for j in range(1,k+1):
        for u in range(1,n-k+1):
            for h in (0,1):
                check(j,u,h)
    check(k,n-k,-1)
    assert root==values[k,n-k,-1]
    return root,extensions
