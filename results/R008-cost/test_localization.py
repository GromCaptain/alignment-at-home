"""Independent finite checks of localization claims."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import combinations,permutations,product
import json
from math import comb,factorial
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import localization as a


class Localization(unittest.TestCase):
    def test_limit_proof(self):
        self.assertEqual([cost for _,cost in a.limits()],
                         ['0.527129195','0.609700314','0.675152411','0.726734192','0.767228889'])

    def test_certificates(self):
        rows = json.loads((a.HERE/'localization.json').read_text(encoding='ascii'))
        self.assertEqual(set(rows),set(a.PANELS))
        for name,(k,w) in a.PANELS.items():
            prices = list(map(a.verify,rows[name]))
            self.assertEqual(sorted(prices[:-1]),prices[:-1])
            self.assertLessEqual(prices[0],prices[-1])
            self.assertLessEqual(prices[-1],prices[1])
            self.assertEqual(len(prices),len(list(a.cases(k,w))))

    def test_tampering(self):
        row = a.solve(5,1,2,1,1)
        a.verify(row)
        for key,value in [('reads','0'),('prices',[]),('plans',[['1',[[0,0,1,2]]]])]:
            changed = deepcopy(row)
            changed[key] = value
            with self.assertRaises(ValueError):
                a.verify(changed)

    def test_all_tables(self):
        # Exhaust the executable policy for every actual table, even when
        # several nominations are false. Explicit permutations and coin masses
        # bypass both prefix counting and hypergeometric probability formulas.
        n,h,b,c,l = 3,1,2,2,1
        tail = list(range(n))
        nominees = list(range(n,n+b))
        holes = list(range(n+b,n+b+c))
        row = a.solve(n,h,b,c,l)
        optimum = a.verify(row)
        plans = [(Q(p),plan) for p,plan in row['plans']]
        plans.append((1-sum(p for p,_ in plans),[]))
        for table in product((0,1),repeat=n+b+c):
            cost = risk = Q(0)
            for p,plan in plans:
                for order in permutations(tail):
                    for extras in permutations(holes):
                        paid = set()
                        def check(i):
                            self.assertNotIn(i,paid)
                            paid.add(i)
                            return table[i]
                        count = a.execute(plan,list(order),nominees,list(extras),check)
                        self.assertEqual(count,len(paid))
                        mass = p/(factorial(n)*factorial(c))
                        cost += mass*count
                        if sum(table)-sum(table[i] for i in paid)>l:
                            risk += mass
            self.assertLessEqual(risk,a.ALPHA)
            if sum(table[:n])==h and sum(table[n:n+b])==b and sum(table[n+b:])==0:
                self.assertEqual(cost,optimum)

    def test_rank_average(self):
        for n in range(1,7):
            for h in range(n+1):
                for b,c in [(0,0),(2,0),(2,1)]:
                    value = sum(a.rank.mean([1]*b+[0]*c+[int(i in ids) for i in range(n)],3)
                                for ids in combinations(range(n),h))
                    self.assertEqual(value/comb(n,h),a.rank_average(n,h,b,c,2))

    def test_pointwise_and_anonymous_endpoints(self):
        sys.path.insert(0,str(a.HERE.parent/'R008-transfer'))
        import optimum
        import symmetric
        for n,b in [(6,2),(11,4)]:
            l = 1
            self.assertEqual(a.verify(a.solve(n,0,b,0,l)),Q(optimum.solve(n+b,b,l)['reads']))
            self.assertEqual(a.verify(a.solve(n,b,0,0,l)),symmetric.verify(symmetric.solve(n,b,l)))


if __name__=='__main__':
    unittest.main()
