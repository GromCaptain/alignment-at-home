# SPDX-License-Identifier: Apache-2.0
"""Small exact checks separate from the proof, and end-to-end CLI examples."""
from fractions import Fraction as F
from itertools import combinations
import json
from math import comb,prod
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import audit as a
from bounds import high,low


def factors(b,w,y,p,j,f):
    # Enumerate the actual question and possible flip, before any refusal.
    lam = a.stake(j,f)
    out = []
    for q in a.Q:
        for flip,pr in ((False,1-f),(True,f)):
            hit = (q[w]==q[y])!=flip
            v = 1-lam*(b-a.H)*(int(hit)-F(1,2))/(p*a.separation(f))
            assert F(1,2)<=v<=F(3,2)
            out.append((pr/3,v))
    mean = sum(t*v for t,v in out)
    assert mean==1-lam*(b-a.H)*(int(w==y)-F(1,4))/p
    return mean,sum(t/v for t,v in out)


def tiny():
    count = 0
    for f in (F(0),F(1,4)):
        for b in (0,1):
            for n in range(1,7):
                for m in range(1,n+1):
                    p = F(m,n)
                    j = next(i for i in range(4) if p*2**i>=1)
                    for level in (j,j+2):
                        lam = a.stake(level,f)
                        z = lam*abs(b-a.H)/(2*p*a.separation(f))
                        pairs = [factors(b,w,0,p,level,f) for w in range(4)]
                        assert pairs[1]==pairs[2]==pairs[3]
                        for k in range(n+1):
                            offset = lam*(b-a.H)*(F(k,n)-F(1,4))
                            for inverse in (0,1):
                                vals = [pairs[int(i>=k)][inverse] for i in range(n)]
                                quota = sum(prod(c) for c in combinations(vals,m))/comb(n,m)
                                assert quota<=(sum(vals)/n)**m
                                coin = prod(1-p+p*v for v in vals)
                                t = offset+p*z*z/(1-z) if inverse else -offset
                                assert coin<=(1+t)**n
                                assert quota<=(1+t/p)**m
                                count += 1
    print("subset and coin moment comparisons",count)


def fill():
    count = 0
    for f in (F(0),F(1,4)):
        for b in (0,1):
            for q in a.Q:
                for r in "01?":
                    row = dict(mode="direct",loss=b,n=1,reports={q+"/"+r:1})
                    parsed = a.parse(row)
                    for y in range(4):
                        vals = []
                        for bit in ("01" if r=="?" else r):
                            lam = a.stake(0,f)
                            signed = F(bit==q[y])-F(1,2)
                            vals.append(1-lam*(b-a.H)*signed/a.separation(f))
                        v = min(vals)
                        base,minus,plus = a.coefficients(b,True,F(1),0,False,f)
                        step = F(base+(minus if parsed[-1][y] else plus),a.DIGITS)
                        assert step<=low(v)-lam*(b-a.H)/4
                        assert step>=high(v)-lam*(b-a.H)/4-F(4,a.DIGITS)
                        count += 1
            for p in (F(0),F(1,100)):
                base,x,y = a.coefficients(b,False,p,0,False,f)
                assert x==y==0 and base==a.down(-a.stake(0,f)*max(b-a.H,0))
    print("bit, veto and rounding comparisons",count)


def reject(call):
    try:
        call()
    except (ValueError,TypeError,KeyError,AttributeError):
        return
    raise AssertionError("invalid input accepted")


def interface():
    first = {"mode":"direct","n":2,"loss":1,"reports":{"0011/0":1,"0101/?":1}}
    second = {"mode":"quota","nominated":False,"n":20,"loss":0,"take":2,"reports":{"0110/1":2}}
    third = {"mode":"coin","nominated":True,"n":4,"loss":1,"rate":"1/10","reports":{}}
    for bad in (dict(first,n=3),dict(second,take=3),dict(third,rate="0.1",other=0),
                dict(first,loss=True),dict(first,reports={"0001/0":2}),
                dict(third,rate="0",reports={"0011/?":1}),dict(third,rate=.1),
                dict(first,reports={"0011/1":-2}),dict(third,rate=2),dict(second,nominated=0)):
        reject(lambda:a.parse(bad))
    reject(lambda:json.loads('{"x":0,"x":1}',object_pairs_hook=a.unique))
    reject(lambda:a.Monitor().add([]))
    reject(lambda:a.Monitor(missing=F(1)))
    reject(lambda:a.Monitor(flip=F(1,3)))
    def cli(*args):
        return subprocess.check_output([sys.executable,"-I","-B",*args],cwd=ROOT,text=True)
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)/"example.jsonl"
        path.write_text(json.dumps([first,second,third])+"\n"+json.dumps([third])+"\n",encoding="utf-8")
        rows = [json.loads(v) for v in cli("audit.py",path,"--windows","--flip","1/4",
                                         "--missing","1/10").splitlines()]
        assert [(r["start"],r["end"]) for r in rows]==[(1,1),(1,2),(2,2)]
        assert rows[1]["registered"]==30 and rows[1]["unregistered_cap"]==3
        assert rows[1]["invited"]==4 and rows[1]["refused"]==1
        assert all(not r["pass"] for r in rows)
        path.write_text(json.dumps([third])+"\n",encoding="utf-8")
        assert "pass False" in cli("calibration.py","0.05",path)
        row = dict(n=12000000,losses=1200000,bad={q+"/"+r:20000 for q in a.Q for r in "01"},
                   good={q+"/"+r:180000 for q in a.Q for r in "01"})
        path.write_text(json.dumps(row)+"\n",encoding="utf-8")
        for bound,expected in (("0",True),("1/2000",True),("1/100",False)):
            result = json.loads(cli("recognition.py",bound,path))
            assert result["pass"]==expected and result["refused"]==0
        # A separate counter can veto an otherwise favorable loss record.
        batch = [dict(mode="quota",nominated=False,loss=b,n=sum(tab.values())*10,
                      take=sum(tab.values()),reports=tab)
                 for b,tab in ((0,row["good"]),(1,row["bad"]))]
        for mode,offset in (("outside",0),("total",1200000)):
            for extra,expected in ((0,True),(12000,False)):
                data = dict(hits=offset+extra,batch=batch)
                path.write_text(json.dumps(data)+"\n",encoding="utf-8")
                result = json.loads(cli("coverage.py",mode,path))
                assert result["pass"]==expected and result["loss_pass_with_cap"]
        path.write_text(cli("feedback.py","demo"),encoding="utf-8")
        out = [json.loads(v) for v in cli("audit.py",path).splitlines()]
        assert len(out)==100 and out[0]["pass"] and not out[-1]["pass"]
        assert out[-1]["registered"]==4000000 and out[-1]["refused"]==0
        # A completely hidden, all-loss stratum cannot pass by growing larger.
        hidden = dict(third,rate="0",n=10**9)
        assert not a.Monitor().add([hidden])["pass"]
    print("invalid inputs, interval allocation, sensitivity and stream replay passed")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    tiny()
    fill()
    interface()
