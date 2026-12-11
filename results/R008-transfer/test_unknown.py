"""Exhaustive subset and draw checks for the arbitrary-group contract."""
from fractions import Fraction as F
from itertools import combinations
from math import comb
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import unknown as u


class Tests(unittest.TestCase):
    def test_subsets(self):
        for n in range(1,9):
            for d in range(n+1):
                for w in range(n-d+1):
                    for m in range(1,n+1):
                        def passes(group):
                            kept = sum(i>=d for i in group)
                            errors = sum(d<=i<d+w for i in group)
                            return 5*kept>=4*len(group) and 20*errors<=kept
                        got = all(passes(g) for k in range(m,n+1)
                                  for g in combinations(range(n),k))
                        self.assertEqual(got,5*d<=m and 20*w<=m-d)
        for m in range(19,201):
            k,l = u.contract(300,m)
            self.assertEqual(k,300-m//5)
            self.assertEqual(l,min((s-m//5)//20 for s in range(m,301)))

    def test_draws(self):
        for n in range(1,13):
            for limit in range(min(n,4)+1):
                for w in range(n+1):
                    reads = bad = 0
                    for ones in combinations(range(n),w):
                        for t,cut in u.schedule(n,limit):
                            e = sum(i<t for i in ones)
                            if e<=cut:
                                reads += t
                                bad += int(w-e>limit)
                                break
                    den = comb(n,w)
                    self.assertEqual(u.cost(n,w,limit),(F(reads,den),F(bad,den)))
                    self.assertLessEqual(u.lower(n,w,limit),F(reads,den))

    def test_bound(self):
        for n in range(1,82):
            for w in range(n+1):
                self.assertEqual(u.lower(n,w,0),F(19*n,20))
                k,l = u.contract(n,n)
                self.assertLessEqual(u.adaptive_lower(n,w,n),k)
            for limit in (0,1,3,n):
                t,cut = u.single(n,limit)
                for w in range(n+1):
                    unsafe = sum(u.audit.likelihood(n,w,t,e) for e in range(cut+1)
                                 if w-e>limit)
                    self.assertLessEqual(20*unsafe,comb(n,t))


if __name__=='__main__':
    unittest.main()
