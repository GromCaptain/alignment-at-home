"""Sharp simultaneous protection of arbitrary large subsets of a fixed batch."""
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit
import panel
import replication
from report import HERE,read,table


def contract(n,m,d=None):
    if not 1<=m<=n:
        raise ValueError('bad minimum size')
    if d is None:
        d = m//5
    if not 0<=d<=m//5:
        raise ValueError('service impossible')
    return n-d,(m-d)//20


@lru_cache(None)
def schedule(n,limit):
    if n<=limit:
        return ((0,0),)
    times = sorted({(n*i+9)//10 for i in range(1,11)})
    alpha = F(1,20*max(1,len(times)-1))
    def fail(t,e):
        b = e+limit+1
        if b>n-t+e:
            return False
        return sum(audit.likelihood(n,b,t,j) for j in range(e+1))*alpha.denominator > comb(n,t)
    return tuple((t,audit.first(0,t,lambda e:fail(t,e))-1) for t in times)


@lru_cache(None)
def cost(n,wrong,limit):
    den = comb(n,wrong)
    total = spent = unsafe = 0
    prev = 0
    alive = {0:1}
    for t,cut in schedule(n,limit):
        nxt = {}
        for e,count in alive.items():
            for j in range(max(0,t-n+wrong-e),min(t-prev,wrong-e)+1):
                ways = count*comb(t-prev,j)
                if e+j<=cut:
                    mass = ways*comb(n-t,wrong-e-j)
                    total += mass
                    spent += t*mass
                    unsafe += mass*(wrong-e-j>limit)
                else:
                    nxt[e+j] = nxt.get(e+j,0)+ways
        alive,prev = nxt,t
    assert total==den and 20*unsafe<=den
    return F(spent,den),F(unsafe,den)


def correct_reads(correct,limit,deferrals=0):
    r = limit+1
    needed = F(0)
    if correct>=r:
        target = F(comb(correct,r),20)
        hi = audit.first(r,correct,lambda u:comb(u,r)>target)
        unread = hi-1+(target-comb(hi-1,r))/comb(hi-1,r-1)
        needed = max(0,correct-unread-deferrals)
    return needed


def lower(n,wrong,limit):
    return correct_reads(n-wrong,limit)+F(19,20)*max(0,wrong-limit)


def adaptive_lower(n,wrong,m):
    k,limit = contract(n,m)
    a = correct_reads(n-wrong,m//20)
    d = n-k
    return max(max(0,a-d)+F(19,20)*max(0,wrong-d-limit),
               a-d+F(19,20)*max(0,wrong-limit))


@lru_cache(None)
def single(n,limit):
    """Choose one look under a fixed two percent planning scenario."""
    plan = (n+49)//50
    choices = []
    for i in range(1,21):
        t = (n*i+19)//20
        def fail(e):
            b = e+limit+1
            return (n-t>limit and
                    20*sum(audit.likelihood(n,b,t,j) for j in range(e+1))>comb(n,t))
        cut = audit.first(0,t,fail)-1
        expected = fallback(n,plan,t,cut)
        choices.append((expected,t,cut))
    return min(choices)[1:]


def fallback(n,wrong,t,cut):
    safe = F(sum(audit.likelihood(n,wrong,t,j) for j in range(min(cut,wrong)+1)),comb(n,t))
    return t+(n-t)*(1-safe)


def compare(labels,scores,m,d=None):
    n = len(labels)
    k,limit = contract(n,m,d)
    order = sorted(range(n),key=lambda i:-abs(scores[i]))[:k]
    bad = [int((scores[i]>0)!=labels[i]) for i in order]
    h = sum(abs(scores[i])==5 for i in order)
    w = sum(bad)
    uniform,_ = cost(k,w,limit)
    directed,_ = cost(h,sum(bad[:h]),limit)
    # This cost includes a census outside confidence five.
    one = fallback(h,sum(bad[:h]),*single(h,limit))+k-h
    bound = lower(k,w,limit)
    assert bound<=min(uniform,directed+k-h,one)
    adaptive = adaptive_lower(n,sum((x>0)!=y for x,y in zip(scores,labels)),m)
    return [n,m,k,limit,w,max(0,w-limit),f'{float(adaptive):.1f}',f'{float(bound):.1f}',
            f'{float(uniform):.1f}',f'{float(directed+k-h):.1f}',f'{float(one):.1f}']


def run(folder):
    results = []
    for rows,scores in [(panel.batch(folder),read(HERE/'readers.json')[0]),
                        (replication.batch(folder),read(HERE/'reviews.json')[0])]:
        labels = [r[-1] for r in rows]
        n = len(labels)
        for m in (n,(n+1)//2,80,20,1):
            results.append(compare(labels,scores,m))
    return table(['N','Min group','Keep','Allow','Wrong','Fixes','Adaptive','Fixed',
                  'Uniform','Directed','One look'],results)


if __name__=='__main__':
    print(run(Path(sys.argv[1])))
