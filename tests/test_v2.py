import os,sys,unittest,json,tempfile,base64,subprocess
from pathlib import Path,PureWindowsPath,PurePosixPath
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'mods'/'open-local'))
import paths,scan,hosts,local,desktop,preview
from providers import decode

class Port(unittest.TestCase):
    def test_providers(self):
        for name,obj in [
            ('Claude Code',{'message':{'role':'assistant','content':[{'type':'text','text':'Hi'}]}}),
            ('Antigravity',{'source':'MODEL','type':'PLANNER_RESPONSE','content':'Hi'}),
            ('Gemini CLI',{'messages':[{'type':'gemini','content':[{'text':'Hi'}]}]}),
            ('OpenCode',{'messages':[{'info':{'role':'assistant'},'parts':[{'type':'text','text':'Hi'}]}]}),
            ('Codex',{'payload':{'role':'assistant','content':[{'type':'output_text','text':'Hi'}]}})]:
            self.assertEqual(list(decode(obj)),[(name,'','Hi')])
        self.assertFalse(list(decode([{'role':'user','content':'private'},{'source':'MODEL','type':'GENERIC','content':'private'},{'role':'assistant','content':[{'type':'thinking','text':'private'}]}])))

    def test_windows(self):
        self.assertEqual(paths.normalize('file:///C:/Users/Test%20Name/plik.html'),r'C:\Users\Test Name\plik.html')
        self.assertEqual(paths.normalize('./x.png',r'D:\My Project'),r'D:\My Project\x.png')
        self.assertEqual(paths.normalize('file:///home/a%20b'),'/home/a b')
        self.assertEqual(paths.normalize('~/x',home='C:\\Users\\Me'),r'C:\Users\Me\x')
        for raw in ('file://server/path','file:////server/path',r'\\server\x','file:///tmp/%00'):
            with self.assertRaises(ValueError):paths.normalize(raw)
        self.assertEqual(next(scan.extract(r'[Mock](C:\My Project\index.html)'))[1],r'C:\My Project\index.html')

    def test_dispatch(self):
        win=PureWindowsPath('D:/demo/example.pdf')
        self.assertEqual(desktop.win(win,True,False),['explorer.exe','/select,',str(win)])
        self.assertIsNone(desktop.win(win,False,False))
        p=PurePosixPath('/tmp/demo/a b.html')
        self.assertEqual(desktop.linux(p,True,False),['xdg-open','/tmp/demo'])
        self.assertEqual(desktop.linux(p,False,False),['xdg-open',str(p)])
        with patch.object(desktop.os,'startfile',create=True) as launch,patch.object(desktop.sys,'platform','win32'):
            desktop.browser('https://example.org')
            launch.assert_called_once_with('https://example.org')

    def test_remote(self):
        with tempfile.TemporaryDirectory() as tmp,patch('desktop.cache',return_value=Path(tmp)):
            for name in ['../bad','/tmp/x','C:/x','./x','a\\..\\x','CON.txt']:
                with self.assertRaises(ValueError): paths.relative_name(name)
            with patch('local.worker',return_value=[['x.html','YWJj'],['media/img.png','YWJj']]):
                p=local.fetch('test',r'C:\Example\x.html')
                self.assertEqual(p.read_bytes(),b'abc')
                self.assertEqual((p.parent/'media/img.png').read_bytes(),b'abc')

    def test_worker(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/'demo.jsonl'
            f.write_text('broken\n'+json.dumps({'source':'MODEL','type':'PLANNER_RESPONSE','content':'[Example](/tmp/test.md)'})+'\n')
            result=hosts.worker('','scan',json.dumps({'files':[str(f)]}))
            self.assertEqual(result['providers'],['Antigravity'])
            self.assertEqual(result['links'][0][2],'/tmp/test.md')
            self.assertFalse(scan.scan({'pid':0})['links'])

    def test_attached(self):
        if os.name=='nt': self.skipTest('Needs optional psutil')
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,CODEX_HOME=tmp):
            folder=Path(tmp).resolve()/'sessions'
            folder.mkdir()
            path=folder/'rollout-local.jsonl'
            with path.open('w') as stream:
                stream.write(json.dumps({'payload':{'role':'assistant','content':'[Test](https://example.org)'}})+'\n')
                stream.flush()
                self.assertEqual(scan.scan({'pid':os.getpid()})['providers'],['Codex'])

    def test_preview(self):
        with tempfile.TemporaryDirectory() as tmp,patch('preview.CACHE',Path(tmp)/'data/open-local/thumbs'):
            path=Path(tmp)/'test.png'
            path.write_bytes(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII='))
            self.assertTrue((Path(tmp)/preview.thumbnail(path,False)['path']).exists())
            md=Path(tmp)/'sample.md'
            md.write_text('hello')
            self.assertEqual(preview.thumbnail(md,False)['text'],'hello')
if __name__=='__main__': unittest.main()
