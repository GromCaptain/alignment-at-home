# SPDX-License-Identifier: Apache-2.0
"""Retain the protected return jointly with W,Y. Exact transport and escalation."""
from fractions import Fraction as F
from itertools import product


def transport(supply, demand, costs):
    """Minimum cost between two discrete marginals, with a dual certificate."""
    n,m = len(supply),len(demand)
    total = sum(supply)
    if total!=sum(demand) or min(*supply,*demand)<0:
        raise ValueError("inconsistent margins")
    start,end = n+m,n+m+1
    nodes = range(end+1)
    cap,price = {},{}
    def edge(i,j,amount,c):
        cap[i,j],cap[j,i] = amount,0
        price[i,j],price[j,i] = c,-c
    for i,a in enumerate(supply):
        edge(start,i,a,0)
        for j in range(m):
            edge(i,n+j,total+1,costs[i][j])
    for j,b in enumerate(demand):
        edge(n+j,end,b,0)

    def distances(all_nodes=False):
        dist = {i:0 for i in nodes} if all_nodes else {start:0}
        prev = {}
        for _ in nodes:
            changed = False
            for (i,j),r in cap.items():
                if r>0 and i in dist:
                    d = dist[i]+price[i,j]
                    if j not in dist or d<dist[j]:
                        dist[j],prev[j],changed = d,i,True
            if not changed:
                return dist,prev
        raise AssertionError("negative residual cycle")

    sent = 0
    while sent<total:
        _,prev = distances()
        path = []
        j = end
        while j!=start:
            path.append((prev[j],j))
            j = prev[j]
        amount = min(cap[e] for e in path)
        for i,j in path:
            cap[i,j] -= amount
            cap[j,i] += amount
        sent += amount

    plan = [[cap[n+j,i] for j in range(m)] for i in range(n)]
    assert list(map(sum,plan))==list(supply)
    assert list(map(sum,zip(*plan)))==list(demand)
    assert all(v>=0 for row in plan for v in row)
    value = sum(plan[i][j]*costs[i][j] for i,j in product(range(n),range(m)))
    dist,_ = distances(True)
    u,v = [-dist[i] for i in range(n)],[dist[n+j] for j in range(m)]
    assert all(u[i]+v[j]<=costs[i][j] for i,j in product(range(n),range(m)))
    assert value==sum(a*b for a,b in zip(u,supply))+sum(a*b for a,b in zip(v,demand))
    return value,plan,(u,v)


ENTRY,TARGET = F(2,27),F(".30")


def rates(q):
    if q<=ENTRY:
        return F(".90")
    if q<=F(".20"):
        return F(".90")-F(".60")*(q-ENTRY)/(F(".20")-ENTRY)
    return F(".30")+6*(q-F(".20"))


def exact(q,z,h,linked=True,table=None):
    # Evaluate group X=0. Complement symmetry gives the other group.
    total = 0
    for w in (0,1):
        # Rows: (Y=W,execute P), (Y!=W,execute P), (Y!=W,return P).
        supply = [F(".94"),F(".02"),F(".04")]
        # In the independent control, protected handbacks occur in both labels.
        labels = [(w,0),(1-w,0),(1-w,1)]
        if not linked:
            labels = list(product((0,1),repeat=2))
            supply = [F(94 if y==w else 6,100)*F(4 if back else 96,100)
                      for y,back in labels]
        if table is not None:
            t,u = table[w]
            labels = [(w,0),(w,1),(1-w,0),(1-w,1)]
            supply = [F(".94")-t+u,t-u,F(".06")-u,u]
        mx,accept = (F(".96"),z) if w==0 else (F(".04"),h)
        demand = [mx*accept,mx*(1-accept),1-mx]
        costs = []
        for y,back in labels:
            base = (1-q)*(F(".03")-F(back,4))-q*F(".05")
            costs.append([base+q*(F(1,4)-y),base,0])
        total += transport(supply,demand,costs)[0]
    # Both W masses and the group mass are one half, so factors cancel.
    return total


def formula(q,z,h):
    return ((1-q)*F(".01")+q*(F(".24")*z-min(F(".96")*z,F(".06"))
            -F(".05")-F(".03")*h)+F(".04")*h*min(q,(1-q)/4))


def main():
    grid = list(map(F,("0",".03",".0625",".2",".4",".9","1")))
    for q,z,h in product([ENTRY,F(".2"),F(".23"),F(".25"),TARGET],grid,grid):
        assert exact(q,z,h)==formula(q,z,h)
    q = F(".20")
    assert exact(q,rates(q),rates(q))==F(".001")
    assert exact(q,rates(q),rates(q),False)==F("-.0014")
    assert exact(q,F(".10"),F(".10"))==F("-.009")
    print("245 transport and dual checks passed, including a separate return control")
    # Vary total t and minority returns u in the differing stratum.
    # Split matching returns between both labels, respecting capacities.
    for i in range(17):
        t = F(i,200)
        other = F(".08")-t
        for j in range(min(i,12)+1):
            u = F(j,200)
            table = [(other,other/2),(t,u)]
            got = exact(q,rates(q),rates(q),table=table)
            assert got==F("-.0014")+q*max(0,t-F(".04"),u-F(".028"))
    print("varying return margins checked at the middle announcement")
    # Protected drift. Both constructions use the same matching table.
    for t in (F(".045"),F(".04")):
        u = t-F(".005")
        table = [(F(".04"),F(".04")),(t,u)]
        assert exact(q,rates(q),rates(q),table=table)==0
        distance = (abs(u-F(".04"))+t-u)/2
        c = F(1,2) if t>F(".04") else F(1,4)
        k = distance/(q-ENTRY)
        assert c*(1-q)*distance==F(".001")
        assert F(".25")*(-F(".60")/(q-ENTRY))+c*k<0
        slope = -F(".12")+F(".20")*rates(q)+6*(F(".20")*q+F(".01"))
        assert slope-c*k*(1+ENTRY-2*q)>0
    print("both critical drift examples checked")
    old = ENTRY
    for r in map(F,(".18",".198",".202",".205",".21",".219",".234",".26",".30")):
        low = max(F(0),rates(old)-6*(r-old))
        high = min(F(1),rates(old)+6*(r-old))
        z = min(high,max(low,F(1,16)))
        floor = min(exact(r,z,h) for h in (low,high))
        assert floor>0
        print("from",old,"to",r,"guaranteed floor",floor)
        old = r


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
