# SPDX-License-Identifier: Apache-2.0
"""Single binary release under a conditional privacy requirement, not a basis for consent."""
from fractions import Fraction as F


def step(p,r,d=F(0)):
    # r = exp(epsilon). Smallest adjacent pass probability, moving toward risk.
    assert 0<=p<=1 and r>=1 and 0<=d<1
    return max(F(0),(p-d)/r,1-r*(1-p)-d)


def gap(r,d=F(0),alpha=F(1,20),beta=F(1,20)):
    p = 1-beta
    if r==1 and d==0 and p>alpha:
        return None
    k = 0
    while p>alpha:
        p = step(p,r,d)
        k += 1
    return k


def level(k,r):
    m = k//2
    return 1/(r**m*(2 if k%2==0 else 1+r))


def private_pair(p,q,r,d):
    return all(a<=r*b+d and b<=r*a+d for a,b in ((p,q),(1-p,1-q)))


def main():
    for r in (F(101,100),F(11,10),F(3,2),F(2),F(3)):
        for k in range(1,25):
            a = level(k,r)
            p = 1-a
            for i in range(k):
                q = step(p,r)
                assert private_pair(p,q,r,0)
                p = q
            assert p==a
        print("odds ratio",r,"gap for 5% each",gap(r),
              "gap for 2.5% each",gap(r,alpha=F(1,40),beta=F(1,40)))
    for r in (F(1),F(11,10),F(2)):
        d = F(1,1000)
        k = gap(r,d)
        p = F(19,20)
        for i in range(k):
            q = step(p,r,d)
            assert private_pair(p,q,r,d) and p>F(1,20)
            p = q
        assert p<=F(1,20)
        print("relaxed release",r,d,k)
    assert gap(F(1)) is None
    print("sharp adjacent-count bounds checked")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
