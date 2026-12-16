"""Render two views of the held-out S4 results using only the published tables."""
import argparse
import csv
from html import escape
import math
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'results'
INK, GRAY, GRID = '#17283a', '#455d70', '#d3dde4'
BLUE, ORANGE = '#205bb0', '#b34326'
ARMS = [('anchor', '#00776d', ''), ('frozen', '#635288', '10 5'),
        ('dual', BLUE, ''), ('carry', '#536878', '3 6')]


def read(root, name):
    with (root / name).open(encoding='utf-8', newline='') as f:
        return [r for r in csv.DictReader(f) if r['task'] == 's4' and r['length'] == '16']


def chart(root):
    means = read(root, 'means.csv')
    cases = sorted((r for r in read(root, 'fixed.csv') if r['arm'] == 'dual' and r['depth'] == '16'),
                   key=lambda r: int(r['seed']))
    assert len(cases) == 8
    gains = sum(int(r['gain_vs4']) for r in cases)
    losses = sum(int(r['loss_vs4']) for r in cases)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="580" viewBox="0 0 1280 580" '
           'role="img" aria-labelledby="heading description">',
           '<title id="heading">Extra iterations reduced accuracy on the S4 tracking task</title>',
           f'<desc id="description">At sixteen instead of four loops, the dual model corrected {gains:,} '
           f'answers and lost {losses:,} previously correct answers. Every seed lost more than it gained. '
           'The left panel shows accuracy over depth. The right panel lists changed answers by seed.</desc>',
           '<rect width="1280" height="580" fill="#ffffff"/>',
           '<g font-family="DejaVu Sans, Arial, sans-serif">']

    def text(x, y, s, size=17, c=INK, align='start', weight=400):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{align}" fill="{c}" '
                   f'font-size="{size}" font-weight="{weight}">{escape(str(s))}</text>')

    def line(x1, y1, x2, y2, c=GRID, w=1, dash=''):
        pattern = f' stroke-dasharray="{dash}"' if dash else ''
        out.append(f'<path d="M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}" stroke="{c}" '
                   f'stroke-width="{w}" fill="none"{pattern}/>')

    def box(x, y, w, h, c):
        out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}"/>')

    text(38, 43, 'S4 tracking after 16 actions', 29, weight=700)
    text(38, 79, 'Accuracy across eight seeds', 21, GRAY)
    text(704, 43, 'Which answers changed?', 29, weight=700)
    text(704, 79, 'Dual model at 16 loops compared with 4', 21, GRAY)
    line(669, 25, 669, 553)
    for (a, col, dash), x in zip(ARMS, (40, 196, 350, 492)):
        line(x, 118, x+36, 118, col, 4, dash)
        text(x+44, 124, a.title(), 18, col, weight=600)
    x = lambda d: 89 + math.log2(d) * 90
    y = lambda a: 494 - (a-20) * 4.05
    box(x(1),y(100),x(4)-x(1),y(20)-y(100),'#eef4f7')
    for level in range(20,101,20):
        line(x(1),y(level),x(64),y(level))
        text(78,y(level)+6,f'{level}%',17,GRAY,'end')
    for d in (1,2,4,8,16,32,64):
        line(x(d),y(20),x(d),y(20)+6,GRAY)
        text(x(d),521,d,17,GRAY,'middle')
    line(x(4),y(100),x(4),y(20),GRAY,1.2,'4 5')
    text(179,473,'Training range',16,GRAY,'middle')
    text(359,556,'Loop count (log scale)',18,INK,'middle')
    for a,col,dash in ARMS:
        pts = sorted((int(r['depth']),float(r['accuracy'])*100) for r in means if r['arm'] == a)
        assert len(pts) == 11 and all(20 <= v <= 100 for d,v in pts)
        points = ' '.join(f'{x(d):.2f},{y(v):.2f}' for d,v in pts)
        pattern = f' stroke-dasharray="{dash}"' if dash else ''
        w = 4 if a == 'dual' else 3
        out.append(f'<polyline points="{points}" stroke="{col}" stroke-width="{w}" '
                   f'fill="none" stroke-linejoin="round"{pattern}/>')
        for d,v in pts:
            s = 5 if a == 'dual' and d in (4,16) else 3
            out.append(f'<circle cx="{x(d):.2f}" cy="{y(v):.2f}" r="{s}" fill="{col}" '
                       f'stroke="#ffffff" stroke-width="1"/>')
    text(704,126,'Seed',17,GRAY,weight=600)
    text(789,126,'Regressions by seed',17,GRAY,weight=600)
    text(1142,126,'Lost',17,ORANGE,'end',600)
    text(1242,126,'Gained',17,BLUE,'end',600)
    line(704,142,1242,142)
    peak = max(int(r['loss_vs4']) for r in cases)
    for i,r in enumerate(cases):
        pos = 167 + 43*i
        lost, won = int(r['loss_vs4']), int(r['gain_vs4'])
        assert 0 <= won < lost <= peak
        text(754,pos+6,r['seed'],18,INK,'end')
        box(790,pos-8,284*lost/peak,16,'#cc6344')
        text(1142,pos+6,lost,18,ORANGE,'end',600)
        text(1242,pos+6,won,18,BLUE,'end',600)
    line(704,494,1242,494)
    text(704,527,'Total across 16,384 predictions',18,INK,weight=600)
    text(1142,527,f'{losses:,}',19,ORANGE,'end',700)
    text(1242,527,f'{gains:,}',19,BLUE,'end',700)
    text(704,557,'Same 2,048 sequences for every seed',17,GRAY)
    out.extend(['</g>', '</svg>'])
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', type=Path, default=DATA)
    p.add_argument('--out', type=Path, default=DATA.parent/'depth.svg')
    a = p.parse_args()
    a.out.write_text(chart(a.data), encoding='utf-8')
