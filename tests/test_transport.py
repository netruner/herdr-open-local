"""Exercise real worker payloads behind a simulated hc stdout limit."""
import base64, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'mods'/'open-local'))
import hosts, local


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.calls = 0
        self.run = subprocess.run

    def limited_hc(self, cmd, **kwargs):
        self.calls += 1
        # hc runs the supplied Python program remotely, then caps stdout at 8 MiB.
        result = self.run([sys.executable, *cmd[cmd.index('-B'):]], **kwargs)
        return subprocess.CompletedProcess(cmd, result.returncode,
                                           result.stdout[:8*1024*1024], result.stderr)

    def remote(self):
        return patch('hosts.command', return_value=['hc', 'exec', '--on', 'test'])

    def test_large_single_and_html_bundle(self):
        page = self.root/'próba (1).html'
        content = b'<!doctype html>' + os.urandom(7*1024*1024)
        page.write_bytes(content)
        (self.root/'assets').mkdir()
        (self.root/'assets'/'image.png').write_bytes(b'asset')
        (self.root/'ignored.mp4').write_bytes(b'not an HTML asset')
        with self.remote(), patch('hosts.subprocess.run', side_effect=self.limited_hc):
            data = hosts.worker('test', 'single', page)
            self.assertEqual(base64.b64decode(data), content)
            self.assertGreater(self.calls, 1)
            with patch('desktop.cache', return_value=self.root/'cache'):
                path = local.fetch('test', str(page))
            self.assertEqual(path.read_bytes(), content)
            self.assertEqual((path.parent/'assets/image.png').read_bytes(), b'asset')
            self.assertFalse((path.parent/'ignored.mp4').exists())

    def test_local_worker_remains_direct(self):
        page = self.root/'small.txt'
        page.write_bytes(b'hello')
        self.assertEqual(hosts.worker('', 'single', page), 'aGVsbG8=')

    def test_changed_snapshot_is_rejected(self):
        page = self.root/'changing.txt'
        page.write_bytes(b'a' * (7*1024*1024))
        def mutate(cmd, **kwargs):
            result = self.limited_hc(cmd, **kwargs)
            if self.calls == 1:
                page.write_bytes(b'b' * page.stat().st_size)
            return result
        with self.remote(), patch('hosts.subprocess.run', side_effect=mutate):
            with self.assertRaisesRegex(ValueError, 'changed'):
                hosts.worker('test', 'single', page)

    def test_cut_envelope_has_actionable_error(self):
        page = self.root/'small.txt'
        page.write_bytes(b'hello')
        result = subprocess.CompletedProcess([], 0, b'{"data":"cut', b'')
        with self.remote(), patch('hosts.subprocess.run', return_value=result):
            with self.assertRaisesRegex(ValueError, 'Incomplete remote response'):
                hosts.worker('test', 'single', page)

    def test_remote_directory_has_clear_error(self):
        with self.remote(), patch('hosts.subprocess.run', side_effect=self.limited_hc):
            with self.assertRaisesRegex(ValueError, 'folder'):
                hosts.worker('test', 'pack', self.root)

    def test_corrupted_frame_is_rejected(self):
        page = self.root/'small.txt'
        page.write_bytes(b'hello')
        def corrupt(cmd, **kwargs):
            result = self.limited_hc(cmd, **kwargs)
            frame = json.loads(result.stdout)
            raw = base64.b64decode(frame['data'])
            frame['data'] = base64.b64encode(b'X'+raw[1:]).decode()
            result.stdout = json.dumps(frame).encode()
            return result
        with self.remote(), patch('hosts.subprocess.run', side_effect=corrupt):
            with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
                hosts.worker('test', 'single', page)


if __name__ == '__main__':
    unittest.main()
