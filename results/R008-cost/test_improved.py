"""Exhaustive checks for the single virtual mistake construction."""
from collections import Counter
from fractions import Fraction as Q
import itertools as it
from math import comb
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import improved as v


class BundleTests(unittest.TestCase):
    def test_exact(self):
        # Compress 21 physical rows into six units. Bypass only the minimum
        # batch size check. Enumerate every remaining table and skip mask.
        bundle = list(range(16))
        original = [-5]*21
        for tail in it.product([0,1],repeat=5):
            gold = [1,0]*8+list(tail)
            for pos in range(6):
                ids = list(range(16,21))
                ids.insert(pos,None)
                bits = [1 if i is None else gold[i] for i in ids]
                b = sum(bits[pos:])
                actual = Counter()
                for u,p in v.rank.sizes(6,5):
                    for skip in it.combinations(ids,u):
                        calls = []
                        def inspect(i):
                            calls.append(i)
                            return gold[i]
                        out,paid = v._release(original,bundle,ids,set(skip),inspect)
                        self.assertEqual(paid,calls)
                        self.assertEqual(len(set(paid)),len(paid))
                        self.assertTrue(all(out[i]==gold[i] for i in paid))
                        self.assertTrue(all(out[i]==0 for i in ids
                                            if i is not None and i not in paid))
                        d = out.count(None)
                        self.assertIn(d,(0,16))
                        self.assertTrue(all((out[i] is None)==bool(d) for i in bundle))
                        e = sum(x is not None and x!=y for x,y in zip(out,gold))
                        actual[len(paid),e,d] += p/comb(6,u)
                self.assertEqual(actual,v._expand(bits,b))
                self.assertEqual(sum(p for (t,e,d),p in actual.items() if e>(80-d)//20),
                                 Q(sum(bits)>=5,20))

    def test_callback_and_law(self):
        n = 80
        x = [(-1)**i*(1+i%5) for i in range(n)]
        risk = [i%19 for i in range(n)]
        errors = [int(i%9==0) for i in range(n)]
        gold = [int(a>0)^b for a,b in zip(x,errors)]
        for cutoff in (-1,15,100):
            law = v.law(errors,x,risk,cutoff)
            self.assertEqual(v.mean(errors,x,risk,cutoff),
                             sum(p*t for (t,e,d),p in law.items()))
            for seed in range(50):
                out,paid = v.audit(x,risk,gold.__getitem__,cutoff,random.Random(seed))
                e = sum(a is not None and a!=b for a,b in zip(out,gold))
                self.assertGreater(law[len(paid),e,out.count(None)],0)
        with self.assertRaises(ValueError):
            v.audit(x,risk,lambda i:None)
        with self.assertRaises(ValueError):
            v.units(x[:-1],risk[:-1])

    def test_training(self):
        a = v.key('a','T','One, TWO','two TWO three',1)
        self.assertEqual(a,('a','T',True,True))
        b = v.key('a','T','One','one two three',1)
        self.assertNotEqual(a,b)
        offsets = v.fit([a,a,a,b],[4,2,1,16],[1,1,0,1])
        self.assertEqual(v.adjust([a,b],[99,3],offsets),[112,3])
        # Ties at cutoff precede the virtual row.
        bundle,ids = v.units([-2]*80,[15]*80)
        self.assertEqual(bundle,list(range(16)))
        self.assertIsNone(ids[-1])

    def test_exchange(self):
        # Independent priors. Compare all orders, including all possible
        # virtual placements. Here r=3 keeps the small test nontrivial.
        probs = [Q(1,100),Q(1,8),Q(1,2),Q(1)]
        def expected(order):
            total = Q(0)
            for table in it.product([0,1],repeat=3):
                bits = table+(1,)
                mass = Q(1)
                for p,e in zip(probs,bits):
                    mass *= p if e else 1-p
                later = 0
                for i in reversed(order):
                    survival = sum(p*Q(comb(u,later+1),comb(4,later+1))
                                   for u,p in v.rank.sizes(4,3))
                    total += mass*(16 if i==3 else 1)*survival
                    later += bits[i]
            return total
        self.assertEqual(expected([2,1,3,0]),
                         max(map(expected,it.permutations(range(4)))))


if __name__=='__main__':
    unittest.main()
