# SPDX-License-Identifier: Apache-2.0
"""Maximum hidden service through signed aggregate capacities, without personal receipts."""
from collections import defaultdict,deque
from itertools import combinations,product
from math import comb


def flow(edges,s,t):
    # Directed graph, including parallel and antiparallel edges.
    res = defaultdict(int)
    adj = defaultdict(set)
    for u,v,c in edges:
        assert type(c) is int and c>=0 and u!=v
        res[u,v] += c
        adj[u].add(v)
        adj[v].add(u)
    out = 0
    while True:
        prev = {s:None}
        todo = deque([s])
        while todo and t not in prev:
            u = todo.popleft()
            for v in sorted(adj[u]):
                if v not in prev and res[u,v]:
                    prev[v] = u
                    todo.append(v)
        if t not in prev:
            cut = set(prev)
            assert out==sum(c for u,v,c in edges if u in cut and v not in cut)
            return out,cut
        path = []
        v = t
        while v!=s:
            u = prev[v]
            path.append((u,v))
            v = u
        d = min(res[e] for e in path)
        for u,v in path:
            res[u,v] -= d
            res[v,u] += d
        out += d


def exact_paths(edges,s,t):
    # Separate brute-force packing, suitable for tiny acyclic examples.
    paths = []
    def visit(a,p):
        if a==t:
            paths.append(p)
        else:
            for i,(u,v,c) in enumerate(edges):
                if u==a and c:
                    visit(v,p+[i])
    visit(s,[])
    ranges = [range(1+min(edges[i][2] for i in p)) for p in paths]
    return max(sum(v) for v in product(*ranges)
               if all(sum(k for k,p in zip(v,paths) if i in p)<=c
                      for i,(_,_,c) in enumerate(edges)))


def errors(edges,s,t,gamma):
    # A bad certificate could have understated this edge's capacity by 'extra'.
    assert 0<=gamma<=len(edges)
    return max((flow([(u,v,c+(d if j in S else 0)) for j,(u,v,c,d) in enumerate(edges)],s,t)[0],S)
               for S in combinations(range(len(edges)),gamma))


def main():
    arcs = (("s","a"),("s","b"),("a","b"),("a","t"),("b","t"))
    for caps in product(range(3),repeat=5):
        e = [(*uv,c) for uv,c in zip(arcs,caps)]
        assert flow(e,"s","t")[0]==exact_paths(e,"s","t")
    print("path packings checked",3**5)
    # Two independent bottlenecks in series, estimates in service units.
    e = [("s","a",100,900),("a","t",100,900)]
    assert [errors(e,"s","t",g)[0] for g in range(3)]==[100,100,1000]
    print("serial capacity with 0, 1, 2 erroneous declarations",100,100,1000)
    # Global error budget across five residual declarations with overlapping routes.
    e = [("s","a",120,180),("s","b",480,120),("a","t",450,100),
         ("b","t",180,260),("b","a",60,20)]
    for i in range(4):
        print("bad declarations",i,"max hidden services and faulty edge indices",errors(e,"s","t",i))
    # A user may refuse at every stage: state depends only on signed physical limits.
    # Capacities for registered service must be removed exactly once, or leave
    # the whole frame and subtract only the validated number of registered paths.
    assert flow([("s","t",7),("s","t",3),("t","s",4)],"s","t")[0]==10


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
