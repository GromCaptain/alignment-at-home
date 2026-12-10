"""Extra observable context. No label, source index or edit order in packets."""
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import batches
import fresh


def tasks(folder,split):
    result = {}
    with fresh.c.archive(folder,'rte.zip') as archive:
        for i in (1,2,3):
            root = ET.fromstring(archive.read(f'rte/rte{i}_{split}.xml'))
            for item in root:
                result['RTE'+str(i),item.get('id')] = item.get('task')
    return result


def enrich(folder,panels,signs,splits):
    cache = {split:tasks(folder,split) for split in set(splits)}
    captions = {}
    for s,g,i,p,h,_ in fresh.panel.exam.load(folder):
        if s=='cad':
            captions.setdefault(g,{})['base' if i.endswith('-o') else (p,h)] = (p,h)
    index = 0
    for rows,xs,split in zip(panels,signs,splits,strict=True):
        for (s,g,i,p,h,_),x in zip(rows,xs,strict=True):
            index += 1
            if s=='cad':
                family = captions[g]
                extra = [family['base'],sorted(k for k in family if k!='base')]
            elif s=='cb':
                extra = None
            else:
                extra = cache[split][s,i]
            yield json.dumps([index,s,p,h,int(x>0),extra])+'\n'


def packet(folder,direct):
    panels = [fresh.panel.batch(folder),fresh.replication.batch(folder),*fresh.batches(folder)]
    signs = [batches.read('readers.json')[0],batches.read('reviews.json')[0],
             direct[:400],direct[400:]]
    return ''.join(enrich(folder,panels,signs,['test','test','dev','test']))


if __name__=='__main__':
    direct = sum([json.loads(Path('forecasts.json').read_text())[s]['direct'] for s in 'EF'],[])
    with Path(sys.argv[2]).open('x',encoding='ascii',newline='\n') as f:
        f.write(packet(Path(sys.argv[1]),direct))
