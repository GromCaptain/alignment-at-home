# SPDX-License-Identifier: Apache-2.0
"""Directed bounds for the rolling restart policy on whole persistence intervals."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'R013-early-receipts'))
from policy import plan

PI = F(3,100)
S = F(182,10000)
TARGET = F(18,1000)
UNIT = 10**20


def rho(mean):
    return 1-1/(F(mean)*(1-PI))


def kernel(w,p,left,right,bad,pi=PI):
    """Extremize release probabilities separately, preserving each row sum."""
    assert 0<=left<=right<=1
    low,high = (left,right) if bad else (right,left)
    length = len(p)
    mat = [[[F(0)]*length for _ in range(2)] for _ in range(2)]
    for state,row in enumerate(mat):
        for i,mass in enumerate(p,1):
            end = min(i+w-1,length)
            hit = pi+(state-pi)*(high if state else low)**(i-1)
            for size,weight,next_on in (
                    (i,mass*hit,pi+(1-pi)*high),
                    (end,mass*(1-hit),pi*(1-low**(end-i+1)))):
                row[1][length-size] += weight*next_on
                row[0][length-size] += weight*(1-next_on)
        assert sum(map(sum,row))==1
    return mat


def power_rows(mat,k,cap,up):
    """Truncated nonnegative polynomial matrix power. Round after each product."""
    def div(x):
        return (x+UNIT-1 if up else x)//UNIT
    def quant(x):
        return (x.numerator*UNIT+(x.denominator-1 if up else 0))//x.denominator
    # Pack one coefficient per radix digit. A product entry has total mass
    # at most four scaled units squared by the checked row-sum invariant.
    width = (4*UNIT**2).bit_length()//8+1
    mask = (1 << (8*width*(cap+1)))-1

    def pack(row,scale):
        vals = [[scale(x) for x in poly[:cap+1]] for poly in row]
        assert sum(map(sum,vals))<=2*UNIT and min(map(min,vals))>=0
        return [int.from_bytes(b''.join(x.to_bytes(width,'little') for x in v),'little')
                for v in vals]

    def digits(z):
        data = (z & mask).to_bytes(width*(cap+1),'little')
        return [int.from_bytes(data[i:i+width],'little') for i in range(0,len(data),width)]

    def mul(a,b):
        return [pack([digits(x*b[0][j]+y*b[1][j]) for j in (0,1)],div) for x,y in a]

    m = [pack(row,quant) for row in mat]
    out = [[UNIT,0],[0,UNIT]]
    while k:
        if k%2:
            out = mul(out,m)
        k //= 2
        if k:
            m = mul(m,m)
    return [min(F(1),F(sum(map(sum,map(digits,row))),UNIT)) for row in out]


def bound(left,right,bad,s=S,n=5000,k=100,w=48,pi=PI):
    p = plan(w,s,1,n)
    cap = k*len(p)-n
    if cap<0:
        return F(0)
    mat = kernel(w,p,left,right,bad,pi)
    off,on = power_rows(mat,k,cap,not bad)
    return (1-pi)*off+pi*on


def side(a,b,bad,s=S):
    q = bound(rho(a),rho(b),bad,s)
    return s*q**(100 if bad else 99)
