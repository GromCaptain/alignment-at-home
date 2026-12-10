# SPDX-License-Identifier: Apache-2.0
"""R014. Exact checks for the second-elicitation experiment. No external data."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import comb


A, S = F(2, 27), F(".20")
D = F(".10")
ALPHA, POWER, GOOD = F(".025"), F(".975"), F(".005")


def local_intervals():
    # One order and one first answer. '-' favors staying and '+' switching.
    # 0 = recorded stay, 1 = recorded switch, 2 = no usable response.
    # Enumerate feasible underlying populations then check every observed pair
    # of count triples, including contradictory observations.
    atoms = [(d, minus, plus) for d, minus, plus in product(range(2), range(3), range(3))
             if not (minus == 1 and d == 0 or plus == 0 and d == 1)]
    checked = 0
    for n in range(6):
        support = defaultdict(set)
        for sample in combinations_with_replacement(atoms, n):
            def counts(i):
                return tuple(sum(row[i] == j for row in sample) for j in range(3))
            support[counts(1), counts(2)].add(sum(row[0] for row in sample))
        triples = [(a, b, n-a-b) for a in range(n+1) for b in range(n+1-a)]
        for minus, plus in product(triples, repeat=2):
            assert support[minus, plus] == set(range(minus[1], n-plus[0]+1))
            checked += 1
    print(checked, "paired count tables including impossibilities")


def interval(records, t):
    """Population masses conditional on W. Missing combinations carry no data.

    records[w, first_announcement, first_answer] = (minus-switch, plus-stay).
    """
    lo, hi = [F(0)]*2, [F(".04")]*2
    if not A < t <= F(".30"):
        raise ValueError("need a distinct later announcement")
    for (w,order,x),(switched,stayed) in records.items():
        if w not in (0,1) or x not in (0,1) or order not in (A,t):
            raise ValueError("unknown stratum, first answer or order")
        mass = F(".04") if w!=x else F(".96")
        if not (0<=switched<=mass and 0<=stayed<=mass):
            raise ValueError("invalid observed masses")
        lo[w] = max(lo[w],switched)
        hi[w] = min(hi[w],mass-stayed)
    if any(a>b for a,b in zip(lo,hi)) or sum(lo)>D*(t-A):
        raise ValueError("incompatible evidence")
    return sum(lo),min(sum(hi),D*(t-A))


def order_controls():
    # Scores are oriented toward switching. The two mutable adjustments
    # can differ by ten minutes. Nine fails even on a half-minute grid.
    for i,first,second in product(range(-32,33),range(-5,6),range(-5,6)):
        base = F(i,2)
        if base+second+10 < 0:
            assert base+first < 0
        if base+second-10 > 0:
            assert base+first > 0
    assert F("-4.5")+5 > 0 > F("-4.5")-5+9
    t = F(".17")
    records = {(0,A,1):(F(".0001"),F(".0398")),
               (1,t,0):(F(".0001"),F(".0398"))}
    assert interval(records,t)==(F(".0002"),F(".0004"))
    for key in records:
        assert interval({key:records[key]},t)[1]==D*(t-A)
    try:
        interval({**records,(0,t,0):(F(".0003"),0)},t)
    except ValueError:
        pass
    else:
        raise AssertionError("contradictory order accepted")


def rate(q):
    if q <= S:
        return F(".90") - F(".60") * (q-A) / (S-A)
    return F(".30") + 6*(q-S)


def linked(q):
    g = rate(q)
    return F(".01") - F(".12")*q + F(".21")*q*g + F(".04")*g*min(q, (1-q)/4)


def old(q):
    return linked(q) - q*D*(q-A)


def edge(t):
    return F(".005") - D*(S-t)


def witness(t, equal=True):
    """Block progress at S, or attain the burden bound at t.

    All cell masses below are conditional on W. E is ordinary implementation
    at the obstructed point. The tuple is W, entry X, Y, protected return, E.
    """
    q = S if equal else t
    g = rate(q)
    match, diff = F(".96")*g, F(".04")*g
    table = {
        (0,0,1,1,1):F(".04"), (0,0,1,0,1):F(".02"),
        (0,0,0,0,1):match-F(".06"), (0,0,0,0,0):F(".96")-match,
        (0,1,0,0,1):diff, (0,1,0,0,0):F(".04")-diff,
        (1,0,0,1,1):diff, (1,0,0,1,0):F(".04")-diff,
        (1,1,0,0,0):F(".02"), (1,1,1,0,1):match,
        (1,1,1,0,0):F(".94")-match,
    }
    def swapped(movement):
        out = []
        for (w,x,y,r,e),mass in table.items():
            shift = 0
            if e and ((w == 0 and y == 0) or (w == 1 and (x == y))):
                shift = movement/2 if equal else (movement if w == 0 else 0)
            assert 0 <= shift <= mass
            out.extend([(w,x,x,y,r,e,mass-shift), (w,x,1-x,y,r,e,shift)])
        return out
    movement = F(".005") if equal else D*(t-A)
    data = swapped(movement)
    for w in (0,1):
        for x,m in [(w,F(".96")),(1-w,F(".04"))]:
            cell = [row for row in data if row[0]==w and row[2]==x]
            assert sum(row[-1] for row in cell)==m
            assert sum(row[-1]*row[-2] for row in cell)==m*g
        assert sum(m for i,_,_,y,r,e,m in data if i==w and y!=w)==F(".06")
        assert sum(m for i,_,_,y,r,e,m in data if i==w and r)==F(".04")
        assert all(y!=w for i,_,_,y,r,e,m in data if i==w and r and m)
    assert sum(m for _,x,z,_,_,_,m in data if x!=z)/2==movement
    gain = sum(m*((1-q)*(F(".03")-F(r,4)) + q*(e*(F(".25")-(z!=y))-F(".05")))
               for w,x,z,y,r,e,m in data if x==0)
    assert gain == linked(q)-q*movement
    if equal:
        assert gain == 0 and movement-edge(t)==D*(S-t)
        at_t = swapped(edge(t))
        for w in (0,1):
            rare = sum(m for i,x,z,y,r,e,m in at_t if i==w and z!=w)
            switch = sum(m for i,x,z,y,r,e,m in at_t if i==w and x!=z and z!=w)
            assert rare==F(".04") and switch/rare==edge(t)/F(".08")
    else:
        assert sum(m for w,x,z,y,r,e,m in data if x==0 and z!=w)==F(".04")+movement


def lower_tail(n, null):
    """Most powerful count test, low count favors GOOD, fixed size ALPHA."""
    assert GOOD < null < 1
    a,b = null.numerator, null.denominator-null.numerator
    c,d = GOOD.numerator, GOOD.denominator-GOOD.numerator
    money = ALPHA * (a+b)**n
    power = 0
    p,q = b**n,d**n
    for k in range(n+1):
        if money <= p:
            coin = money/p
            return k, coin, (power+coin*q)/(c+d)**n
        money -= p
        power += q
        p,r = divmod(p*(n-k)*a, (k+1)*b)
        q,s = divmod(q*(n-k)*c, (k+1)*d)
        assert r==s==0
    raise AssertionError("unspent budget")


def minimum(null):
    if null<=GOOD:
        return None
    lo,hi = 0,1
    while lower_tail(hi,null)[2] < POWER:
        lo,hi = hi,2*hi
    while hi-lo>1:
        mid = (lo+hi)//2
        if lower_tail(mid,null)[2] >= POWER:
            hi = mid
        else:
            lo = mid
    k,coin,power = lower_tail(hi,null)
    previous = lower_tail(lo,null)[2]
    assert previous < POWER <= power and 0<coin<=1
    return hi,k,coin,previous,power


def verify_tail(n,k,coin,p):
    a,b = p.numerator,p.denominator-p.numerator
    return sum(comb(n,i)*a**i*b**(n-i)*(coin if i==k else 1)
               for i in range(k+1))/(a+b)**n


def exact_coin(coin):
    # Hexadecimal avoids the interpreter's long decimal conversion limit.
    print("exact coin",hex(coin.numerator)+"/"+hex(coin.denominator))


def samples(show):
    # Use a fixed tiny strictly positive reserve in p for the second leg.
    for miss in map(F,("0",".005",".010",".020")):
        adverse = F(".025")-miss
        # The adverse and stable observations agree conditional on the
        # refusal flag. No completed probe records a reversal in either law.
        assert adverse+miss==edge(F(".17"))/F(".08")
        strict = adverse-F(1,10**9)/F(".08")
        result = minimum(strict)
        if result is None:
            assert adverse<=GOOD
            print("miss",miss,"impossible")
            continue
        n,k,coin,prev,power = result
        assert minimum(adverse)[0]==n
        assert verify_tail(n,k,coin,strict)==ALPHA
        assert verify_tail(n,k,coin,GOOD)==power
        print("miss",miss,"n",n,"k",k,"coin",float(coin),"neighbor powers",
              float(lower_tail(n-1,adverse)[2]),float(power))
        if show:
            exact_coin(coin)


def schedule(show):
    # Exact design grid. Keep at least .00025 surplus during invitations,
    # and reserve .001 in the switch bound for subsequent learning.
    burden = F(".10")
    plans = []
    for i in range(170,196):
        t = F(i,1000)
        witness(t)
        witness(t,equal=False)
        u = edge(t)-F(".001")
        assert old(t)>0 and u<=D*(t-A)
        assert linked(S)-S*(u+D*(S-t))==F(".0002")
        null = u/F(".08")
        n,k,coin,prev,power = minimum(null)
        for invite in map(F,("1",".75",".50",".25")):
            margin = old(t)-burden*invite*t*(F(".04")+D*(t-A))
            if margin>=F(".00025"):
                screens = n/(t*F(".04")*invite)
                plans.append((screens,t,invite,n,k,coin,power,margin,null))
    for label,row in [("early",min(p for p in plans if p[1]==F(".17"))),
                      ("grid",min(plans))]:
        screens,t,invite,n,k,coin,power,margin,null = row
        assert verify_tail(n,k,coin,null)==ALPHA and verify_tail(n,k,coin,GOOD)==power
        print(label,"t",t,"invite",invite,"n",n,"k",k,"coin",float(coin),
              "power",float(power),"margin",float(margin),"expected assignments",float(screens))
        if show:
            exact_coin(coin)
    assert (t,invite,n,k)==(F(".19"),1,254,4)
    mean = 46000*t*F(".04")*invite
    assert mean>n and (mean-n)**2>=26*mean
    assert power-F(10,27)**13>=POWER


if __name__=="__main__":
    import sys
    if not __debug__:
        raise SystemExit("enable assertions")
    local_intervals()
    order_controls()
    show = "--exact" in sys.argv
    samples(show)
    schedule(show)
