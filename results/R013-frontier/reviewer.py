# SPDX-License-Identifier: Apache-2.0
"""Valid-path reviewer. Keep state, artificial reports and private draws internal."""
from bisect import bisect_right
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import PI,S,parameters,campaign


def draw(rng,p):
    assert 0<=p<=1
    return rng.randrange(p.denominator)<p.numerator


class Reviewer:
    """One block per instance. Use a dedicated open engine and a private RNG.

    Pass the actual mean and endpoints of a certified lower interval as
    decimal strings. The channel simulation needs the actual transition law.
    """

    def __init__(self,call,rng,mean,lo,hi,blocks,n=5000,k=100,w=48):
        if not (F(lo)<=F(mean)<=F(hi) and 1<=blocks<=100):
            raise ValueError('invalid mean or horizon')
        self.call,self.rng,self.w = call,rng,w
        self.j,self.u = k,n-k
        self.real,self.sim = -1,-1
        self.left,self.pending = 0,None
        self.base = (PI/((1-PI)*F(mean)),1-1/F(mean),PI)
        p,a,pi = parameters('lower',lo,hi)
        self.target = (F(a,S),F(p,S),F(pi,S))
        self.final = blocks==1
        if not self.final:
            c = campaign(call,'lower',lo,hi,blocks-1,n,k,w)[-1]
            self.value = call('book',n,k,w,c,p,a,pi,68)

    def check(self):
        if self.pending is not None or not self.j+self.u:
            raise ValueError('out of order or finished')
        if not self.left:
            self.left,self.index = 1,0
            if self.final or not self.j or not self.u:
                self.index = int(draw(self.rng,F(self.j,self.j+self.u)))
            else:
                _,*law = self.call('get',self.j,self.u,self.sim)
                ticket = self.rng.randrange(S)
                if len(law)==1:
                    self.index = int(ticket<law[0])
                else:
                    y,z,*cdf = law
                    d,total = len(cdf),cdf[-1]
                    extend = total-y<=ticket<total+z
                    self.index = bisect_right(cdf,ticket)+1 if ticket<total+z else 0
                    self.left = d+int(extend)
                    if self.index:
                        self.left = min(self.left,self.index+self.w-1)
        self.pending = self.index==1
        return self.pending

    def finish(self,released):
        if self.pending is None or released not in (0,1):
            raise ValueError('need a decision and actual release indicator')
        q,d = self.base[self.real],self.target[self.sim]
        assert q<=d
        self.real = int(released)
        self.sim = int(released or draw(self.rng,(d-q)/(1-q)))
        self.j -= int(self.pending)
        self.u -= int(not self.pending)
        self.left = 0 if self.sim else self.left-1
        self.index -= 1
        self.pending = None
        assert min(self.j,self.u,self.left)>=0
