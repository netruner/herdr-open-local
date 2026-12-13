"""Local installer. Default is a read-only plan. No network or service restart."""
import argparse,datetime,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path

ROOT=Path(__file__).parent.resolve()
APP=Path(os.environ.get("HERDR_APP_HOME",Path.home()/'.config/herdr-app')).resolve()
MOD=APP/'mods/open-local'
MENU=APP/'mods/open-local-menu'
CLI=shutil.which("herdr-app") or str(Path.home()/'.local/bin/herdr-app')
FILES={'.js','.py','.cjs'}
def source(directory):
    return [p for p in directory.iterdir() if p.suffix in FILES or p.name=='mod.json']

def personal_menu():
    """Adapt the user's installed menu. Never ship a copy of upstream sources."""
    stock=(APP/'mods/menu/main.js').read_text(encoding='utf8')
    point='        ...(inTab\n'
    branch='    if (it[1] === "worktree")'
    if stock.count(point)!=1 or stock.count(branch)!=1:
        raise SystemExit('Unknown menu schema. Install without --menu.')
    code=stock.replace(point,'        ["Open Local", "open-local", { terminal: tg.terminal }],\n'+point)
    return code.replace(branch,'    if (it[1] === "open-local") return openOverlay({mod:"open-local",kind:"dialog",width:1100,height:0.80,props:it[2]});\n'+branch)

def write(path,content):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as temp:
        temp.write(content)
    os.replace(temp.name,path)

def migrate_stars(directory):
    target=directory/'favorites.json'
    if target.exists(): return {}
    stars={}
    for store in sorted(directory.glob('store-*.json'),key=lambda p:p.stat().st_mtime,reverse=True):
        values=json.loads(store.read_bytes())
        for key,value in values.items():
            if not key.endswith(':saved') or key.count(':')!=2: continue
            host=key.split(':')[1]
            if host=='local': host=''
            for entry in json.loads(value):
                url=entry['url']
                stars.setdefault((host,url),dict(title=entry['title'],url=url,host=host))
    return {target:json.dumps(list(stars.values())).encode()}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--menu',action='store_true')
    parser.add_argument('--shortcut',action='store_true')
    args=parser.parse_args()
    state=json.loads(subprocess.check_output([CLI,'status']))
    layout=APP/'layouts'/(state['layout']+'.json')
    keys=APP/'keys.json'
    obj=json.loads(layout.read_bytes())
    if not obj.get('cloned_from'): raise SystemExit('Clone the active layout in Herdr first.')
    writes={MOD/p.name:p.read_bytes() for p in source(ROOT/'mods'/'open-local')}
    writes.update(migrate_stars(APP/'data/open-local'))
    chain=obj.setdefault('link_handlers',[])
    if 'open-local' not in chain: chain.append('open-local')
    if args.menu:
        if obj.get('terminal_menu') not in (None,'open-local-menu'): raise SystemExit('Existing custom menu. Install without --menu.')
        if not MENU.exists():
            writes[MENU/'main.js']=personal_menu().encode()
            writes[MENU/'mod.json']=b'{"place":"none","overlay":{"width":280,"height":273}}'
        obj['terminal_menu']='open-local-menu'
    if args.shortcut:
        mapping=json.loads(keys.read_bytes())
        key='cmd-shift-o' if sys.platform=='darwin' else 'ctrl-shift-o'
        command='mod.open:open-local'
        if any(isinstance(v,dict) and key in v and v[key]!=command for v in mapping.values()):
            raise SystemExit('Shortcut in use. Install without --shortcut.')
        mapping.setdefault('global',{})[key]=command
        if mapping!=json.loads(keys.read_bytes()):
            writes[keys]=(json.dumps(mapping,indent=2,ensure_ascii=False)+'\n').encode()
    if obj!=json.loads(layout.read_bytes()):
        writes[layout]=(json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode()
    writes={p:d for p,d in writes.items() if not p.exists() or p.read_bytes()!=d}
    print('Layout',state['layout'],'changed files',len(writes))
    for p in writes: print(p.relative_to(APP))
    if not args.apply or not writes: return
    if state.get('errors'): raise SystemExit('Resolve existing Herdr errors first')
    backup=APP/'backups'/datetime.datetime.now().strftime('open-local-v2-%Y%m%d-%H%M%S')
    backup.mkdir(parents=True,mode=0o700)
    print('Backup',backup)
    for path in (MOD,MENU,keys,layout):
        if path.is_dir(): shutil.copytree(path,backup/path.name)
        elif path.is_file(): shutil.copy2(path,backup/path.name)
    before={p:p.read_bytes() if p.exists() else None for p in writes}
    try:
        for path,content in writes.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            write(path,content)
        for directory in ([MOD,MENU] if args.menu else [MOD]):
            subprocess.run([CLI,'check',str(directory)],check=True)
        if json.loads(subprocess.check_output([CLI,'status'])).get('errors'):
            raise RuntimeError('Herdr reported errors')
    except BaseException:
        for p,content in before.items():
            if content is None: p.unlink(missing_ok=True)
            else: write(p,content)
        raise
if __name__=='__main__': main()
