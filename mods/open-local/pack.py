from pathlib import Path
import base64,json,sys,os
p=Path(sys.argv[1])
if p.is_dir(): sys.exit('Remote folder - select a file inside')
if not p.is_absolute() or p.is_symlink() or not p.is_file(): sys.exit(2)
root=p.parent
files=[p]
if p.suffix.lower() in ('.html','.htm'):
    for path,dirs,names in os.walk(root):
        dirs[:]=[d for d in dirs if not d.startswith('.') and d not in ('node_modules','vendor','venv') and not (Path(path)/d).is_symlink()]
        for n in names:
            q=Path(path)/n
            if n.startswith('.') or q==p or q.is_symlink() or not q.is_file(): continue
            if q.suffix.lower() in '.html .htm .css .js .mjs .svg .webp .jpg .jpeg .png .avif .ico .gif .woff .woff2 .ttf'.split(): files.append(q)
        if len(files)>600: sys.exit(3)
if sum(q.stat().st_size for q in files)>25000000: sys.exit(3)
print(json.dumps([(q.relative_to(root).as_posix(),base64.b64encode(q.read_bytes()).decode()) for q in files]))
