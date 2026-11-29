# SPDX-License-Identifier: MIT
"""The World in Brief: a frozen, sourced news edition for 29 November 2026."""
import os
from pathlib import Path
import sys

# The judge uses python3 -P -s /bot/main.py, with an unrelated working directory.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from raster import Canvas, PAPER, INK, RED, TEAL, GOLD, MUTED, RULE
from illustrations import ballot, icon

TITLE = 'The World in Brief'
STORIES = [
    {
        'region': 'UKRAINE', 'kind': 'ukraine', 'source': 'AL JAZEERA',
        'headline': ['Russian strikes', 'kill at least three'],
        'body': 'Ukrainian officials report deaths in Odesa, Zaporizhzhia and Kremenchuk.',
    },
    {
        'region': 'PAKISTAN / SAUDI ARABIA', 'kind': 'defence', 'source': 'AP / NPR',
        'headline': ['Pakistan to send', 'troops to Saudi Arabia'],
        'body': 'Deployment announced to bolster Saudi defences amid Houthi attacks.',
    },
    {
        'region': 'ISRAEL', 'kind': 'talks', 'source': 'AP / NPR',
        'headline': ['Unity talks follow', 'election deadlock'],
        'body': 'Netanyahu and Eisenkot discuss a coalition after an inconclusive election.',
    },
    {
        'region': 'TAIWAN / VOTE AFTERMATH', 'kind': 'taiwan', 'source': 'BBC',
        'headline': ['KMT holds Taipei;', 'DPP gains elsewhere'],
        'body': 'Results reported today: Chiang Wan-an wins nearly 54% in Saturday\'s vote.',
    },
    {
        'region': 'BELGIUM / TECHNOLOGY', 'kind': 'data', 'source': 'BBC',
        'headline': ['Google pauses', 'AI centre in Belgium'],
        'body': 'Farciennes project halted amid a planning-permission dispute.',
    },
    {
        'region': 'AUSTRALIA / BRAVERY', 'kind': 'medal', 'source': 'AL JAZEERA',
        'headline': ['Bondi hero receives', 'Cross of Valour'],
        'body': 'Ahmed al-Ahmed honoured for disarming a gunman in the 2025 attack.',
    },
]


def card(c, story, x, y, number):
    width = 460
    icon(c, story['kind'], x, y+16)
    tx = x+94
    c.text(tx,y+25,story['region'],'label',TEAL,max_width=366)
    for i,line in enumerate(story['headline']):
        c.text(tx,y+62+i*35,line,'headline',INK,max_width=366)
    bottom = c.paragraph(x,y+126,story['body'],width,'body',MUTED,27)
    if bottom > y+181:
        raise ValueError(f'Card {number} too tall: {bottom-y}')
    # Attribution is kept separate from the headline and linked in SOURCES.md.
    source = story['source']
    c.text(x+width-c.measure(source,'label'),y+187,source,'label',MUTED)
    c.rect(x,y+198,width,1,RULE)


def render():
    c = Canvas()
    c.rect(30,24,964,5,INK)
    c.text(32,57,'SUNDAY 29 NOVEMBER 2026','date',RED)
    tag = 'GLOBAL EDITION  /  11:50 UTC'
    c.text(994-c.measure(tag,'label'),51,tag,'label',MUTED)
    c.text(30,115,'THE WORLD IN BRIEF','display',INK,max_width=964)
    c.rect(30,133,964,2,INK)
    c.text(32,156,'SEVEN STORIES. ONE DAY.','label',TEAL)
    c.text(678,156,'POLITICS · WAR · TECHNOLOGY','label',MUTED,max_width=316)
    c.rect(30,174,964,224,(236,232,218))
    c.rect(30,174,6,224,RED)
    c.text(52,204,'01  /  SPAIN  /  POLLS OPEN','label',RED)
    c.text(50,261,'Spain votes.','lead',INK,max_width=675)
    c.text(50,316,'Europe watches.','lead',INK,max_width=675)
    bottom = c.paragraph(53,344,'Sánchez faces Feijóo in snap vote dominated by housing and immigration. Vox eyes power.',620,'body',INK,25)
    if bottom > 394:
        raise ValueError('Lead body runs into attribution')
    c.text(53,388,'VOTING UNDER WAY · NO RESULT DECLARED   /   BBC · NPR','label',MUTED,max_width=650)
    ballot(c,735,173)
    for i,story in enumerate(STORIES):
        x = 32+(i%2)*500
        y = 411+(i//2)*201
        card(c,story,x,y,i+2)
    c.rect(512,424,1,569,RULE)
    return c


def main():
    output = Path(os.environ.get('MAKEFUN_OUTPUT_DIR','/output'))
    output.mkdir(parents=True,exist_ok=True)
    image = render().png()
    if len(image) > 1048576:
        raise ValueError('PNG exceeds the competition cap')
    (output/'entry.png').write_bytes(image)
    print(f'{TITLE}: 1024x1024 PNG, {len(image)} bytes')


if __name__ == '__main__':
    main()
