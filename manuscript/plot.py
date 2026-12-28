"""Regenerate the complete data layer of Figure 1 from the released table."""
import csv
from decimal import Decimal
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'data/sensitivity.csv'
OUTPUT = HERE / 'curves.tex'


def render(source=SOURCE):
    with source.open(encoding='ascii', newline='') as f:
        rows = list(csv.DictReader(f))
    if [int(r['p_percent']) for r in rows] != list(range(101)):
        raise ValueError('Expected every integer rate from 0 through 100 in order')

    def line(col):
        return ' '.join('(%d,%s)' % (i, format(Decimal(r[col]), '.6f'))
                        for i, r in enumerate(rows[60:]))

    low, high = line('lower'), line('upper')
    mark = rows[80]
    a, b = (Decimal(mark[k]) for k in ('lower', 'upper'))
    return (
        '\\fill[green!16] plot coordinates {'+low+'} -- plot coordinates {'+' '.join(reversed(high.split()))+'} -- cycle;\n'
        +'\\draw[green,line width=1.1pt] plot coordinates {'+high+'};\n'
        +'\\draw[navy,line width=1.1pt] plot coordinates {'+low+'};\n'
        +'\\fill[clay] (20,'+format(a,'.6f')+') circle (2pt) (20,'+format(b,'.6f')+') circle (2pt);\n'
        +'\\draw[dashed,navy] (20,0)--(20,6.4);\n'
        +'\\node[right,align=left,fill=white,inner sep=3pt] at (20,6.35){At '+mark['p_percent']+'\\%\\\\'
        +format(a,'.3f')+' to '+format(b,'.3f')+'};\n'
    ).encode('ascii')


if __name__ == '__main__':
    if sys.argv[1:] == ['--check']:
        if OUTPUT.read_bytes() != render():
            raise SystemExit('Figure 1 differs from sensitivity.csv')
    elif sys.argv[1:]:
        raise SystemExit('Usage: python3 manuscript/plot.py [--check]')
    else:
        OUTPUT.write_bytes(render())
