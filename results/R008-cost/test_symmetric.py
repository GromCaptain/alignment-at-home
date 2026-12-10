"""Small independent checks for symmetric.py."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import symmetric as s


class Audit(unittest.TestCase):
    def test_domain(self):
        with self.assertRaises(ValueError):
            s.inspect(range(100),lambda i:None,3)
        for n in (0,2):
            s.verify(s.solve(n,n,n))

    def test_enumerate(self):
        for n in range(9):
            for l in range(n+1):
                plan = s.greedy(n,l)
                stats = [[0,0,0] for _ in range(n+1)]
                for seq in product((0,1),repeat=n):
                    calls = []
                    def read(i):
                        calls.append(i)
                        return seq[i]
                    t = s.inspect(range(n),read,l)
                    self.assertEqual(calls,list(range(t)))
                    row = stats[sum(seq)]
                    row[0] += 1
                    row[1] += t
                    row[2] += sum(seq[t:])>l
                for w,(total,cost,bad) in enumerate(stats):
                    self.assertEqual((Q(cost,total),Q(bad,total)),s.performance(n,w,l,plan))
                    self.assertLessEqual(20*bad,total)

    def test_bellman(self):
        # Exhaust every deterministic Markov stop mask before the safe cap.
        n,l = 4,1
        states = [(t,e) for t in range(n-l) for e in range(t+1)]
        prices = {2:Q(3,7),3:Q(9),4:Q(5,2)}
        for w in range(n+1):
            values = []
            for flags in product((0,1),repeat=len(states)):
                plan = s.track(n,l,[a for a,f in zip(states,flags) if f])
                values.append(s.saved(n,w,plan)-sum(z*s.risk(n,l,m,plan)
                                                   for m,z in prices.items()))
            self.assertEqual(max(values),s.best(n,w,l,prices)[0])

    def test_tampering(self):
        row = json.loads((s.HERE/'symmetric.json').read_text(encoding='ascii'))[-1]
        s.verify(row)
        for key,value in [('reads','0'),('dual',{}),('plans',[['1',[[0,0]]]])]:
            changed = deepcopy(row)
            changed[key] = value
            with self.assertRaises(ValueError):
                s.verify(changed)

    def test_certificates(self):
        rows = json.loads((s.HERE/'symmetric.json').read_text(encoding='ascii'))
        self.assertEqual(s.CASES,[(r['n'],r['w'],r['limit']) for r in rows])
        for r in rows:
            s.verify(r)


if __name__=='__main__':
    unittest.main()
