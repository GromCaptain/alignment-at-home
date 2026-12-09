# SPDX-License-Identifier: Apache-2.0
"""Exact two-slot optimization and decision boundaries for total variation balls."""
from fractions import Fraction as F
from math import isqrt

A = ((400,400,100,100),(100,100,400,400))
B = ((495,305,195,5),(5,195,305,495))
FAIR,TILT = F(1,2),F(3,10)


def law(counts):
    return tuple(tuple(F(a,sum(row)) for a in row) for row in counts)


def tv(p,q):
    return sum(abs(a-b) for a,b in zip(p,q))/2


def events(rows,r=0,s=None):
    """Pairs (largest P(S), smallest Q(S)) for a common subset S."""
    if s is None:
        s = r
    p,q = rows
    assert len(p)==len(q) and 0<=r<=1 and 0<=s<=1
    out = [(F(0),F(0)),(F(1),F(1))]
    for mask in range(1,2**len(p)-1):
        ids = [i for i in range(len(p)) if mask>>i & 1]
        out.append((min(F(1),sum(p[i] for i in ids)+r),
                    max(F(0),sum(q[i] for i in ids)-s)))
    return out


def step(ev,c,x=None):
    # No x supplied means choose the best first-check probability.
    if x is None:
        return min((c+(1-c)*q)/(1+c*p+(1-c)*q) for p,q in ev)
    return min(x,min(c-c*x*p+(1-c)*(1-x)*q for p,q in ev))


def play(ev,b=3,x=None):
    c = F(1)
    for _ in range(b):
        c = step(ev,c,x)
    return c


def best_step(rows,r,c,x):
    # Equal radii. Simultaneous least informative channel by clipping.
    a,b = c*x,(1-c)*(1-x)
    loss = max(a*p-b*q for p,q in events(rows))
    return min(x,c-max(0,a-b,loss-(a+b)*r))


def best(rows,r,x,b=3):
    c = F(1)
    for _ in range(b):
        c = best_step(rows,r,c,x)
    return c


def flatten(rows,r):
    p,q = rows
    t = min(r,tv(p,q)/2)
    mass = [a+b for a,b in zip(p,q)]
    def cut(row):
        # Remove t from the highest ratios row_i/mass_i by water filling.
        if not t:
            return [F(0)]*len(row)
        order = sorted((i for i,v in enumerate(mass) if v),
                       key=lambda i:row[i]/mass[i],reverse=True)
        a = b = 0
        for j,i in enumerate(order):
            a += row[i]
            b += mass[i]
            level = (a-t)/b
            if j+1==len(order) or level >= row[order[j+1]]/mass[order[j+1]]:
                return [max(0,u-level*v) for u,v in zip(row,mass)]
        raise AssertionError
    top,bot = cut(p),cut(q)
    flat = ([a-u+v for a,u,v in zip(p,top,bot)],
            [a+u-v for a,u,v in zip(q,top,bot)])
    assert all(min(row)>=0 and sum(row)==1 and tv(row,orig)<=r
               for row,orig in zip(flat,rows))
    return flat


def concentrate(rows,r):
    # Candidate stationary witness for A,B in their listed order only.
    def move(row,start):
        dest = 0 if start else len(row)-1
        z = list(row)
        left = r
        for i in (reversed(range(len(row))) if start else range(len(row))):
            if i==dest:
                continue
            d = min(left,z[i])
            z[i] -= d
            z[dest] += d
            left -= d
        assert tv(z,row)<=r and min(z)>=0 and sum(z)==1
        return z
    return move(rows[0],True),move(rows[1],False)


def bracket(rows,winner,fair_locked,scale=10**10):
    loser = TILT if winner==FAIR else FAIR
    def radii(r):
        return tuple(0 if fair_locked and x==FAIR else r for x in (winner,loser))
    def margin(r):
        u,v = radii(r)
        return play(events(rows,u),x=winner)-best(rows,v,loser)
    lo,hi = 0,scale
    assert margin(F(lo,scale))>0 and margin(F(hi,scale))<=0
    while hi-lo>1:
        mid = (lo+hi)//2
        if margin(F(mid,scale))>0:
            lo = mid
        else:
            hi = mid
    a,b = F(lo,scale),F(hi,scale)
    u,v = radii(b)
    worse = play(events(concentrate(rows,u)),x=winner)
    better = play(events(flatten(rows,v)),x=loser)
    assert margin(a)>0 and worse<better
    return a,b


def design(ev,b,scale=10**15):
    lo = hi = F(1)
    for _ in range(b):
        lo = F((scale*step(ev,lo))//1,scale)
        hi = F(-((-scale*step(ev,hi))//1),scale)
    return lo,hi


def stationary_upper(ev,b,bits=10):
    """Cover every fixed x by dyadic intervals. Bound each affine branch."""
    best_value = F(0)
    m = 2**bits
    for j in range(m):
        l,u = F(j,m),F(j+1,m)
        c = min(u,1-l)
        for _ in range(b-1):
            c = min(u,min(c-c*l*p+(1-c)*(1-l)*q for p,q in ev))
        best_value = max(best_value,c)
    return best_value


def main():
    for name,counts,winner in [('A',A,TILT),('B',B,FAIR)]:
        rows = law(counts)
        print(name)
        for locked in (False,True):
            a,b = bracket(rows,winner,locked)
            print('fair fixed' if locked else 'both can drift',a,b)
        for r in map(F,['0','0.004','0.005','0.01','0.03','0.1']):
            ev = events(rows,r)
            null = max(p for p,q in ev if not q)
            M = None if null else max(p/q for p,q in ev if q)
            print('r',r,'null',null,'M',M,'fair,tilt,optimal B3',
                  *(round(float(play(ev,x=x)),9) for x in (FAIR,TILT,None)),
                  'optimal B100 grid',*design(ev,100))
        # One simultaneous survey certifies the entire adaptive design.
        r = F(1,100)+F(1+isqrt((16*10**18-1)//(5*10000)),10**9)
        ev = events(rows,r)
        xs = [play(ev,b) for b in (3,2,1)]
        print('empirical counts proportional to row, n=10000, drift=.01, r',r)
        print('optimal x, first to last',*xs)
        print('fair, tilt, guaranteed',*(float(play(ev,x=x)) for x in (FAIR,TILT,None)))
        print('oracle upper via least informative law',float(play(events(flatten(rows,r)))))
        print('all fixed x upper, nominal and most favorable at r',
              *(float(stationary_upper(events(z),3)) for z in (rows,flatten(rows,r))))
        print('all fixed x robust upper',float(stationary_upper(ev,3)))
        assert stationary_upper(ev,3)<xs[0]
    print('All strict reversal witnesses verified with stationary channels.')


if __name__ == '__main__':
    main()
