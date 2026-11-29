# SPDX-License-Identifier: MIT
"""Small deterministic RGB rasterizer, with 2x antialiasing and a PNG encoder."""
import base64
import json
import math
from pathlib import Path
import struct
import zlib

SCALE = 2
PAPER = (247, 243, 232)
INK = (24, 40, 48)
RED = (174, 53, 41)
TEAL = (26, 106, 111)
GOLD = (202, 158, 69)
MUTED = (88, 99, 100)
RULE = (203, 202, 190)


class Canvas:
    def __init__(self, width=1024, height=1024):
        self.width, self.height = width, height
        self.w, self.h = width * SCALE, height * SCALE
        self.pixels = bytearray(bytes(PAPER) * (self.w * self.h))
        self.fonts = json.loads((Path(__file__).parent / 'assets/type.json').read_text())
        for font in self.fonts.values():
            for glyph in font['glyphs'].values():
                glyph['mask'] = zlib.decompress(base64.b64decode(glyph['mask']))
        self.boxes = []

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, round(x * 2)), max(0, round(y * 2))
        x1, y1 = min(self.w, round((x+w)*2)), min(self.h, round((y+h)*2))
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1-x0)
        for yy in range(y0, y1):
            start = (yy*self.w+x0)*3
            self.pixels[start:start+len(row)] = row

    def polygon(self, points, color):
        points = [(x*2, y*2) for x, y in points]
        for y in range(max(0, math.floor(min(p[1] for p in points))),
                       min(self.h, math.ceil(max(p[1] for p in points)))):
            scan = y + .5
            cuts = []
            for (x1, y1), (x2, y2) in zip(points, points[1:]+points[:1]):
                if min(y1,y2) <= scan < max(y1,y2):
                    cuts.append(x1+(scan-y1)*(x2-x1)/(y2-y1))
            cuts.sort()
            for left, right in zip(cuts[::2], cuts[1::2]):
                self.rect(math.ceil(left-.5)/2, y/2,
                          (math.ceil(right-.5)-math.ceil(left-.5))/2, .5, color)

    def circle(self, x, y, radius, color):
        self.polygon([(x+radius*math.cos(a*math.tau/96),
                       y+radius*math.sin(a*math.tau/96)) for a in range(96)], color)

    def line(self, points, color, width=2):
        for (x,y),(xx,yy) in zip(points, points[1:]):
            length = math.hypot(xx-x, yy-y)
            if not length:
                continue
            dx,dy = -(yy-y)*width/(2*length), (xx-x)*width/(2*length)
            self.polygon([(x+dx,y+dy),(xx+dx,yy+dy),
                          (xx-dx,yy-dy),(x-dx,y-dy)],color)
        for x,y in points:
            self.circle(x,y,width/2,color)

    def measure(self, text, style='body'):
        return sum(self.fonts[style]['glyphs'][c]['advance']/2 for c in text)

    def text(self, x, y, text, style='body', color=INK, max_width=None):
        """Place text at a baseline. Reject overflow instead of silently cropping."""
        width = self.measure(text,style)
        if max_width is not None and width > max_width:
            raise ValueError(f'Text overflows {max_width}: {text} ({width:.1f})')
        bounds = []
        glyphs = self.fonts[style]['glyphs']
        for char in text:
            g = glyphs[char]
            gx,gy = round(x*2+g['x']), round(y*2+g['y'])
            if char != ' ':
                bounds.append((gx/2, gy/2, (gx+g['w'])/2, (gy+g['h'])/2))
            for my in range(g['h']):
                yy = gy+my
                if not 0 <= yy < self.h:
                    continue
                for mx in range(g['w']):
                    xx = gx+mx
                    alpha = g['mask'][my*g['w']+mx]
                    if alpha and 0 <= xx < self.w:
                        pos = (yy*self.w+xx)*3
                        for channel in range(3):
                            old = self.pixels[pos+channel]
                            self.pixels[pos+channel] = (old*(255-alpha)+color[channel]*alpha+127)//255
            x += g['advance']/2
        if bounds:
            box = (min(b[0] for b in bounds), min(b[1] for b in bounds),
                   max(b[2] for b in bounds), max(b[3] for b in bounds))
            self.boxes.append((*box,text))
        return width

    def paragraph(self, x, y, text, width, style='body', color=INK, leading=29):
        lines = []
        for word in text.split():
            if lines and self.measure(lines[-1]+' '+word,style) <= width:
                lines[-1] += ' '+word
            else:
                lines.append(word)
        for line in lines:
            self.text(x,y,line,style,color,max_width=width)
            y += leading
        return y

    def png(self):
        raw = bytearray()
        p = self.pixels
        for y in range(self.height):
            raw.append(0)
            for x in range(self.width):
                a = ((y*2)*self.w+x*2)*3
                b = a+self.w*3
                for c in range(3):
                    raw.append((p[a+c]+p[a+3+c]+p[b+c]+p[b+3+c]+2)//4)
        def chunk(kind, data):
            return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data))
        header = struct.pack('>IIBBBBB',self.width,self.height,8,2,0,0,0)
        return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
