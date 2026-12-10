# SPDX-License-Identifier: Apache-2.0
"""Check stored coverage, optionally regenerating the numerical bounds."""
import argparse
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import S,TARGET,campaign,engine


def rows():
    for line in Path(__file__).with_name('bounds.txt').read_text(encoding='ascii').splitlines():
        kind,a,b,v = line.split()
        yield kind,int(a),int(b),int(v)


def cover(data):
    end = {'lower':300,'upper':700}
    weakest = {'lower':S,'upper':0}
    for kind,a,b,v in data:
        assert a<=end[kind] and a<b and 0<=v<=S
        if kind=='lower':
            assert F(v,S)>TARGET
            weakest[kind] = min(weakest[kind],v)
        else:
            assert F(v,S)<TARGET
            weakest[kind] = max(weakest[kind],v)
        end[kind] = max(b,end[kind])
    assert end=={'lower':555,'upper':805}
    for kind,v in weakest.items():
        print(kind,'weakest',v,'/',S,float(F(v,S)))


def main():
    if not __debug__:
        raise RuntimeError('enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--recompute',action='store_true')
    parser.add_argument('--side',choices=('lower','upper','both'),default='both')
    args = parser.parse_args()
    data = list(rows())
    cover(data)
    print('stored rows',len(data))
    if not args.recompute:
        print('no campaign recalculated')
        return
    replay = []
    with engine() as call:
        for kind,a,b,v in data:
            if args.side in (kind,'both'):
                actual = campaign(call,kind,a,b)[-1]
                print(kind,a,b,actual,'match' if actual==v else 'different integer',flush=True)
                assert F(actual,S)>TARGET if kind=='lower' else F(actual,S)<TARGET
                v = actual
            replay.append((kind,a,b,v))
    cover(replay)


if __name__=='__main__':
    main()
