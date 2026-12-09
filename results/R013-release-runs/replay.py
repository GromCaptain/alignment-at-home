# SPDX-License-Identifier: Apache-2.0
"""Run the certificates with the parameters in the report."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import adapt
import limits
import scan
from runs import TARGET,side


def main():
    if not __debug__:
        raise RuntimeError('enable assertions')
    limits.report()
    print('fixed policy, mean, lower, upper')
    for m in ['5','6','6.163','6.186','8','12','1000','20000']:
        lo,hi = side(m,m,True),side(m,m,False)
        print(m,float(lo),float(hi))
        if m=='6':
            assert lo>F('.01801525')
    print('rho endpoints, pass, local floor, interval count, weakest bound')
    scan.report()
    print('adaptive mean endpoints, one block, 100 blocks')
    for a,b in [('8.3','10'),('10','11'),('11','12'),('12','12.5')]:
        v,g = adapt.guarantee(a,b)
        print(a,b,float(v),float(g),flush=True)
        assert g>TARGET


if __name__=='__main__':
    main()
