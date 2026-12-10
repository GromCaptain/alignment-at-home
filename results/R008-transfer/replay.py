"""Strict replay. Only the explicit fetch stage uses the network."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import report


def command(*args,capture=False):
    start = time.monotonic()
    proc = subprocess.run([sys.executable,'-I','-B','-X','utf8',HERE/args[0],*args[1:]],
                          stdout=subprocess.PIPE if capture else None,check=True)
    print(args[0],round(time.monotonic()-start,1),'seconds',flush=True)
    if capture:
        return proc.stdout.decode('utf8').replace('\r\n','\n')


def evidence(root):
    d = root/'data'
    prices = command('certificates.py','--data',d,capture=True).strip()
    assert prices in (HERE/'optimum.md').read_text(encoding='utf8')
    for script,name in [('optimum','prices'),('flexible','flexible')]:
        dst = root/(name+'.json')
        command(script+'.py',d,dst)
        assert report.read(dst)==report.read(HERE/dst.name),name


def fetch(root):
    import judgments
    d = root/'data'
    command('corpora.py',d,'--fetch')
    command('exam.py',d,'--fetch')
    judgments.load(d,True)


def check(root,jobs):
    d,m,k,e = [root/name for name in ('data','models','known','external')]
    command('test_core.py','--data',d)
    def json_check(name,*args):
        got = json.loads(command(name+'.py',*args,capture=True))
        assert got==report.read(HERE/(name+'.json')),name
    def saved(name,*args):
        dst = root/(name+'.json')
        command(name+'.py',*args,dst)
        assert report.read(dst)==report.read(HERE/dst.name),name
    def analyses():
        command('audit.py',root,root/'audit')
        command('report.py',root,'--check')
        power = command('power.py',root,capture=True).strip()
        assert power in (HERE/'audit.md').read_text(encoding='utf8')
        unknown = command('unknown.py',d,capture=True).strip()
        assert unknown in (HERE/'unknown.md').read_text(encoding='utf8')
        command('noise.py',root)
    # Start long tasks first. Separate workers write separate outputs.
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        a = pool.submit(saved,'access',root)
        b = pool.submit(saved,'ranked',d,m)
        c = pool.submit(json_check,'mixed',d,m)
        command('pairs.py',d,m,k,e,'--check',HERE/'pairs.json')
        json_check('subgroups',d,m,k,e)
        json_check('judgments',root)
        a.result()
        analyses()
        b.result()
        c.result()
    panel = command('score_panel.py',d,HERE/'readers.json',capture=True)
    assert panel==(HERE/'panel-counts.md').read_text(encoding='utf8')
    replication = command('confirm.py',root,capture=True)
    assert replication==(HERE/'confirmation-counts.md').read_text(encoding='utf8')
    assert command('slices.py',d,capture=True)==(HERE/'slices.md').read_text(encoding='utf8')


def train(root,jobs):
    d,m = root/'data',root/'models'
    if any((root/name).exists() for name in ('models','known','external','shadow','audit')):
        raise FileExistsError('Use a new run directory with only data prepared')
    def task(action,*extra):
        command('study.py',action,d,m,*extra)
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        shadow = pool.submit(task,'train-shadow')
        task('train')
        known = pool.submit(task,'known',root/'known')
        task('external',root/'external')
        shadow.result()
        task('shadow',root/'shadow')
        known.result()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['test','fetch','train','check','evidence'])
    p.add_argument('root',type=Path,nargs='?')
    p.add_argument('--jobs',type=int,choices=[1,2,3],default=1,
                   help='additional workers for independent CPU jobs')
    a = p.parse_args()
    report.frozen()
    if a.stage=='test':
        for path in sorted(HERE.glob('test_*.py')):
            command(path.name)
        command('causal.py')
        command('certificates.py')
    elif a.root is None:
        p.error('supply ROOT')
    elif a.stage in ('fetch','evidence'):
        dict(fetch=fetch,evidence=evidence)[a.stage](a.root.resolve())
    else:
        dict(train=train,check=check)[a.stage](a.root.resolve(),a.jobs)
    print('Completed',a.stage)
