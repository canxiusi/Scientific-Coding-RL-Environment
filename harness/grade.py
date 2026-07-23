"""Runs inside the verifier container. Only the supervisor writes the reward."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree

tests = Path('/tests')
out = Path('/logs/verifier')
cfg = json.loads((tests / 'contract.json').read_text())
src = Path(cfg['src'])
work = Path('/tmp/attempt')
app = Path('/app')
candidate = Path('/submission') if Path('/submission').is_dir() else app
out.mkdir(parents=True, exist_ok=True)
for name in ('reward.json', 'reward.txt', 'details.json'):
    (out / name).unlink(missing_ok=True)
work.mkdir()
os.chown(work, 65534, 65534)


def run(cmd, name, *, cwd=work, timeout=180):
    env = dict(PATH='/usr/local/bin:/usr/bin:/bin', HOME=str(work),
               MPLBACKEND='Agg', OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
               NUMBA_NUM_THREADS='2', NUMBA_CACHE_DIR=str(work / 'numba'),
               PYTHONDONTWRITEBYTECODE='1', PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
    with (out / name).open('w') as log:
        return subprocess.run(cmd, cwd=cwd, env=env, user=65534, group=65534,
                              extra_groups=[], timeout=timeout, stdout=log,
                              stderr=subprocess.STDOUT).returncode


def python_checks():
    import pytest, numpy, scipy
    prod = candidate / src
    if not prod.is_dir():
        return {}, 'missing source'
    if any(p.is_symlink() for p in [prod, *prod.rglob('*')]):
        return {}, 'unexpected source symlink'
    target = work / 'repo' / src
    shutil.copytree(prod, target, ignore=shutil.ignore_patterns('*.so','*.pyc','__pycache__'))
    if cfg['domain'] == 'chemistry':
        for so in Path('/opt/ext/src/pymatgen').glob('*/*.so'):
            shutil.copyfile(so, target / so.parent.name / so.name)
    code = run([sys.executable, '-I', '/tests/runner.py'], 'pytest.log')
    report = work / 'report.xml'
    if not report.is_file():
        return {}, 'no test report'
    try:
        root = ElementTree.parse(report)
    except ElementTree.ParseError:
        return {}, 'invalid test report'
    results = {case.attrib['name']:len(case)==0 for case in root.iter('testcase')}
    if code not in [0,1] or len(results)!=cfg['count']:
        return {}, 'candidate import or collection failure'
    return results, None


def math_checks():
    # Only source changes enter the trusted build. No candidate build scripts.
    if not (candidate / 'src').is_dir():
        return {}, 'missing src'
    saved = Path('/opt/original')
    staged = work / 'src'
    shutil.copytree(candidate/'src', staged, symlinks=True)
    if any(p.is_symlink() for p in staged.rglob('*')):
        return {}, 'unexpected source symlink'
    shutil.rmtree(app/'src')
    shutil.copytree(saved,app/'src')
    for path in staged.rglob('*'):
        if not path.is_file() or path.suffix not in {'.h','.cpp','.inc','.inl','.hpp'}:
            continue
        dest=app/'src'/path.relative_to(staged)
        if not dest.exists() or dest.read_bytes()!=path.read_bytes():
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(path,dest)
    if run(['cmake','--build','/build','--target','unit','-j3'],'build.log',cwd=app,timeout=800):
        return {},'candidate build failed'
    code=run(['/build/bin/unit','[onehot-contract],[onehot-zero-width]'],'unit.log',cwd=app/'unit')
    log=(out/'unit.log').read_text(errors='replace')
    results={}
    for row in log.splitlines():
        parts=row.split(',')
        if parts[0]=='table' and len(parts)==6:
            results[','.join(parts[:4])]=parts[4]==parts[5]
        if parts[0]=='symbolic' and len(parts)==5:
            results[','.join(parts[:4])]=parts[4]=='1'
    if len(results)!=80:
        return {},'incomplete unit run'
    results['zero-width']=run(['/build/bin/unit','[onehot-zero-width]'],'empty.log',cwd=app/'unit')==0
    if code and all(results.values()):
        return {}, 'unit runner failed'
    return results,None


try:
    results,reason=(math_checks if cfg['domain']=='mathematics' else python_checks)()
except subprocess.TimeoutExpired:
    results,reason={},'candidate timeout'
passed=sum(results.values())
score=passed/cfg['count']
details=dict(task=cfg['id'],passed=passed,total=cfg['count'],checks=results,candidate_error=reason)
(out/'details.json').write_text(json.dumps(details,indent=2)+'\n')
(out/'reward.json').write_text(json.dumps({'functional':score})+'\n')
print(passed, '/', cfg['count'],reason or '')
