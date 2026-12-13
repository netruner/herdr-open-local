"""Resolve a machine only from the current Herdr inventory."""
import json, os, re, shutil, subprocess, sys
from pathlib import Path
HC=shutil.which('hc') or str(Path.home()/'.local/bin'/('hc.exe' if os.name=='nt' else 'hc'))

def machine(host):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*',host): raise ValueError('Invalid host')
    inventory=json.loads(subprocess.check_output([HC,'machine','ls','--json'],timeout=4))
    for entry in inventory['machines']:
        if entry['name']==host and entry['state']=='connected': return entry
    raise ValueError('Host not found in Herdr')

def command(host):
    if not host: return []
    machine(host)
    return [HC,'exec','--on',host]

def worker(host,name,arg):
    """Send only the requested adapter over stdin. No project installation on remote."""
    root=Path(__file__).parent
    files={'scan':['providers','scan'],'pack':['pack'],'single':['single'],'preview':['preview']}[name]
    src='\n'.join((root/(f+'.py')).read_text(encoding='utf8') for f in files)
    payload=('import sys\nsys.argv=["worker",'+ascii(str(arg))+']\n'+src).encode()
    prefix=command(host)
    attempts=[['python3'],['py','-3'],['python']] if host else [[sys.executable]]
    for python in attempts:
        cmd=prefix+(['-i'] if host else [])+python+['-B','-X','utf8','-']
        result=subprocess.run(cmd,input=payload,capture_output=True,timeout=21)
        if result.returncode==0: return json.loads(result.stdout)
        if result.returncode not in (126,127) and not any(k in result.stderr.lower() for k in (b'not found',b'no such file',b'cannot find',b'not recognized')): break
    raise ValueError('Worker unavailable or unsupported file / Python 3.10+')
