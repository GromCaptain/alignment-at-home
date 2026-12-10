# SPDX-License-Identifier: Apache-2.0
"""Author checks on the two games and the reference reviewer."""
from fractions import Fraction as F
from pathlib import Path
import random
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import audit_table,upper_step
from reviewer import Reviewer
from run import S,PI,engine,parameters


def exact_three(mean,c):
    """Three positions, one check, w=3. Lines bound and attain the tail.

    With conditional probability r of still having the check, choose second
    mass y<=r. If the second bit is released, waiting costs at most
    min(r-y,c*(1-y)). Otherwise it costs min(r-y,c). These are exact by
    conditioning on the last information. Balance each combined line
    against acting at y and take the smallest intersection.
    """
    def lines(p):
        # Each pair gives an attainable envelope min(A+B*r).
        for i,j,h in [(0,1,1),(c,0,c)]:
            for l,m,n in [(0,1,1),(c,0,0)]:
                den = 1+p*h+(1-p)*n
                yield ((p*i+(1-p)*l)/den,(p*j+(1-p)*m)/den)
    on = min(a+b for a,b in lines(1-F(1,mean)))
    # First check mass x. On release the spent branch costs zero.
    # On a blank use r=1-x. Again balance each line against acting.
    return min((PI*on+(1-PI)*(a+b))/(1+PI*on+(1-PI)*b)
               for a,b in lines(PI/((1-PI)*mean)))


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = engine()
        cls.call = staticmethod(cls.context.__enter__())

    @classmethod
    def tearDownClass(cls):
        cls.context.__exit__(None,None,None)

    def test_exact_actions(self):
        extensions = 0
        for n,k,w in [(8,2,4),(12,3,5),(16,4,6),(20,4,7)]:
            v,count = audit_table(self.call,n,k,w,S//4,*parameters('lower',2,5))
            extensions += count
            upper = self.call('upper',n,k,w,S//4,*parameters('upper',2,5),18)
            self.assertLessEqual(v,upper)
        self.assertGreater(extensions,0)

    def test_upper(self):
        for n,k,w in [(5,2,2),(12,4,3),(37,5,9),(100,10,8)]:
            for a,b in [(2,5),(310,350),(700,702)]:
                args = n,k,w,S//10,*parameters('upper',a,b),18
                self.assertEqual(self.call('upper',*args),upper_step(*args))

    def test_exact_optimum(self):
        for lo,hi in [(2,9),(300,350),(700,800)]:
            low,high = S//3,-(-S//3)
            exact = [F(1,3)]*3
            for _ in range(4):
                low = self.call('lower',3,1,3,low,*parameters('lower',lo,hi),68)
                high = self.call('upper',3,1,3,high,*parameters('upper',lo,hi),18)
                exact = [exact_three(m,c) for m,c in zip((lo,(lo+hi)//2,hi),exact)]
                self.assertTrue(all(low<=v*S<=high for v in exact))

    def test_coupling(self):
        for m in (3,4,6):
            actual = [PI/((1-PI)*m),1-F(1,m),PI]
            for kind in ('lower','upper'):
                p,a,pi = parameters(kind,3,6)
                target = [F(a,S),F(p,S),F(pi,S)]
                extra = (0,1) if kind=='lower' else (1,0)
                for real,sim in [(-1,-1),(0,0),(1,1),extra]:
                    q,r = actual[real],target[sim]
                    if kind=='lower':
                        coin = (r-q)/(1-q)
                        self.assertEqual(q+(1-q)*coin,r)
                    else:
                        coin = r/q
                        self.assertEqual(q*coin,r)
                    self.assertTrue(0<=coin<=1)

    def test_reviewer(self):
        for seed in range(12):
            r = Reviewer(self.call,random.Random(seed),4,3,6,1+seed%3,14,4,5)
            hits = 0
            for t in range(14):
                hits += r.check()
                r.finish((seed+t//3)%2)
            self.assertEqual((hits,r.j,r.u),(4,0,0))
            with self.assertRaises(ValueError):
                r.check()


if __name__=='__main__':
    unittest.main()
