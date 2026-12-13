import base64,json,os,re,subprocess,sys,tempfile,shutil
from pathlib import Path,PureWindowsPath,PurePosixPath
from hosts import HC,worker
from paths import windows,normalize,relative_name
from scan import extract,scan
import desktop
from downloads import save_one

def collect(terminal,files=None):
    info=json.loads(subprocess.check_output([HC,'get',terminal,'--json'],timeout=5))
    screen=json.loads(subprocess.check_output([HC,'read',terminal,'--json'],timeout=5))['text']
    host=terminal.split('/')[0] if '/' in terminal else ''
    cwd=info.get('cwd') or ''
    foreground=info.get('foreground') or {}
    request={'pid':foreground.get('pid') or 0,'args':foreground.get('argv') or info.get('argv') or []}
    if files:
        if len(files)>5 or any(not f.lower().endswith(('.json','.jsonl','.ndjson')) for f in files):
            raise ValueError('Choose JSON or JSONL')
        request['files']=files
    try:
        data=worker(host,'scan',json.dumps(request)) if host else scan(request)
    except (ValueError,OSError,subprocess.SubprocessError,KeyError,TypeError):
        if files: raise
        data={'links':[],'home':str(Path.home()) if not host else '', 'providers':[]}
    found={}
    for ts,title,raw in data['links']+[('screen',label,url) for label,url in extract(screen)]:
        try: url=normalize(raw,cwd,data['home'])
        except ValueError: continue
        if '…' in url or len(url)>4096: continue
        web=url.startswith(('http://','https://'))
        if not host and not web and not Path(url).exists() and not re.search(r'(:\d+|#L\d+)$',url): continue
        visible=ts=='screen' or (len(title)>6 and title in screen) or raw in screen
        if url not in found:
            found[url]=dict(title=title or url,url=url,visible=visible)
        elif visible: found[url]['visible']=True
    items=sorted(found.values(),key=lambda x:(not x['visible'],not x['title'].startswith(('Otwórz','Open '))))
    return dict(host=host,cwd=cwd,items=items[:120],providers=data['providers'],warning=not data['providers'])

def fetch(host,path):
    data=worker(host,'pack',path)
    folder=desktop.cache()
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    target=Path(tempfile.mkdtemp(dir=folder))
    remaining=25_000_000
    try:
        if len(data)>600: raise ValueError('600 files max')
        for name,raw in data:
            dest=target/relative_name(name)
            content=base64.b64decode(raw,validate=True)
            remaining-=len(content)
            if remaining<0: raise ValueError('25 MB max')
            dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open('xb') as f: f.write(content)
        filename=(PureWindowsPath if windows(path) else PurePosixPath)(path).name
        if not (target/filename).is_file(): raise ValueError('Missing target')
        return target/filename
    except Exception:
        shutil.rmtree(target)
        raise

def open_item(action,host,cwd,url):
    if action=='tunnel':
        from tunnel import start
        return start(host,url)
    if not (url.startswith(('file:','https:','http:')) or (not host and Path(url).exists())):
        url=re.sub(r'(:\d+(:\d+)?|#L\d+(-L?\d+)?)$','',url)
    if host and url.startswith(('~/','~\\')):
        home=worker(host,'scan','{"pid":0}')['home']
    else: home=str(Path.home())
    raw=normalize(url,cwd,home)
    if raw.startswith(('https://','http://')): return desktop.browser(raw)
    path=fetch(host,raw) if host else Path(raw)
    if action=='save': print(path)
    else: desktop.launch(path,action)

if __name__=='__main__':
    try:
        if sys.argv[1]=='list': print(json.dumps(collect(sys.argv[2],sys.argv[3:])))
        elif sys.argv[1]=='download': print(json.dumps(save_one(*sys.argv[2:])))
        else: open_item(*sys.argv[1:])
    except ValueError as e: sys.exit(str(e))
    except (OSError,subprocess.SubprocessError,KeyError,TypeError):
        sys.exit('File or session unavailable / check Python, hc and permissions')
