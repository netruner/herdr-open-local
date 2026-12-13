"""Native launch adapters. Only passive document types are opened by association."""
import os,sys,subprocess,shutil
from pathlib import Path

DOCUMENTS=set('.html .htm .png .webp .jpeg .jpg .pdf .gif .txt .md .csv .json .mov .mp4 .avif .bmp .tiff .heic'.split())

def mac(path,reveal,quick):
    if reveal: return ['/usr/bin/open','-R',str(path)]
    if quick: return ['/usr/bin/qlmanage','-p',str(path)]
    if path.suffix.lower() in ('.html','.htm'):
        script='ObjC.import("AppKit"); $.NSWorkspace.sharedWorkspace.URLForApplicationToOpenURL($.NSURL.URLWithString("https://example.com")).path.js'
        browser=subprocess.check_output(['/usr/bin/osascript','-l','JavaScript','-e',script],timeout=5).decode().strip()
        if browser: return ['/usr/bin/open','-a',browser,str(path)]
    return ['/usr/bin/open',str(path)]

def linux(path,reveal,quick):
    if quick and shutil.which('gnome-sushi'): return ['gnome-sushi',str(path)]
    return ['xdg-open',str(path.parent if reveal or quick else path)]

def win(path,reveal,quick):
    if reveal or quick: return ['explorer.exe','/select,',str(path)]
    return None

def browser(url):
    if sys.platform=='win32': os.startfile(url)
    else: subprocess.run(['open' if sys.platform=='darwin' else 'xdg-open',url],check=True,timeout=12)

def launch(path,action):
    if not path.exists(): raise ValueError('File not found')
    quick=action=='quick'
    reveal=action=='finder' or (not quick and not path.is_dir() and path.suffix.lower() not in DOCUMENTS)
    if path.is_dir() and path.suffix.lower() in ('.app','.bundle','.workflow'): reveal=True
    adapter={'darwin':mac,'win32':win,'linux':linux}[sys.platform]
    cmd=adapter(path,reveal,quick)
    if cmd is None:
        os.startfile(str(path))
    elif quick or sys.platform=='win32':
        subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                         start_new_session=os.name!='nt')
    else:
        subprocess.run(cmd,check=True,timeout=12)

def cache():
    if sys.platform=='win32': return Path(os.getenv('LOCALAPPDATA',Path.home()/'AppData/Local'))/'Herdr-Open-Local'
    if sys.platform=='darwin': return Path.home()/'Library/Caches/Herdr-Open-Local'
    return Path(os.getenv('XDG_CACHE_HOME',Path.home()/'.cache'))/'herdr-open-local'
