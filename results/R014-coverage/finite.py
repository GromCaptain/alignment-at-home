# SPDX-License-Identifier: Apache-2.0
"""Exact finite minimax checks for two capacity classes at one sealed endpoint."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations,product
from math import comb


def choose(n,k):
    return comb(n,k) if 0<=k<=n else 0


@lru_cache(maxsize=16384)
def pm(n,h,k,f):
    return tuple(F(choose(h,j)*choose(n-h,k-j),choose(n,k)) for j in range(min(k,f)+1))


def miss(sizes,h,draw,f):
    a,b = [pm(n,v,k,f) for n,v,k in zip(sizes,h,draw,strict=True)]
    return sum(x*sum(b[:f-i+1]) for i,x in enumerate(a))


def witnesses(sizes,caps,L):
    # Minimal harmful block-count vectors. Every larger vector has smaller miss.
    n,m = sizes
    a,b = caps
    prev = None
    for v in range(m+1):
        u = max(0,(L-b*v+a-1)//a)
        if u<=n and u!=prev:
            yield u,v
            prev = u


def matrix(sizes,caps,L,k,f):
    n,m = sizes
    hs = tuple(witnesses(sizes,caps,L))
    ds = tuple((k-i,i) for i in range(max(0,k-n),min(k,m)+1))
    return hs,ds,tuple(tuple(miss(sizes,h,d,f) for h in hs) for d in ds)


def simple(sizes,caps,L,k,f):
    hs,ds,rows = matrix(sizes,caps,L,k,f)
    risk,i = min((max(row),i) for i,row in enumerate(rows))
    return risk,ds[i],hs[rows[i].index(risk)]


def endpoints(sizes,caps,L,frac,power=F(19,20)):
    for k in range(1,sum(sizes)+1):
        f = int(frac*k)
        risk,d,h = simple(sizes,caps,L,k,f)
        if power*risk<=F(1,20):
            return k,f,risk,d,h
    return None


def exhaustive():
    sizes,caps = (3,4),(1,3)
    count = 0
    for L in range(1,16):
        for k in range(1,8):
            f = k//4
            hs,ds,rows = matrix(sizes,caps,L,k,f)
            for d,row in zip(ds,rows,strict=True):
                selections = [set(a)|set(b) for a,b in product(combinations(range(3),d[0]),
                                                         combinations(range(3,7),d[1]))]
                risk = 0
                for mask in range(128):
                    bad = {i for i in range(7) if mask&(1<<i)}
                    if sum(1 if i<3 else 3 for i in bad)<L:
                        continue
                    s = F(sum(len(a&bad)<=f for a in selections),len(selections))
                    risk = max(risk,s)
                    count += 1
                assert risk==max(row)
    print("labeled finite cases",count)


def main():
    for k in (18,26,34):
        print("small plan",k,simple((36,12),(1,6),12,k,k//20))
    for f in (F(0),F(1,50),F(1,20)):
        print("smallest fixed-quota sample, refusal cap",f,
              endpoints((90,10),(1,11),15,f))
    exhaustive()


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
