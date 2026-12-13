"""One private download folder per click. Never resolve a URL through the network."""
import base64, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path, PureWindowsPath, PurePosixPath
from hosts import worker
from paths import normalize, relative_name, windows


def downloads():
    if sys.platform == 'win32':
        import winreg
        key = r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders'
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as handle:
                value = winreg.QueryValueEx(handle, '{374DE290-123F-4565-9164-39C4925E467B}')[0]
                return Path(os.path.expandvars(value))
        except OSError:
            pass
    if sys.platform == 'linux' and shutil.which('xdg-user-dir'):
        path = subprocess.check_output(['xdg-user-dir','DOWNLOAD'], text=True, timeout=4).strip()
        if Path(path).is_absolute() and Path(path) != Path.home():
            return Path(path)
    return Path.home()/'Downloads'


def destination(folder, name):
    name = relative_name(name)
    if '/' in name: raise ValueError('File name required')
    p = Path(name)
    for i in range(1,10001):
        candidate = folder/(name if i==1 else f'{p.stem} ({i}){p.suffix}')
        try:
            return candidate.open('xb')
        except FileExistsError:
            continue
    raise FileExistsError(name)


def save_one(host, raw, batch='', root=None):
    if re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:',raw) and not windows(raw) and not raw.startswith('file:///'):
        return {'state':'skipped'}
    source = normalize(raw)
    if host:
        name = (PureWindowsPath if windows(source) else PurePosixPath)(source).name
        payload = worker(host,'single',source)
        if payload is None: return {'state':'skipped'}
        content = base64.b64decode(payload,validate=True)
        if len(content)>25_000_000: raise ValueError('Remote file exceeds 25 MB')
    else:
        path = Path(source)
        if path.is_symlink() or path.is_dir(): return {'state':'skipped'}
        if not path.is_file(): raise FileNotFoundError(path)
        name = path.name
    base = root if root is not None else downloads()
    base.mkdir(exist_ok=True,parents=True)
    if batch:
        if not re.fullmatch(r'Open Local - [a-z0-9_]{8}',batch): raise ValueError('Invalid batch')
        folder=base/batch
        if folder.is_symlink() or not folder.is_dir(): raise ValueError('Invalid folder')
    else:
        folder=Path(tempfile.mkdtemp(prefix='Open Local - ',dir=base))
    try:
        stream=destination(folder,name)
        try:
            with stream:
                if host: stream.write(content)
                else:
                    with path.open('rb') as src: shutil.copyfileobj(src,stream,1024*1024)
        except Exception:
            Path(stream.name).unlink(missing_ok=True)
            raise
    except Exception:
        if not batch and not any(folder.iterdir()): folder.rmdir()
        raise
    return {'state':'saved','batch':folder.name,'folder':str(folder)}
