# SPDX-License-Identifier: MIT
"""Development-only: bake installed DejaVu typefaces into a portable mask atlas.

Pillow is needed only to rebuild this asset, never to execute the entry.
No font files, font engines or other packages are used by main.py.
"""
import base64
import json
from pathlib import Path
import zlib
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path('/usr/share/fonts/truetype/dejavu')
STYLES = {
    'display': ('DejaVuSerifCondensed-Bold.ttf', 60),
    'lead': ('DejaVuSerifCondensed-Bold.ttf', 49),
    'headline': ('DejaVuSansCondensed-Bold.ttf', 28),
    'body': ('DejaVuSans.ttf', 21),
    'small': ('DejaVuSans.ttf', 15),
    'label': ('DejaVuSans-Bold.ttf', 14),
    'date': ('DejaVuSans-Bold.ttf', 20),
    'number': ('DejaVuSerifCondensed-Bold.ttf', 38),
}


def build():
    atlas = {}
    for name, (file, size) in STYLES.items():
        font = ImageFont.truetype(str(FONTS / file), size * 2)
        glyphs = {}
        for char in ''.join(chr(i) for i in range(32, 127)) + 'áéñóü–—’·':
            bounds = font.getbbox(char, anchor='lt')
            width = max(1, bounds[2] - bounds[0])
            height = max(1, bounds[3] - bounds[1])
            # Baseline-relative bearings preserve descenders and accents.
            left, top, right, bottom = font.getbbox(char, anchor='ls')
            mask = Image.new('L', (width, height))
            ImageDraw.Draw(mask).text((-left, -top), char, font=font,
                                      anchor='ls', fill=255)
            glyphs[char] = {
                'w': width, 'h': height, 'x': left, 'y': top,
                'advance': round(font.getlength(char), 4),
                'mask': base64.b64encode(zlib.compress(mask.tobytes(), 9)).decode(),
            }
        atlas[name] = {'size': size, 'glyphs': glyphs}
    target = ROOT / 'assets' / 'type.json'
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(atlas, separators=(',', ':')), encoding='utf-8')
    print(f'Baked {len(STYLES)} styles to {target.name}: {target.stat().st_size} bytes')


if __name__ == '__main__':
    build()
