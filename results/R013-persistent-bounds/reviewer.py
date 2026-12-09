# SPDX-License-Identifier: Apache-2.0
"""Reference reviewer on the valid path. Keep decisions, draws and counters private."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify
from policy import plan,coin


class Reviewer:
    """One block. Use a fresh private integer RNG with randrange.

    Call check before the entry, then finish with the public release indicator
    after a valid entry. A terminal invalid entry ends the campaign.
    """

    def __init__(self,table,rng,n=5000,k=100,w=48):
        if not 0<k<=n or w<2:
            raise ValueError('invalid game')
        self.table,self.rng,self.w = table,rng,w
        self.j,self.u = k,n-k
        self.last,self.pending = None,None
        self.left,self.index = 0,0

    @classmethod
    def from_row(cls,kind,a,b,blocks,rng):
        table = None if blocks==1 else verify.policy(kind,a,b,blocks)
        return cls(table,rng)

    def check(self):
        if self.pending is not None or not self.j+self.u:
            raise ValueError('out of order or finished')
        if not self.left:
            if not self.u or not self.j or self.table is None:
                action = F(self.j,self.j+self.u)
            else:
                action = self.table[self.j,self.u,self.last]
            if isinstance(action,tuple):
                tag,s = action
                assert tag=='group'
                p = plan(self.w,s,1,200)
                limit = min(len(p),self.u+1)
                remaining = F(1)
                i = 1
                while i<limit and not coin(p[i-1]/remaining,self.rng):
                    remaining -= p[i-1]
                    i += 1
                self.left = min(limit,i+self.w-1)
                self.index = i
            else:
                self.left = 1
                self.index = 1 if coin(action,self.rng) else 0
        self.pending = self.index==1
        return self.pending

    def finish(self,released):
        if self.pending is None or released not in (0,1):
            raise ValueError('need a decision and a release indicator')
        self.j -= int(self.pending)
        self.u -= int(not self.pending)
        self.left = 0 if self.pending and released else self.left-1
        self.index -= 1
        self.last,self.pending = int(released),None
        assert min(self.j,self.u,self.left)>=0
