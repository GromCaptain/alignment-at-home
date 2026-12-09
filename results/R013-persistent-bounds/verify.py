# SPDX-License-Identifier: Apache-2.0
"""Check the interval cover. With --recompute, also regenerate its integer entries."""
import argparse
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import compute
from compute import bridge,lower

TARGET = F('.018')


def rows():
    for line in Path(__file__).with_name('bounds.txt').read_text(encoding='ascii').splitlines():
        kind,a,b,*nums = line.split()
        yield kind,a,b,list(map(int,nums))


def pairs(kind,nums):
    menu = compute.designs(kind)
    assert len(menu)==len(nums)
    return [(s,F(v,lower.D)) for (s,_),v in zip(menu,nums)]


def policy(kind,a,b,blocks):
    """Return one block's action table for 2..100 blocks left, endpoints as strings."""
    assert 2<=blocks<=100
    nums = next(n for t,x,y,n in rows() if (t,x,y)==(kind,a,b))
    choices = pairs(kind,nums)
    x = F('.02')
    for _ in range(blocks-1):
        x,index = max((v*min(1,x/s),i) for i,(s,v) in enumerate(choices))
    s,menu = compute.designs(kind)[index]
    record = {}
    v = lower.solve(a,b,s,menu=menu,record=record)
    assert v==choices[index][1]
    return record


def check(args,fast):
    end = {False:F('12.5'),True:F(805)}
    weakest = {False:F(1),True:F(0)}
    count = 0
    for kind,a,b,nums in rows():
        upper = kind=='u'
        assert end[upper] is not None and F(a)<=end[upper]
        end[upper] = None if b=='inf' else F(b)
        assert end[upper] is None or F(a)<end[upper]
        if upper:
            v, = nums
            bound = F(v,bridge.D)
            assert bound<TARGET
            weakest[True] = max(weakest[True],bound)
        else:
            bound = compute.campaign(pairs(kind,nums))
            assert bound>=TARGET
            weakest[False] = min(weakest[False],bound)
        if args.recompute and (args.side=='all' or (args.side=='upper')==upper):
            if upper:
                expected = [int(bridge.upper(a,None if b=='inf' else b,fast=fast)*bridge.D)]
            else:
                result,_ = compute.lower_band(kind,a,b,fast)
                expected = [int(v*lower.D) for _,v in result]
            assert nums==expected,(kind,a,b,nums,expected)
            count += 1
            print('reproduced',kind,a,b,flush=True)
    assert end=={False:F(300),True:None}
    print('cover verified, weakest lower and upper',*[float(x) for x in weakest.values()])
    print('rows recomputed',count)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--recompute',action='store_true')
    parser.add_argument('--fast',action='store_true',help='use PowerShell and checked C# arithmetic')
    parser.add_argument('--side',choices=('lower','upper','all'),default='all')
    args = parser.parse_args()
    with compute.engine(args.fast and args.recompute) as fast:
        check(args,fast)
