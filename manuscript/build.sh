#!/bin/sh
set -eu
tectonic --keep-logs paper.tex > build.log 2>&1 || { tail -20 build.log; exit 1; }
grep -iE 'warning|overfull|underfull|error' build.log |head || true
pdftotext -layout paper.pdf paper.txt
python3 - <<'PY'
for i,p in enumerate(open('paper.txt').read().strip().split('\f')):
 l=[s.strip() for s in p.splitlines() if s.strip()]
 print(i+1,len(p.split()),l[1][:40],l[-2][-45:])
PY
