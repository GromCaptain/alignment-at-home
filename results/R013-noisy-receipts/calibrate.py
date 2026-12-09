# SPDX-License-Identifier: Apache-2.0
"""Fixed-sample certificate. Pass four counts under P then four under Q."""
import argparse
from fractions import Fraction as F
from math import isqrt
import drift as d
import dominance as dom


def radius(n):
    if n<=0:
        raise ValueError('positive sample size required')
    scale = 10**9
    return F(1+isqrt((16*scale**2-1)//(5*n)),scale)


def interval(counts):
    if len(counts)!=2 or any(len(row)!=4 or min(row)<0 or not sum(row)
                             or any(type(x) is not int for x in row) for row in counts):
        raise ValueError('need two nonnegative integer rows of length four with positive totals')
    slack = [dom.RAD-radius(sum(row)) for row in counts]
    if min(slack)<0:
        return None
    lo,hi = F(),F(1)
    for empirical,a,b in zip(d.events(d.law(counts)),dom.EA,dom.EB):
        for v,u,w,r in zip(empirical,a,b,slack):
            if w==u:
                if abs(v-u)>r:
                    return None
            else:
                x,y = sorted(((v-u-r)/(w-u),(v-u+r)/(w-u)))
                lo,hi = max(lo,x),min(hi,y)
    return (lo,hi) if lo<=hi else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('counts',type=int,nargs=8)
    args = parser.parse_args()
    result = interval((args.counts[:4],args.counts[4:]))
    if result is None:
        print('Inconclusive. This does not establish that the schedule loses.')
    else:
        print('Compatible mixture interval',*result)
        print('Use first-check probabilities 0.36, 0.40, 0.50 in that order.')
        print('Only under the fixed-sample and game assumptions in decision.md,')
        print('including at most 0.01 TV drift per label at every reached history.')
        print('Probability of falsely issuing this certificate is at most 0.05.')


if __name__ == '__main__':
    main()
