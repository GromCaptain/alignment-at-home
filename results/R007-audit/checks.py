# SPDX-License-Identifier: Apache-2.0
"""Regression checks. Optionally compare the blinded input key to the pinned paper."""
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for name,digest in [
        ('packet.py','2d1d0b1ea552705f47f320e265ef0ae605d914d84842e11906bed6c361c16531'),
        ('protocol.md','4f8d51813482bddaec23c9983eff7bda64db02748618238f42e33a54025d297b')]:
        assert sha256((HERE/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==digest
    s = runpy.run_path(str(HERE/'score.py'))
    rows = s['records']()
    for r in rows:
        first = s['exact'](r['summary'])
        assert r['A1'][0]==r['B1'][0]==r['R'][0]==first
        assert r['T'][0]==s['exact'](r['summary'],r['target'])
    assert [r['id'] for r in rows if r['open'] and r['A1'][1]!=r['label'].lower()]==[
        'L01','L02','L05','L08','L09','L11','P04','P05','P09','P10','P12']
    for batch,miss,delay,prob,held in [(rows[:12],Q(3,2),Q(3,2),Q(27,28),6),
                                       (rows[12:],Q(15,4),Q(3,4),1,3)]:
        assert sum(r['target_reader']=='A' for r in batch)==6
        table = s['policies'](batch)
        assert table['panel release U']==table['R release U']==(miss,delay,prob)
        assert table['panel hold U']==(0,held,0)
        assert table['T release U']==table['T hold U']==(0,0,0)
        assert table['audit A1']==table['audit target']==(sum(not r['truth'] for r in batch)-2,0,1)
    # A different omission defeats the field that disambiguates L03 and L11.
    assert rows[2]['summary']==rows[10]['summary'] and rows[2]['truth']!=rows[10]['truth']
    assert s['exact'](rows[1]['summary'],'line 4 = 5')=='U'
    # Test the price transition and cases with zero or full expert capacity.
    solve = runpy.run_path(str(HERE/'holds.py'))['solve_one_shot']
    for t in (Q(1,100),Q(1,5),Q(2,5),Q(1,2),Q(2)):
        v,_ = solve(6,6,2,2,1,t)
        assert v==min(Q(5,3),Q(4,3)+2*t/(1+t))
    for k in range(6):
        assert solve(2,3,k,0,1,1)[0]==0
        assert solve(2,3,k,5,1,1)[0]==max(3-k,0)+Q(2-max(k-3,0),2)
    print("Packet hashes, judgments, policy endpoints and price controls passed.")
    if len(sys.argv)>1:
        src = runpy.run_path(str(HERE.parent/'R012-control-comparison'/'reconstruct.py'))
        pts,_ = src['points'](src['figure'](Path(sys.argv[1])))
        expected = {key:src['integer'](xy[0],2000) for key,xy in pts.items() if key!='D50'}
        assert expected=={key:w for key,w,_ in s['PACKET']['POINTS']}
        print("All 12 numerators agree with the pinned two-panel reconstruction.")


if __name__=='__main__':
    main()
