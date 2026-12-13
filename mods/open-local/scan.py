import os, json, re, sys, shutil, subprocess
from pathlib import Path
if 'decode' not in globals():
    from providers import decode

LIMIT=16_000_000

def attached(pid):
    if pid<=0: return
    if os.name=='nt':
        try:
            import psutil
            try:
                for f in psutil.Process(pid).open_files(): yield Path(f.path)
            except psutil.Error: return
        except (ImportError,OSError): return
        return
    proc=Path('/proc',str(pid),'fd')
    if proc.is_dir():
        for f in proc.glob('*'):
            try: yield f.resolve()
            except OSError: pass
        return
    lsof=shutil.which('lsof') or '/usr/sbin/lsof'
    if Path(lsof).exists():
        rows=subprocess.run([lsof,'-nP','-p',str(pid),'-Fn'],capture_output=True,text=True,errors='replace',timeout=6).stdout
        for row in rows.splitlines():
            if row.startswith('n/') and row.endswith(('.json','.jsonl')): yield Path(row[1:])

def transcripts(pid,argv=()):
    home=Path.home()
    codex=Path(os.getenv('CODEX_HOME',home/'.codex')).resolve()/'sessions'
    claude=Path(os.getenv('CLAUDE_CONFIG_DIR',home/'.claude')).resolve()
    projects=claude/'projects'
    gem=home/'.gemini'
    brains=[(gem/f/'brain').resolve() for f in ('antigravity-cli','antigravity')]
    paths=set()
    try:
        paths.update(f.resolve() for f in attached(pid) if f.suffix in ('.json','.jsonl'))
    except (OSError,subprocess.TimeoutExpired): pass
    ids=[]
    try:
        meta=json.loads((claude/'sessions'/f'{pid}.json').read_text(encoding='utf8'))
        ids.append(meta.get('sessionId',''))
    except (OSError,ValueError,AttributeError): pass
    for index,arg in enumerate(argv):
        if not isinstance(arg,str): continue
        key,sep,val=arg.partition('=')
        if key not in ('--conversation','--session-id','--resume','resume','-r'): continue
        sid=val if sep else next(iter(argv[index+1:]),'')
        if not isinstance(sid,str) or not re.fullmatch('[a-zA-Z0-9-]{8,80}',sid): continue
        if key=='--conversation':
            for b in brains: paths.add(b/sid/'.system_generated/logs/transcript.jsonl')
        else:
            ids.append(sid)
            paths.update(codex.glob('*/*/*/rollout-*-'+sid+'.jsonl'))
            chat_root=gem/'tmp'
            paths.update(chat_root.glob('*/chats/'+sid+'.jsonl'))
            matches=list(chat_root.glob('*/chats/session-*-'+sid[:8]+'.json*'))
            if len(matches)==1:
                with matches[0].open('rb') as stream:
                    if sid.encode() in stream.read(4096): paths.add(matches[0])
    for sid in ids:
        if isinstance(sid,str) and re.fullmatch('[a-zA-Z0-9-]{8,80}',sid):
            paths.update(projects.glob('*/'+sid+'.jsonl'))
    for f in sorted(paths):
        if not f.is_file() or f.is_symlink(): continue
        f=f.resolve()
        if (codex in f.parents and f.name.startswith('rollout-') or projects in f.parents
            or ((gem/'tmp').resolve() in f.parents and f.parent.name=='chats')
            or (f.name=='transcript.jsonl' and any(b in f.parents for b in brains))):
            yield f

def read_entries(file):
    if file.suffix.lower()=='.json':
        if file.stat().st_size>LIMIT: raise ValueError('JSON > 16 MB')
        yield json.loads(file.read_text(encoding='utf-8-sig'))
        return
    with file.open('rb') as stream:
        stream.seek(max(0,file.stat().st_size-LIMIT))
        for line in stream:
            try: yield json.loads(line)
            except (ValueError,UnicodeError): continue

def messages(file):
    for doc in read_entries(file):
        for _,ts,text in decode(doc): yield ts,text

def extract(text):
    for match in re.finditer(r'\[([^\]\n]{1,250})\]\((<[^>\n]+>|(?:[^()\n]|\([^()\n]*\)){1,2048})\)',text):
        title,url=match.groups()
        url=url.strip('<>')
        if re.match(r'^(?:/|~/|\./|[A-Za-z]:[\\/]|file://|https?://)',url):
            yield title.strip('*'+chr(96)),url
    for match in re.finditer(r'(?<!\S)(?:https?://|file:///|~/|\./|[A-Za-z]:[\\/]|/(?:Users|Volumes|home|tmp|private|opt|var|mnt|srv)/)[^\s<>│"’]+',text):
        url=match.group().rstrip(".,;:)]}'"+chr(96))
        if '…' not in url and len(url)<2048:
            yield re.split(r'[\\/]',url)[-1] or url,url

def scan(request):
    files=request.get('files')
    paths=[Path(f) for f in files] if files else transcripts(request['pid'],request.get('args',[]))
    providers=set()
    links=[]
    for f in paths:
        if f.suffix.lower() not in ('.json','.jsonl','.ndjson') or not f.is_file(): continue
        for doc in read_entries(f):
            for name,ts,text in decode(doc):
                providers.add(name)
                for title,url in extract(text):
                    links.append((ts,title,url))
        links=links[-500:]
    return dict(home=str(Path.home()),system=sys.platform,providers=sorted(providers),links=list(reversed(links[-350:])))

if __name__=='__main__': print(json.dumps(scan(json.loads(sys.argv[1]))))
