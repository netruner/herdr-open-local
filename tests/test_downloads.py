import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'mods'/'open-local')]
import downloads,hosts,install

class DownloadTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()
        self.out=self.root/'Downloads'
        self.page=self.root/'próba 1.html'
        self.page.write_text('test',encoding='utf8')
        (self.root/'other.js').write_text('not requested')
    def test_skip(self):
        for raw in ('https://example.org/image.png','http://localhost:1234','ftp://example.org/test','file://other/item',str(self.root)):
            with patch('downloads.worker',side_effect=AssertionError):
                self.assertEqual(downloads.save_one('',raw,root=self.out)['state'],'skipped')
        self.assertFalse(self.out.exists())
    def test_collision(self):
        info=downloads.save_one('',str(self.page),root=self.out)
        folder=Path(info['folder'])
        self.assertEqual([x.name for x in folder.iterdir()],[self.page.name])
        with patch('downloads.worker',return_value='bmV3'):
            downloads.save_one('remote',str(self.page),info['batch'],root=self.out)
        self.assertEqual((folder/self.page.name).read_text(),'test')
        self.assertEqual((folder/'próba 1 (2).html').read_text(),'new')
        self.assertNotEqual(info['batch'],downloads.save_one('',str(self.page),root=self.out)['batch'])
        with self.assertRaises(ValueError):downloads.save_one('',str(self.page),'../other',self.out)
    def test_single_worker(self):
        self.assertEqual(hosts.worker('','single',self.page),'dGVzdA==')
        self.assertIsNone(hosts.worker('','single',self.root))
    def test_new_install(self):
        directory=self.root/'new'
        self.assertEqual(install.migrate_stars(directory),{directory/'favorites.json':b'[]'})
        self.assertFalse(directory.exists())

    def test_migration(self):
        item={'url':'/home/demo/a.txt','title':'Example'}
        data={'mac:local:saved':json.dumps([item]),'mac:host2:saved':json.dumps([item])}
        (self.root/'store-1.json').write_text(json.dumps(data))
        target=self.root/'favorites.json'
        migrated=install.migrate_stars(self.root)[target]
        self.assertEqual({x['host'] for x in json.loads(migrated)},{'','host2'})
        target.write_text('[]')
        self.assertEqual(install.migrate_stars(self.root),{})
if __name__=='__main__':unittest.main()
