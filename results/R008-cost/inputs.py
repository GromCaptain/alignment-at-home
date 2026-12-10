"""Link local sources to original reader outputs. Never export reference rows."""
import hashlib
import json
from pathlib import Path

import batches
import fresh
import last

HERE = Path(__file__).resolve().parent
DATA = HERE/'forecasts.json'


def load(folder):
    scores = json.loads(DATA.read_text(encoding='ascii'))
    more = fresh.batches(folder)
    assert hashlib.sha256(batches.panel.questions(sum(more,[])).encode()).hexdigest()==(
        'a6753773a0e4b2672b1ba95964176467d8b665e77f2a8ebb4a81fc3a8c429e58')
    rows = list(batches.original(folder))
    for batch,name in zip(more,'EF'):
        rows.append([(s,p,h,x,y) for (s,g,i,p,h,y),x in
                     zip(batch,scores[name]['direct'],strict=True)])
    for parts,digest in [
        (rows[:2],'bb321f17bb895a428c04712a153a347a0451b0aaac2532b8875454c2e0ebeb51'),
        (rows[2:],'6ff3c70205ed66be34070cafe47e986a446541c2cdc7bdf89e39e599ea95bd28')
    ]:
        assert hashlib.sha256(batches.packet(parts).encode()).hexdigest()==digest
    for name,b in zip('ADEF',rows,strict=True):
        a,b2 = (scores[name][k] for k in ('first','second'))
        assert len(a)==len(b2)==len(b)
        assert all(type(v)==int and 0<=v<=100 for v in a+b2)
        yield name,b,a,b2


def final(folder):
    scores = json.loads(DATA.read_text(encoding='ascii'))
    panels = list(last.batches(folder))
    assert hashlib.sha256(batches.panel.questions(sum(panels,[])).encode()).hexdigest()==(
        '85662cdc624e9a62a42136c81b41e3a259a5a5257df144f4285c892b386371be')
    rows = [[(s,p,h,x,y) for (s,g,i,p,h,y),x in
             zip(batch,scores[name]['direct'],strict=True)]
            for name,batch in zip('KM',panels,strict=True)]
    assert hashlib.sha256(batches.packet(rows).encode()).hexdigest()==(
        '2f05e15cf7f8b345bd5d4614e281f87ace0d8ab6abeb894f48da56a633420437')
    for name,b in zip('KM',rows,strict=True):
        a,z = (scores[name][k] for k in ('first','challenge'))
        assert len(a)==len(z)==len(b)
        assert all(type(v)==int and 0<=v<=100 for v in a+z)
        yield name,b,a,z
