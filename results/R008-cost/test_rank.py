"""Enumerate every mask, public answer sign and failure on small instances."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations,product
from math import comb
from random import Random
import unittest

import rank


class Mask:
    def __init__(self,skip,upper):
        self.skip,self.upper = skip,upper

    def randrange(self,n):
        return n-1 if self.upper else 0

    def sample(self,ids,u):
        assert len(self.skip)==u and set(self.skip)<=set(ids)
        return self.skip


class Test(unittest.TestCase):
    def test_exact(self):
        # Exercise the actual callback at r=1, and independently enumerate
        # the two-stage rule for larger thresholds on short strings.
        for n in range(1,8):
            for r in range(1,n+2):
                for errors in product(range(2),repeat=n):
                    dist = Counter()
                    asks = 0
                    for upper,(u,p) in enumerate(rank.sizes(n,r)):
                        if not p:
                            continue
                        for mask in combinations(range(n),u):
                            prob = p/comb(n,u)
                            hits = [i for i,e in enumerate(errors) if e and i not in mask]
                            left = [i for i in mask if not hits or i>max(hits)]
                            dist[n-len(left),sum(errors[i] for i in left)] += prob
                            asks += prob*(len(hits)+u*bool(hits))
                            if r==1:
                                queries = []
                                def score(i):
                                    queries.append(i)
                                    return -i
                                out,paid = rank.lazy([-5]*n,score,errors.__getitem__,
                                                     0,n,Mask(mask,upper))
                                self.assertEqual(len(set(paid)),len(paid))
                                self.assertEqual(set(range(n))-set(paid),set(left))
                                self.assertEqual(sum(x!=y for x,y in zip(out,errors)),
                                                 sum(errors[i] for i in left))
                                self.assertEqual(len(queries),len(hits)+u*bool(hits))
                    self.assertEqual(dist,rank.law(errors,r))
                    self.assertEqual(asks,rank.calls(n,sum(errors),r))

    def test_release(self):
        x = [-5,5,3,-4]*100
        scores = [i%13 for i in range(400)]
        for d in (0,1,16):
            seen = []
            def read(i):
                seen.append(i)
                return i%7==0
            out,paid = rank.audit(x,scores,read,d,rng=Random(81))
            self.assertEqual(seen,paid)
            self.assertEqual(len(set(paid)),len(paid))
            ids = rank.order(x,scores,d)
            self.assertEqual(set(ids),{i for i,v in enumerate(out) if v is not None})
            for i in ids:
                self.assertEqual(out[i],(i%7==0 if i in paid else x[i]>0))
            with self.assertRaises(ValueError):
                rank.audit(x,scores,lambda i:None,d)
        with self.assertRaises(ValueError):
            rank.audit(x,scores,read,17)

    def test_extremes(self):
        for n,r in [(384,4),(598,4),(400,5)]:
            # One late error can make a census necessary.
            dist = rank.law([1]*20+[0]*(n-21)+[1],r)
            self.assertGreater(dist[n,0],Q(2,5))
            self.assertEqual(rank.quantile(dist,Q(19,20)),n)


if __name__=='__main__':
    unittest.main()
