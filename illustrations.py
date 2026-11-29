# SPDX-License-Identifier: MIT
"""Original geometric editorial illustrations; no downloaded artwork."""
import math
from raster import INK, PAPER, RED, TEAL, GOLD, RULE


PALE = (232, 229, 215)
BLUE = (59, 95, 132)


def ballot(c, x, y):
    # A sheet entering a transparent ballot box, over the Spanish tricolour.
    c.circle(x+120,y+106,111,PALE)
    c.rect(x+10,y+160,221,19,RED)
    c.rect(x+10,y+179,221,29,GOLD)
    c.rect(x+10,y+208,221,18,RED)
    c.polygon([(x+39,y+125),(x+182,y+125),(x+210,y+150),
               (x+210,y+211),(x+39,y+211)],INK)
    c.polygon([(x+49,y+151),(x+198,y+151),(x+198,y+201),(x+49,y+201)],PAPER)
    c.line([(x+48,y+139),(x+183,y+139)],PAPER,4)
    c.polygon([(x+75,y+28),(x+158,y+14),(x+177,y+123),(x+94,y+137)],PAPER)
    c.line([(x+75,y+28),(x+158,y+14),(x+177,y+123)],INK,3)
    c.line([(x+99,y+77),(x+117,y+91),(x+146,y+48)],TEAL,8)
    c.line([(x+49,y+151),(x+198,y+151)],GOLD,3)
    # Sun-ray geometry gives movement without a fabricated vote chart.
    for a in [-155,-127,-99,-71,-43]:
        r=math.radians(a)
        c.line([(x+120+122*math.cos(r),y+106+122*math.sin(r)),
                (x+120+132*math.cos(r),y+106+132*math.sin(r))],GOLD,3)


def icon(c, kind, x, y):
    c.circle(x+43,y+43,43,PALE)
    if kind == 'ukraine':
        c.rect(x+13,y+44,19,32,INK)
        c.rect(x+37,y+33,18,43,INK)
        c.rect(x+61,y+49,13,27,INK)
        for xx,yy in [(18,51),(18,62),(42,40),(42,51),(42,62),(65,56)]:
            c.rect(x+xx,y+yy,5,5,PAPER)
        c.line([(x+19,y+32),(x+29,y+22),(x+39,y+26)],RED,4)
        c.line([(x+43,y+15),(x+54,y+9),(x+66,y+15)],RED,4)
        c.rect(x+10,y+79,65,3,TEAL)
    elif kind == 'defence':
        c.polygon([(x+42,y+12),(x+71,y+23),(x+67,y+55),
                   (x+42,y+78),(x+17,y+55),(x+13,y+23)],TEAL)
        c.line([(x+29,y+45),(x+40,y+56),(x+58,y+32)],PAPER,5)
        c.line([(x+5,y+16),(x+13,y+16)],GOLD,3)
        c.line([(x+73,y+68),(x+81,y+68)],GOLD,3)
    elif kind == 'talks':
        c.rect(x+9,y+18,47,31,INK)
        c.polygon([(x+18,y+48),(x+18,y+60),(x+34,y+48)],INK)
        c.rect(x+32,y+41,45,29,TEAL)
        c.polygon([(x+65,y+69),(x+65,y+80),(x+52,y+69)],TEAL)
        for xx in [20,30,40]:
            c.circle(x+xx,y+33,2.5,PAPER)
        for xx in [44,54,64]:
            c.circle(x+xx,y+55,2.5,PAPER)
    elif kind == 'taiwan':
        c.polygon([(x+59,y+6),(x+67,y+20),(x+59,y+45),
                   (x+45,y+72),(x+34,y+81),(x+29,y+67),
                   (x+36,y+40),(x+48,y+19)],TEAL)
        c.circle(x+58,y+22,8,GOLD)
        c.circle(x+58,y+22,3,INK)
        c.line([(x+13,y+28),(x+13,y+66),(x+26,y+66)],RULE,2)
    elif kind == 'data':
        for yy in [18,36,54]:
            c.rect(x+18,y+yy,51,14,INK)
            c.circle(x+26,y+yy+7,2,GOLD)
            c.line([(x+36,y+yy+7),(x+59,y+yy+7)],PAPER,2)
        c.circle(x+65,y+64,17,RED)
        c.rect(x+58,y+54,5,20,PAPER)
        c.rect(x+67,y+54,5,20,PAPER)
    elif kind == 'medal':
        c.polygon([(x+20,y+8),(x+36,y+8),(x+50,y+36),(x+35,y+42)],TEAL)
        c.polygon([(x+48,y+8),(x+64,y+8),(x+49,y+42),(x+34,y+36)],RED)
        c.circle(x+42,y+55,27,GOLD)
        c.circle(x+42,y+55,21,PAPER)
        c.rect(x+36,y+40,12,30,GOLD)
        c.rect(x+27,y+49,30,12,GOLD)
