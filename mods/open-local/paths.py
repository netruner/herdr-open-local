"""Remote paths use their owner's grammar even when this computer is different."""
import re
from pathlib import PurePosixPath,PureWindowsPath
from urllib.parse import unquote,urlsplit

def windows(value):
    return bool(re.match(r'^[A-Za-z]:[\\/]',value))

def normalize(raw,cwd='',home=''):
    if not raw or any(ord(c)<32 for c in raw): raise ValueError('Invalid path')
    if raw.startswith(('https://','http://')):
        if not urlsplit(raw).hostname: raise ValueError('Invalid URL')
        return raw
    if raw.startswith('file:'):
        uri=urlsplit(raw)
        if uri.netloc not in ('','localhost'): raise ValueError('Non-local file URL')
        raw=unquote(uri.path)
        if raw.startswith('/') and windows(raw[1:]): raw=raw[1:]
    if raw.startswith(('//','\\\\')) or any(ord(c)<32 for c in raw): raise ValueError('Invalid path')
    if raw.startswith(('~/','~\\')):
        if not home: raise ValueError('Unknown home')
        raw=home+'/'+raw[2:]
    cls=PureWindowsPath if windows(raw) or (windows(cwd) and not raw.startswith('/')) else PurePosixPath
    path=cls(raw)
    if not path.is_absolute(): path=cls(cwd)/path
    if not path.is_absolute() or str(path).startswith('\\\\'): raise ValueError('Absolute path required')
    if cls is PureWindowsPath and any(':' in part for part in path.parts[1:]): raise ValueError('Invalid volume')
    return str(path)

def relative_name(name):
    if not name or '\\' in name or ':' in name or any(x in ('','..','.') for x in name.split('/')):
        raise ValueError('Invalid archive path')
    if any(re.match(r'(?i)^(con|prn|aux|nul|com\d|lpt\d)(\.|$)',x) or x.endswith((' ','.')) for x in name.split('/')):
        raise ValueError('Reserved filename')
    return name
