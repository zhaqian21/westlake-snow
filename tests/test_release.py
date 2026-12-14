import csv
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit, unquote
from tools import download

ROOT = Path(__file__).resolve().parents[1]


class ReleaseTests(unittest.TestCase):
    def test_layout(self):
        layout = json.loads((ROOT / 'tools/layout.json').read_text('utf8'))
        for src, (group, target) in layout.items():
            for name in (src, target):
                self.assertNotIn('..', Path(name).parts)
                self.assertFalse(Path(name).is_absolute())
            self.assertTrue((ROOT / src).is_file(), src)
        for path in ROOT.rglob('*.py'):
            if not {'downloads', 'workspace', '.venv', '.git'}.intersection(path.parts):
                compile(path.read_bytes(), str(path), 'exec')

    def test_timeline(self):
        with (ROOT / 'docs/storyboard/shots.csv').open(encoding='utf-8-sig') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 37)
        frame = 1
        for row in rows:
            self.assertEqual(int(row['首帧']), frame)
            frame = int(row['尾帧']) + 1
        self.assertEqual(frame - 1, 4320)
        data = json.loads((ROOT / 'huxin/render/voice_edit.json').read_text('utf8'))
        self.assertEqual(len(data['cues']), 27)
        self.assertEqual(data['fps'] * data['seconds'], frame - 1)

    def test_links(self):
        sums = {n: h for h, n in (line.split() for line in
                (ROOT / 'docs/SHA256SUMS').read_text('utf8').splitlines())}
        self.assertEqual(sums.pop('download.py'), download.digest(ROOT / 'tools/download.py'))
        self.assertEqual(sums, {n: v[1] for n, v in download.FILES.items() if n != download.FULL})
        for md in [*ROOT.glob('*.md'), *(ROOT / 'docs').rglob('*.md')]:
            for link in re.findall(r'\]\(([^)\s]+)\)', md.read_text('utf8')):
                url = urlsplit(link)
                if '/releases/download/' in url.path:
                    self.assertIn(Path(url.path).name, set(sums) | {'download.py', 'SHA256SUMS'})
                elif not url.scheme and url.path:
                    self.assertTrue((md.parent / unquote(url.path)).exists(), (md, link))

    def test_join(self):
        blocks = dict(zip(download.VOLUMES, [b'ab', b'cd', b'ef', b'gh']))
        contents = b''.join(blocks.values())
        spec = {k: (len(b), hashlib.sha256(b).hexdigest())
                for k, b in {**blocks, download.FULL: contents}.items()}
        with tempfile.TemporaryDirectory() as tmp, patch.object(download, 'FILES', spec):
            root = Path(tmp)
            for name, block in blocks.items():
                (root / name).write_bytes(block)
            last = root / download.VOLUMES[-1]
            for invalid in (b'g', b'xx'):
                last.write_bytes(invalid)
                with self.assertRaises(ValueError):
                    download.join(root)
                self.assertFalse((root / download.FULL).exists())
            last.write_bytes(b'gh')
            self.assertEqual(download.join(root).read_bytes(), contents)
            self.assertEqual(download.join(root), root / download.FULL)

