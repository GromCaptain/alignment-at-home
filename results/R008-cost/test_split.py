from fractions import Fraction as Q
from itertools import combinations,product
from math import comb
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import split
import run_audit as cli


class Tests(unittest.TestCase):
    def test_caption_counts(self):
        for adaptive,h,sure,price in [(True,15,True,89.6833994571),
                                      (True,15,False,89.6833994571),
                                      (False,8,True,101.2865961501),
                                      (False,8,False,101.0365961501)]:
            x = [5]*204
            e = [1]*h+[0]*(204-h)
            lot,q,floor = split.plan(204 if adaptive else 188,h,adaptive,sure)
            cost,bad,_ = split.replay(x,[100*t for t in e],e,adaptive,sure=sure)
            self.assertEqual(cost,floor)
            self.assertEqual(q,1)
            self.assertAlmostEqual(float(floor),price,9)
            self.assertEqual(bad,0 if adaptive or sure else Q(1,20))

    def test_exact(self):
        # Use tiny artificial lotteries. Enumerate the masks independently.
        # Pad the high block so the public m=80 interface remains applicable.
        high,low = list(range(74)),list(range(74,80))
        x = [-5]*80
        risk = [90]*74+[10]*6
        for key in [(3,16,15),(4,16,14),(5,0,0),(2,16,20)]:
            i,d,v = key
            a = max(0,d-v)
            lot = {key:Q(1,25),(0,0,0):Q(24,25)}
            q = split.throttle(6,5,lot)
            for tail in product(range(2),repeat=6):
                errors = [1]*74+list(tail)
                cost,bad = Q(24*80,25),Q(0)
                for skip in combinations(low,i):
                    for defer in combinations(sorted(set(low)-set(skip)),a):
                        for clean,p in [(True,q),(False,1-q)]:
                            prob = p/(25*comb(6,i)*comb(6-i,a))
                            out,paid = split.execute(x,high,low,set(skip),set(defer),
                                                     d,v,clean,errors.__getitem__)
                            self.assertEqual(len(paid),len(set(paid)))
                            w = sum(t is not None and t!=y for t,y in zip(out,errors))
                            bad += prob*(w>(80-out.count(None))//20)
                            cost += prob*len(paid)
                with patch.object(split,'plan',return_value=(lot,q,None)):
                    self.assertEqual(split.replay(x,risk,errors),(cost,bad,q))

    def test_perfect(self):
        for adaptive in (False,True):
            for h in (0,1,8,15,16,21,80):
                for sure in (False,True):
                    e = [1]*h+[0]*(80-h)
                    k = 80 if adaptive else 64
                    _,_,floor = split.plan(k,min(k,h),adaptive,sure)
                    cost,bad,_ = split.replay([-5]*80,[90*t for t in e],e,adaptive,sure=sure)
                    self.assertEqual(cost,floor)
                    if sure:
                        self.assertEqual(bad,0)

    def test_resume(self):
        for mode in ('fixed','all','bundle','banded','split-fixed','split-flex'):
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder)/'private'
                spec = dict(mode=mode,confidence=[5,-3]*60,risk=list(range(120)))
                cli.start(spec,path)
                with self.assertRaises(FileExistsError):
                    cli.start(spec,path)
                seen = []
                def read(i):
                    self.assertNotIn(i,seen)
                    seen.append(i)
                    return i%2
                def some(i):
                    if len(seen)==4:
                        raise EOFError
                    return read(i)
                with self.assertRaises(EOFError):
                    cli.resume(spec,path,some)
                result = cli.resume(spec,path,read)
                self.assertEqual(result['reads'],len(seen))
                self.assertEqual(result,cli.resume(spec,path,read))
                for i in seen:
                    self.assertEqual(result['answers'][i],i%2)
                with self.assertRaises(ValueError):
                    cli.resume(dict(spec,risk=[0]*120),path,read)
                with path.open('a') as f:
                    f.write('[')
                with self.assertRaises(ValueError):
                    cli.resume(spec,path,read)


if __name__=='__main__':
    unittest.main()
