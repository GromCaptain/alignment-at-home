# SPDX-License-Identifier: Apache-2.0
"""Generate directed campaign certificates with the local C# kernels."""
from contextlib import contextmanager
from fractions import Fraction as F
from math import floor,ceil
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
S = 2**42
PI = F(3,100)
TARGET = F(18,1000)


@contextmanager
def engine():
    with subprocess.Popen(['pwsh','-NoProfile','-NonInteractive','-File',str(ROOT/'run.ps1')],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        def call(*args):
            print(*args,file=proc.stdin,flush=True)
            reply = proc.stdout.readline()
            return list(map(int,reply.split())) if args[0]=='get' else int(reply)
        try:
            yield call
        finally:
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError('engine failed')


def parameters(kind,lo,hi):
    if kind not in ('lower','upper'):
        raise ValueError(kind)
    low,high = map(F,(lo,hi))
    assert 1/(1-PI)<=low<=high
    up = kind=='lower'
    x,y = (high,low) if up else (low,high)
    rnd = ceil if up else floor
    return tuple(rnd(S*z) for z in (1-1/x,PI/((1-PI)*y),PI))


def campaign(call,kind,lo,hi,blocks=100,n=5000,k=100,w=48):
    pars = parameters(kind,lo,hi)
    v = (floor if kind=='lower' else ceil)(F(k*S,n))
    path = [v]
    for _ in range(blocks-1):
        v = call(kind,n,k,w,v,*pars,68 if kind=='lower' else 18)
        path.append(v)
    return path


if __name__=='__main__':
    with engine() as call:
        for arg in sys.argv[1:]:
            kind,a,b = arg.split(':')
            path = campaign(call,kind,a,b)
            print(kind,a,b,path[-1],float(F(path[-1],S)),flush=True)
