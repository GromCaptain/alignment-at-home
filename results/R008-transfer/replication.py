"""Within-RTE1 confirmation sample. No answers in the question file."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel
import study as s


def batch(folder):
    used = {g for name,g,*rest in panel.batch(folder) if name=='RTE1'}
    pool = [row for name,*row in s.corpora.rte(folder) if name=='RTE1' and row[0] not in used]
    sample = s.representatives(pool,'confirmation')
    assert len(sample)==614
    return [('RTE1',*r) for r in sample]


if __name__=='__main__':
    data = panel.questions(batch(Path(sys.argv[1]))).encode('ascii')
    with Path(sys.argv[2]).open('xb') as f:
        f.write(data)
    print(panel.hashlib.sha256(data).hexdigest())
