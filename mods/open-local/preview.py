"""Generate bounded PNGs for Open Local. Remote runs return only thumbnail bytes."""
import base64, hashlib, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
from urllib.parse import unquote, urlsplit

RASTER={'.png','.jpg','.jpeg','.gif','.webp','.avif','.heic','.tiff','.bmp'}
TEXT=set('.md .markdown .txt .json .csv .ts .tsx .js .jsx .cjs .mjs .py .rs .go .cs .css .sql .swift .yaml .yml .toml .sh .xml .vue .java .cpp .h'.split())
HTML={'.html','.htm'}
CACHE=(Path(__file__).resolve().parents[2] if __name__=='__main__' and len(sys.argv)>2 else Path.home()/'.config/herdr-app')/'data/open-local/thumbs'

def run(*args):
    return subprocess.check_output(args,stderr=subprocess.DEVNULL,timeout=12)

def source(p,remote):
    if p.suffix.lower()=='.pdf': return p,'PDF · 1'
    if p.suffix.lower() in RASTER:
        return p,'Obraz'
    if p.suffix.lower() not in HTML or p.stat().st_size>4000000:
        raise ValueError()
    doc=p.read_text(errors='replace')
    body=re.split('<body[^>]*>',doc,flags=re.I)[-1]
    empty=not re.sub('<[^>]*>','',re.sub(r'<(script|style)\b.*?</\1>','',body,flags=re.I|re.S)).strip()
    if empty or remote:
        base=p.parent.parent
        dirs=[p.parent/'qa',base/'qa']
        if p.parent.name in ('site','public','dist'):
            dirs.extend(d/'qa' for d in base.iterdir() if re.fullmatch(r'r\d+',d.name))
        shots=[d/(p.stem+suffix) for d in dirs for suffix in ('1440.png','.png','-desktop.png')]
        matches=[f for f in shots if f.is_file() and f.resolve()==f]
        if matches: return max(matches,key=lambda f:f.stat().st_mtime),'Zapisany zrzut'
        if empty: raise ValueError()
    return p,'HTML bez skryptów'

def allowed(path):
    roots=['Documents/Codex','Projects','projects','work']
    roots.extend(os.getenv('OPEN_LOCAL_PREVIEW_ROOTS','').split(os.pathsep))
    return any((Path.home()/root).resolve() in path.parents for root in roots if root)

def thumbnail(p,remote):
    if not p.is_file() or p.is_symlink(): raise ValueError()
    p=p.resolve()
    if remote and not allowed(p):
        raise ValueError()
    if p.suffix.lower() in TEXT:
        if any(part.startswith('.') for part in p.parts): return {}
        with p.open('rb') as stream: raw=stream.read(10000)
        if b'\0' in raw: return {}
        return dict(text=raw.decode('utf-8','replace')[:6000],label=p.suffix[1:].upper())
    src,label=source(p,remote)
    if remote and src!=p and not allowed(src): return {}
    if remote and src.suffix.lower() in HTML:
        return dict(html=base64.b64encode(src.read_bytes()).decode())
    stat=src.stat()
    if stat.st_size>32000000: raise ValueError()
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/'thumb.png'
        if not remote:
            CACHE.mkdir(parents=True,exist_ok=True,mode=0o700)
            stamp=(str(src),stat.st_mtime_ns,int(time.time()/120) if src==p and p.suffix.lower() in HTML else 0)
            dest=CACHE/(hashlib.sha256(repr(stamp).encode()).hexdigest()+'.png')
            if dest.exists(): return dict(path=dest.relative_to(CACHE.parents[2]).as_posix(),label=label)
        if src.suffix.lower() in HTML:
            run('node',Path(__file__).with_name('render.cjs'),src,target)
        elif sys.platform!='darwin':
            if src.suffix.lower()=='.pdf':
                try:
                    run('pdftoppm','-singlefile','-f','1','-scale-to','960','-png',src,target.with_suffix(''))
                except FileNotFoundError:
                    import pypdfium2 as pdfium
                    pdf=pdfium.PdfDocument(str(src))
                    page=pdf[0]
                    page.render(scale=960/max(page.get_size())).to_pil().save(target)
            else:
                try:
                    from PIL import Image,ImageOps
                    with Image.open(src) as img:
                        if img.width*img.height>40000000: return {}
                        img.thumbnail((960,960))
                        ImageOps.exif_transpose(img).convert('RGBA').save(target)
                except ImportError:
                    if src.suffix.lower()!='.png' or stat.st_size>4000000: return {}
                    target.write_bytes(src.read_bytes())
        else:
            run('/usr/bin/sips','-s','format','png','-Z','960',src,'--out',target)
        if remote: return dict(png=base64.b64encode(target.read_bytes()).decode(),label=label)
        with tempfile.NamedTemporaryFile(dir=CACHE,delete=False) as out:
            out.write(target.read_bytes())
        os.replace(out.name,dest)
        return dict(path=dest.relative_to(CACHE.parents[2]).as_posix(),label=label)

def preview(host,cwd,url):
    if CACHE.is_dir():
        for old in CACHE.glob('*.png'):
            try:
                if old.stat().st_mtime<time.time()-86400: old.unlink(missing_ok=True)
            except FileNotFoundError: pass
    if url.startswith(('http:','https:')): return {}
    from paths import normalize,windows
    from hosts import worker
    from pathlib import PureWindowsPath
    try: raw=normalize(url,cwd,str(Path.home()))
    except ValueError: return {}
    p=PureWindowsPath(raw) if windows(raw) else Path(raw)
    if p.suffix.lower() not in HTML|RASTER|TEXT|{'.pdf'}: return {}
    if not host: return thumbnail(Path(raw),False)
    data=worker(host,'preview',raw)
    if not data: return {}
    if 'text' in data: return dict(text=str(data['text'])[:6000],label=p.suffix[1:].upper())
    if 'html' in data:
        raw=base64.b64decode(data['html'],validate=True)
        if len(raw)>4000000: return {}
        with tempfile.TemporaryDirectory() as tmp:
            page=Path(tmp)/'index.html'
            page.write_bytes(raw)
            result=thumbnail(page,False)
            result['label']='HTML bez zasobów zewnętrznych'
            return result
    png=base64.b64decode(data['png'],validate=True)
    if len(png)>5000000 or not png.startswith(b'\x89PNG'): return {}
    CACHE.mkdir(parents=True,exist_ok=True,mode=0o700)
    dest=CACHE/(hashlib.sha256(png).hexdigest()+'.png')
    dest.write_bytes(png)
    return dict(path=dest.relative_to(CACHE.parents[2]).as_posix(),label=data['label'])

if __name__=='__main__':
    try: print(json.dumps(thumbnail(Path(sys.argv[1]),True) if len(sys.argv)==2 else preview(*sys.argv[1:])))
    except (ValueError,OSError,ImportError,KeyError,subprocess.SubprocessError): print('{}')
