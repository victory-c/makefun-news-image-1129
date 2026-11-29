# SPDX-License-Identifier: MIT
"""Standard-library verification, runnable without site packages or network."""
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from main import render, STORIES
from raster import Canvas, INK


class EntryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.canvas = render()
        cls.image = cls.canvas.png()

    def test_png_integrity(self):
        data = self.image
        self.assertLessEqual(len(data),1048576)
        self.assertEqual(data[:8],b'\x89PNG\r\n\x1a\n')
        pos, kinds, compressed = 8, [], bytearray()
        while pos < len(data):
            size = struct.unpack('>I',data[pos:pos+4])[0]
            kind = data[pos+4:pos+8]
            payload = data[pos+8:pos+8+size]
            checksum = struct.unpack('>I',data[pos+8+size:pos+12+size])[0]
            self.assertEqual(checksum,zlib.crc32(kind+payload))
            kinds.append(kind)
            if kind == b'IHDR':
                self.assertEqual(struct.unpack('>IIBBBBB',payload),(1024,1024,8,2,0,0,0))
            if kind == b'IDAT':
                compressed.extend(payload)
            pos += 12+size
        self.assertEqual(pos,len(data))
        self.assertEqual(kinds,[b'IHDR',b'IDAT',b'IEND'])
        raw = zlib.decompress(compressed)
        self.assertEqual(len(raw),1024*(1+1024*3))
        self.assertTrue(all(raw[y*3073] == 0 for y in range(1024)))

    def test_text_inside_page(self):
        for left,top,right,bottom,text in self.canvas.boxes:
            with self.subTest(text=text):
                self.assertGreaterEqual(left,30)
                self.assertGreaterEqual(top,30)
                self.assertLessEqual(right,994)
                self.assertLessEqual(bottom,1008)

    def test_no_text_overlaps(self):
        boxes = self.canvas.boxes
        for i,a in enumerate(boxes):
            for b in boxes[i+1:]:
                overlap_x = min(a[2],b[2])-max(a[0],b[0])
                overlap_y = min(a[3],b[3])-max(a[1],b[1])
                self.assertFalse(overlap_x > 0 and overlap_y > 0,
                                 f'{a[4]!r} overlaps {b[4]!r}')

    def test_frozen_date_and_breadth(self):
        texts = '\n'.join(b[4] for b in self.canvas.boxes)
        self.assertIn('SUNDAY 29 NOVEMBER 2026',texts)
        self.assertIn('GLOBAL EDITION  /  11:50 UTC',texts)
        self.assertIn('NO RESULT DECLARED',texts)
        self.assertEqual(len(STORIES),6)
        self.assertEqual(len({s['kind'] for s in STORIES}),6)
        self.assertIn("wins nearly 54% in Saturday's vote.",texts)
        self.assertIn('gunman in the 2025 attack.',texts)

    def test_runtime_isolation_and_determinism(self):
        hashes = []
        with tempfile.TemporaryDirectory(prefix='news-image-test-') as temporary:
            for n in range(2):
                output = Path(temporary)/str(n)
                env = {'PATH':os.environ['PATH'],'LANG':'C.UTF-8',
                       'TZ':'UTC','PYTHONHASHSEED':str(n+12),
                       'PYTHONDONTWRITEBYTECODE':'1','MAKEFUN_OUTPUT_DIR':str(output)}
                p = subprocess.run([sys.executable,'-P','-s',str(ROOT/'main.py')],
                                   cwd='/',env=env,capture_output=True,text=True,timeout=30)
                self.assertEqual(p.returncode,0,p.stderr)
                self.assertEqual([f.name for f in output.iterdir()],['entry.png'])
                hashes.append(hashlib.sha256((output/'entry.png').read_bytes()).hexdigest())
        self.assertEqual(hashes[0],hashes[1])
        self.assertEqual(hashes[0],hashlib.sha256(self.image).hexdigest())
        print('\nDeterministic PNG SHA256:',hashes[0])

    def test_layout_guard(self):
        c = Canvas(100,100)
        with self.assertRaisesRegex(ValueError,'overflows'):
            c.text(0,20,'This must not fit','body',INK,max_width=1)
        with self.assertRaises(KeyError):
            c.text(0,20,'\u2603')


if __name__ == '__main__':
    unittest.main(verbosity=2)
