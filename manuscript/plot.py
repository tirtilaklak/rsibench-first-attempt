import csv
from pathlib import Path
with open('../data/sensitivity.csv') as f:
    data=list(csv.DictReader(f))[60:]
def line(col):
    return ' '.join('(%s,%.6f)'%(int(r['p_percent'])-60,float(r[col])) for r in data)
low,high=line('lower'),line('upper')
Path('curves.tex').write_text(
    '\\fill[green!16] plot coordinates {'+low+'} -- plot coordinates {'+' '.join(reversed(high.split()))+'} -- cycle;\n'
    +'\\draw[green,line width=1.1pt] plot coordinates {'+high+'};\n'
    +'\\draw[navy,line width=1.1pt] plot coordinates {'+low+'};\n'
    +'\\fill[clay] (20,.256960) circle (2pt) (20,.898280) circle (2pt);\n')
