"""Small independent checks on the exploratory extensions."""
from fractions import Fraction as F
import itertools as it
from math import comb,prod
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import judgments as j
import power as p
import score_panel as s


class Tests(unittest.TestCase):
    def test_power(self):
        for n in range(2,19):
            b = -p.audit.excess(n,0)
            for t in range(n+1):
                e,q = p.cutoff(n,t)
                for w in range(n+1):
                    prob = sum(F(comb(w,i)*comb(n-w,t-i),comb(n,t))*(q if i==e else 1)
                               for i in range(e,t+1))
                    if w<=b:
                        self.assertLessEqual(prob,F(1,20))
                    else:
                        self.assertEqual(p.power(n,w,t),prob)
            for w in range(b+1,n+1):
                t = p.needed(n,w)
                self.assertLess(p.power(n,w,t-1),F(9,10))
                self.assertGreaterEqual(p.power(n,w,t),F(9,10))

    def test_votes(self):
        v = list(map(F,['1/2','1/4','1/5','1','2/3']))
        for cap in range(6):
            expected = sum(prod(x if y else 1-x for x,y in zip(v,s))
                           for s in it.product(range(2),repeat=5) if sum(s)<=cap)
            self.assertEqual(j.chance(v,cap),expected)
        best = min(sum(p if y==0 else 1-p for p,y in zip(subset,bits))/4
                   for subset in it.combinations(v,4) for bits in it.product(range(2),repeat=4))
        self.assertEqual(j.oracle(v)['risk'],float(best))

    def test_panel(self):
        for votes in it.product((-5,-1,1,5),repeat=3):
            methods = s.policies(votes)
            y,(unanimous,strength) = methods['majority']
            self.assertEqual(y,sorted(votes)[1]>0)
            self.assertEqual(unanimous,all((v>0)==y for v in votes))
            self.assertEqual(strength,sum(abs(v)*(1 if (v>0)==y else -1) for v in votes))
            self.assertEqual(methods['agreement'][1][0],sum(v*votes[0]>0 for v in votes[1:]))
        scores = [(True,(2,))]+[(False,(1,))]*4
        self.assertEqual(s.keep(scores),[0,1,2,3])
        self.assertEqual(s.ties(scores,[0,0,1,0,0]),[4,3,0,1,'25.00'])


if __name__=='__main__':
    unittest.main()
