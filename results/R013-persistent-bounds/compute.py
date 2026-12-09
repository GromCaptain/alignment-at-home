# SPDX-License-Identifier: Apache-2.0
from contextlib import contextmanager
from fractions import Fraction as F
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bridge
import lower


@contextmanager
def engine(fast):
    if not fast:
        yield None
        return
    path = Path(__file__).resolve().with_name('fast.ps1')
    with subprocess.Popen(['pwsh','-NoProfile','-NonInteractive','-File',str(path)],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        def call(*args):
            print(*args,file=proc.stdin,flush=True)
            return int(proc.stdout.readline())
        try:
            yield call
        finally:
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError('accelerated calculation failed')


def campaign(pairs):
    x = F(1,50)
    for _ in range(99):
        x = max(v*min(1,x/s) for s,v in pairs)
    return x


def designs(kind):
    if kind=='l':
        return [(s,[t for t in lower.MENU if t<=s]) for s in lower.LEVELS]
    if kind!='r':
        raise ValueError(kind)
    menu = ((F(19653284,10**9),)+lower.LEVELS+
            tuple(F(i,10**9) for i in (17793822,17532881,17283305,17044328,
                                       16595450,16181405,15442319,14000000)))
    out = []
    for i,t in enumerate(menu[:6]):
        for s in ([t,(t+menu[i+1])/2] if i<5 else [t]):
            out.append((s,menu[i:]))
    return out


def lower_band(kind,a,b,fast):
    pairs = [(s,lower.solve(a,b,s,menu=menu,fast=fast)) for s,menu in designs(kind)]
    return pairs,campaign(pairs)


if __name__=='__main__':
    with engine('--fast' in sys.argv) as fast:
        for arg in sys.argv[1:]:
            if arg=='--fast':
                continue
            kind,a,b = arg.split(':')
            if kind=='u':
                v = bridge.upper(a,b or None,fast=fast)
                print(arg,v,float(v),flush=True)
            elif kind in ('l','r'):
                pairs,v = lower_band(kind,a,b,fast)
                print(arg,[int(y*lower.D) for _,y in pairs],float(v),flush=True)
            else:
                raise ValueError(arg)
