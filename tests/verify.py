import os,sys,json,subprocess,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).parent.parent/'mods'/'open-local'))
import desktop,local,scan,tunnel,hosts,preview
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp).resolve()
    with patch.dict(os.environ,CLAUDE_CONFIG_DIR=tmp):
        (root/'sessions').mkdir()
        (root/'sessions/99999999.json').write_text('{"sessionId":"abc12345"}')
        f=root/'projects'/'test'/'abc12345.jsonl'
        f.parent.mkdir(parents=True)
        f.write_text(json.dumps({'message':{'role':'assistant','content':[{'type':'text','text':'[Open](/tmp/one (1).html)'}]}})+'\n'+json.dumps({'message':{'role':'user','content':'[Secret](/private/test)'}}))
        assert list(scan.transcripts(99999999))==[f]
        assert [x for _,txt in scan.messages(f) for x in scan.extract(txt)]==[('Open','/tmp/one (1).html')]
    page=root/'index.html';page.write_text('<html><body>ok</body></html>')
    (root/'style.css').write_text('body{}')
    if os.name!='nt': (root/'ignore.png').symlink_to(root/'style.css')
    (root/'.hidden').mkdir()
    (root/'.hidden'/'private.js').write_text('abc')
    assert set(dict(hosts.worker('','pack',page)))=={'style.css','index.html'}
    with patch('desktop.sys.platform','darwin'), patch('desktop.subprocess.run') as out:
        local.open_item('finder','','',str(page))
        assert out.call_args.args[0]==['/usr/bin/open','-R',str(page)]
    with patch('desktop.sys.platform','darwin'), patch('desktop.subprocess.Popen') as popen:
        local.open_item('quick','','',str(page))
        assert popen.call_args.args[0]==['/usr/bin/qlmanage','-p',str(page)]
    for url in ['https://example.org:443','http://localhost.foo:9000','http://localhost:65536','http://evil@localhost:3000']:
        try: tunnel.endpoint(url)
        except ValueError: pass
        else: raise AssertionError(url)
    assert tunnel.endpoint('http://localhost:1234/x?param=1').port==1234
    assert preview.preview('','','https://example.com/image.jpg')=={}
    assert preview.preview('','','file://notlocal/test.html')=={}
    assert preview.preview('','','/tmp/example.zip')=={}
    for host in ['-x','bad host','bad/terminal']:
        try:hosts.machine(host)
        except ValueError:pass
        else:raise AssertionError(host)
print('Python PASS')
