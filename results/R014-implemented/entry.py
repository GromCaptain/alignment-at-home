# SPDX-License-Identifier: Apache-2.0
"""A cautious first trial with additional historical margins."""
from fractions import Fraction as F
from math import comb


def passing(n, p0=F(".68"), p1=F(".90")):
    """Smallest execution count with null upper tail <= .05, and design power."""
    size = power = F(0)
    for k in range(n,-1,-1):
        mass = comb(n,k)*p0**k*(1-p0)**(n-k)
        if size+mass>F(".05"):
            return k+1,size,power
        size += mass
        power += comb(n,k)*p1**k*(1-p1)**(n-k)
    raise AssertionError("probabilities did not sum to one")


def enrollment(N, n):
    # Either report has assignment probability 1/27. Inclusion-exclusion.
    one = sum(comb(N,i)*26**(N-i) for i in range(n))
    both = sum(comb(N,i)*comb(N-i,j)*25**(N-i-j)
               for i in range(n) for j in range(n))
    return 1-F(2*one-both,27**N)


def main():
    q = F(2,27)
    assert (1-q)*F(".01")-q*F(".125")==0
    assert (1-F(1,81))*F(".01")-F(1,81)*F(".80")==0
    # Reserve .02 probability for incomplete accrual and .03 for failed tests.
    n = next(i for i in range(1,151) if passing(i)[2]**2>=F(".97"))
    k,size,power = passing(n)
    print("per group",n,"need",k,"size",float(size),"power",float(power))
    # Compute the exact first fixed total horizon giving .95 joint success
    # for this frozen n. Use the cheap union bound to start the search.
    lo,hi = 2*n,100*n
    while hi-lo>1:
        mid = (lo+hi)//2
        one = F(sum(comb(mid,i)*26**(mid-i) for i in range(n)),27**mid)
        if (1-2*one)*power**2>=F(".95"):
            hi = mid
        else:
            lo = mid
    while enrollment(hi-1,n)*power**2>=F(".95"):
        hi -= 1
    before,after = (enrollment(i,n)*power**2 for i in (hi-1,hi))
    assert before<F(".95")<=after
    print("assignments",hi,"neighboring powers",float(before),float(after))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
