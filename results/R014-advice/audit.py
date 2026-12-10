# SPDX-License-Identifier: Apache-2.0
"""Fixed-sample one-sided tests. Counts and operating points are fictional."""
from fractions import Fraction as F
from math import comb


def numerators(n,p):
    """Integer masses with common denominator p.denominator**n, for 0<p<1."""
    a,b = p.numerator,p.denominator-p.numerator
    term = b**n
    for i in range(n+1):
        yield term
        term,rem = divmod(term*(n-i)*a,(i+1)*b)
        assert not rem


def cutoff(n,p,alpha=F(1,20)):
    limit = p.denominator**n * alpha.numerator // alpha.denominator
    acc = 0
    for k,m in enumerate(numerators(n,p)):
        acc += m
        if acc>limit:
            return k-1
    return n


def cdf(n,p,k):
    total = 0
    for i,m in enumerate(numerators(n,p)):
        if i>k:
            break
        total += m
    return F(total,p.denominator**n)


def test(n,null,alt):
    assert 0<alt<null<1
    k = cutoff(n,null)
    size,power = cdf(n,null,k),cdf(n,alt,k)
    assert size<=F(1,20)<cdf(n,null,k+1)
    print(n,str(null),str(alt),k,format(float(size),".6f"),format(float(power),".6f"))
    return power


def main():
    for n in range(1,20):
        for p in (F(1,10),F(2,3)):
            assert list(numerators(n,p))==[
                comb(n,k)*p.numerator**k*(p.denominator-p.numerator)**(n-k)
                for k in range(n+1)]
    print("n null alternative max_bad size power")
    # Randomly select the e or b measurement for each case with equal chance.
    for n in (1000,5000,10000):
        for bias in (F(0),F(".005"),F(".01")):
            test(n,F(".165")-bias,F(".15"))
    # Both predeclared upper limits must pass to certify the capped rule.
    for bias in (F(0),F(".005")):
        p = test(5000,F(".21")-bias,F(".20"))
        q = test(5000,F(".11")-bias,F(".10"))
        print("independent joint power",format(float(p*q),".6f"))
    # Linked labels on the two acted-on strata. Require strict gain in both.
    for bias in (F(0),F(".005"),F(".01")):
        p = test(5000,F(1,5)-bias,F(11,60))
        q = test(5000,F(11,60)-bias,F(3,20))
        print("independent joint power",format(float(p*q),".6f"))
    # Post-disclosure disagreements only. Strictly prefer disclosing to silence.
    for bias in (F(0),F(".02")):
        test(500,F(37,160)-bias,F(".20"))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
