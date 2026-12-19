"""Resolve a machine only from the current Herdr inventory."""
import base64, hashlib, json, os, re, shutil, subprocess, sys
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

# A frame stays below hc's 8 MiB stdout cap, including base64 and JSON overhead.
CHUNK=3*1024*1024
MAX_RESPONSE=40_000_000  # 25 MB file/bundle plus base64 and JSON.

def execute(prefix,host,payload):
    attempts=[['python3'],['py','-3'],['python']] if host else [[sys.executable]]
    for python in attempts:
        cmd=prefix+(['-i'] if host else [])+python+['-B','-X','utf8','-']
        result=subprocess.run(cmd,input=payload,capture_output=True,timeout=21)
        if result.returncode==0: return result.stdout
        if result.returncode not in (126,127) and not any(k in result.stderr.lower() for k in (b'not found',b'no such file',b'cannot find',b'not recognized')): break
    if b'Remote folder' in result.stderr:
        raise ValueError('Remote folder - select a file inside / Katalog zdalny - wybierz plik')
    raise ValueError('Worker unavailable or unsupported file / Python 3.10+')

def framed(src,offset):
    # Re-read in bounded frames without leaving temporary files on the source host.
    # The digest binds all frames to one snapshot; a changing bundle is rejected.
    return ('import base64,contextlib,hashlib,io,json\n'
            '_out=io.StringIO()\n'
            'with contextlib.redirect_stdout(_out):\n'
            ' exec('+ascii(src)+', {"__name__":"__main__"})\n'
            '_raw=_out.getvalue().encode("utf-8")\n'
            f'if len(_raw)>{MAX_RESPONSE}: raise ValueError("Worker response exceeds limit")\n'
            f'print(json.dumps({{"offset":{offset},"size":len(_raw),"sha256":hashlib.sha256(_raw).hexdigest(),'
            f'"data":base64.b64encode(_raw[{offset}:{offset+CHUNK}]).decode("ascii")}}))\n').encode()

def worker(host,name,arg):
    """Send only the requested adapter over stdin. No project installation on remote."""
    root=Path(__file__).parent
    files={'scan':['providers','scan'],'pack':['pack'],'single':['single'],'preview':['preview']}[name]
    src='import sys\nsys.argv=["worker",'+ascii(str(arg))+']\n'
    src+='\n'.join((root/(f+'.py')).read_text(encoding='utf8') for f in files)
    prefix=command(host)
    if not host: return json.loads(execute(prefix,host,src.encode()))
    received=bytearray()
    snapshot=None
    while True:
        response=execute(prefix,host,framed(src,len(received)))
        try:
            frame=json.loads(response)
        except (ValueError,UnicodeError) as error:
            raise ValueError('Incomplete remote response - retry the transfer') from error
        try:
            size,digest=frame['size'],frame['sha256']
            if type(size) is not int or not 0<size<=MAX_RESPONSE or not re.fullmatch('[a-f0-9]{64}',digest):
                raise ValueError()
            chunk=base64.b64decode(frame['data'],validate=True)
            if frame['offset']!=len(received) or len(chunk)!=min(CHUNK,size-len(received)):
                raise ValueError()
        except (KeyError,TypeError,ValueError) as error:
            raise ValueError('Incomplete remote response - retry the transfer') from error
        current=(size,digest)
        if snapshot is not None and current!=snapshot:
            raise ValueError('Remote file or bundle changed during transfer - retry')
        snapshot=current
        received.extend(chunk)
        if len(received)==size: break
    if hashlib.sha256(received).hexdigest()!=digest:
        raise ValueError('Incomplete remote response - checksum mismatch')
    return json.loads(received)
