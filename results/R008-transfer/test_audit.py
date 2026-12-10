"""Independent small-population enumeration and boundary checks."""
from fractions import Fraction as F
from itertools import combinations
from math import comb
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit as a


class Tests(unittest.TestCase):
    def test_budget(self):
        for n in range(1,80):
            for wrong in range(n+1):
                best = min(max(0, wrong-(n-k)-k//20)
                           for k in range(a.monitor.quota(n),n+1))
                self.assertEqual(best,max(0,a.excess(n,wrong)))

    def test_paths(self):
        for n in range(2,12):
            for high,looks in [(True,a.rejection(n, factor=3)),(False,a.correction(n))]:
                for total in range(n+1):
                    counts = {t:[0,0] for t,_ in looks}
                    for sample in combinations(range(1,n+1),total):
                        for t,cut in looks:
                            e = sum(i<=t for i in sample)
                            if (e>=cut if high else e<=cut):
                                counts[t][0] += 1
                                counts[t][1] += int(not high and total-e>n//20)
                                break
                    self.assertEqual(list(a.paths(n,total,looks,high)),
                                     [(t,*c) for t,c in counts.items()])
                    if high and a.excess(n,total)<=0:
                        self.assertLessEqual(3*sum(c[0] for c in counts.values()),comb(n,total))

    def test_correction(self):
        for k in (21,40,59,101):
            for reserve in (0,k//50):
                looks = a.correction(k,reserve)
                for t,cut in looks:
                    for e in range(t+1):
                        upper = a.monitor.audit_upper(k,t,e,F(1,180))
                        self.assertEqual(e<=cut, upper-e<=k//20-reserve)
                for total in range(k+1):
                    self.assertLessEqual(a.operating(k,total,looks,False)['unsafe'],.05)

    def test_null(self):
        for n in (33,100,306,800):
            for slack in (0,n//20):
                for factor in (20,1400):
                    looks = a.rejection(n,slack,factor)
                    p = a.operating(n,slack-a.excess(n,0),looks,True)['stop']
                    self.assertLessEqual(p,1/factor)


if __name__ == '__main__':
    unittest.main()
