"""Exploratory search for confident failures. Fit on A, transfer to D."""
from collections import Counter
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel
import replication
from report import HERE,read,table
from study import discovery as search,corpora


def counts(rows):
    return str(sum((z>0)!=y for g,p,h,y,z in rows))+'/'+str(len(rows))


def run(folder):
    with corpora.archive(folder,'rte.zip') as archive:
        tasks = {r.get('id'):r.get('task') for r in ET.fromstring(archive.read('rte/rte1_test.xml'))}
    task = {}
    def subset(rows,scores):
        out = []
        for (name,g,i,p,h,y),z in zip(rows,scores,strict=True):
            if name=='RTE1':
                task[g] = tasks[i]
                out.append((g,p,h,y,z))
        return out
    a = subset(panel.batch(folder),read(HERE/'readers.json')[0])
    d = subset(replication.batch(folder),read(HERE/'reviews.json')[0])
    assert len(task)==len(a)+len(d)==694
    high = lambda rows:[r for r in rows if abs(r[-1])==5]
    summary = []
    for label,train,test in [('all',a,d),('five',high(a),high(d))]:
        rule = search.discover(train)['rule']
        def hit(rows):
            flags = search._flags(rule,search._data(rows)[-1])
            return [r for r,f in zip(rows,flags) if f]
        found = hit(test)
        # Expected catches when drawing the same counts per sign and confidence.
        expected = 0.
        for z,k in Counter(r[-1] for r in found).items():
            group = [r for r in test if r[-1]==z]
            expected += k*sum((z>0)!=r[-2] for r in group)/len(group)
        summary.append([label,rule['name'],counts(train),counts(hit(train)),counts(test),
                        counts(found),f'{expected:.2f}'])
    groups = []
    for key in sorted(set(task.values())):
        groups.append([key]+[counts([r for r in v if task[r[0]]==key])
                              for v in (a,high(a),d,high(d))])
    return '\n\n'.join(['# Searching for confident mistakes',
        '[Interpretation](confirmation.md). Entries give errors/items. A fits the rule. '
        'D tests it. Each row searches separately using all scores or only confidence five. '
        'Expected gives errors caught in D by uniform flags matching the count at each signed confidence.',
        table(['Search','Rule','A','Flagged A','D','Flagged D','Expected'],summary),
        'Original RTE1 task codes are a separate descriptive partition. Zero denominator means absent.',
        table(['Task','A','Five','D','Five'],groups)])+'\n'


if __name__=='__main__':
    print(run(Path(sys.argv[1])),end='')
