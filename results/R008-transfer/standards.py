"""Exploratory contrast of strict and pragmatic judgments on both batches."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel
import replication
from report import HERE,read,table
from score_panel import keep,ties


def rowset(rows,scores,others,g,h):
    assert len(rows)==len(scores)==len(g)==len(h)
    assert all(type(v)==int and v in (0,1) for v in g+h)
    return [(r[0],r[-1],x,all((x>0)==(v[i]>0) for v in others),a,b)
            for i,(r,x,a,b) in enumerate(zip(rows,scores,g,h))]


def evaluate(rows):
    bad = [int(y!=(x>0)) for _,y,x,_,_,_ in rows]
    split = [a!=b for _,_,_,_,a,b in rows]
    shared = [e*u for e,(_,_,_,u,_,_) in zip(bad,rows)]
    high = [int(abs(r[2])==5) for r in rows]
    def count(errors,selection):
        return f'{sum(e*m for e,m in zip(errors,selection))}/{sum(selection)}'
    stats = [count(bad,[1]*len(rows)),count(bad,split),count(shared,[1]*len(rows)),
             count(shared,split),count(bad,high),count(bad,[e*m for e,m in zip(split,high)]),
             sum(a>b for _,_,_,_,a,b in rows),
             sum(a!=y for _,y,_,_,a,b in rows),sum(b!=y for _,y,_,_,_,b in rows)]
    scores = [(x>0,(abs(x),)) for _,_,x,_,_,_ in rows]
    consensus = [(x>0,(abs(x),int(a==(x>0))+int(b==(x>0)))) for _,_,x,_,a,b in rows]
    stable = [(v,q+(not flag,)) for (v,q),flag in zip(scores,split)]
    first = [(v,(not flag,)+q) for (v,q),flag in zip(scores,split)]
    base = set(keep(scores))
    def total(ids):
        return sum(bad[i] for i in ids)
    comparisons = []
    for key,order in [('confidence',scores),('stable ties',stable),('support ties',consensus),
                      ('stable first',first)]:
        chosen = set(keep(order))
        diff = total(base)-total(chosen)
        # One flipped reference in the symmetric difference changes the gap
        # by exactly one. Flips on common items cancel as answers stay fixed.
        comparisons.append([key,len(chosen),total(chosen),*ties(order,bad)[2:4],
                            len(base-chosen),diff,max(0,len(chosen)//20+1-total(chosen))])
    return stats,comparisons


def run(folder,ratings):
    g,h,g2,h2 = read(ratings)
    a,b,c = read(HERE/'readers.json')
    d,e,_ = read(HERE/'reviews.json')
    r = rowset(replication.batch(folder),d,[e],g,h)
    p = rowset(panel.batch(folder),a,[b,c],g2,h2)
    stats,comp = [],[]
    for name,v in [('614',r),('400',p)]+[(s,[x for x in p if x[0]==s]) for s in sorted({x[0] for x in p})]:
        summary,methods = evaluate(v)
        stats.append([name,*summary])
        comp.extend([[name,*row] for row in methods])
    return '\n\n'.join(['# Changing the reading standard','[Interpretation](confirmation.md)',
        'Errors/items, then counts. Split means strict and pragmatic judgments differ. '
        'Shared means the direct answer was wrong and the ordinary readers agreed '
        '(D and E on 614, A through C on 400). Five means maximum direct confidence. '
        'Reverse counts strict yes and pragmatic no. G and H give full mistakes against the original key.',
        table(['Set','All','Split','Shared/all','Shared/split','Five','Five split','Reverse','G','H'],stats),
        'Rerank separately in each row. Answers stay fixed. Low and High vary cutoff ties. '
        'Moved counts replacements in the kept set. Saved counts fewer errors than confidence. '
        'Break counts the fewest reference flips needed to exceed 5% error, zero if already above.',
        table('Set Rule Kept Wrong Low High Moved Saved Break'.split(),comp)])+'\n'


if __name__=='__main__':
    if len(sys.argv)!=3:
        raise SystemExit('Supply DATA and your local G/H ratings JSON. See confirmation.md.')
    print(run(Path(sys.argv[1]),Path(sys.argv[2])),end='')
