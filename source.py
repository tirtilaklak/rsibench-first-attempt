"""Verify original PDF and public study table. Parse remote data, never execute it."""
import hashlib, json, re, subprocess
from compatible import TABLE

PAPER = 'https://arxiv.org/pdf/2612.41450v1'
DATA = 'https://rsigym.org/study-data.js'
GATE = ('https://raw.githubusercontent.com/AgentExams/RSIBench/'
        'f4801adeb15c1274b773211faae27c38a45e24ce/rsibench/pi_source/performance_gate.py')
RESUME = GATE.replace('performance_gate.py', 'pass1_resume.py')
ROUND = GATE.replace('performance_gate.py', 'round.py')
PINS = {
    RESUME: '898b24a8a76241fbc3a736bad3578ad9c142d357dc3f12afb140aad2c233a7fc',
    ROUND: '3a9479c8cc5e62298a4f271101cbb088dfbd56a38b202c6edf6817d77b22cf10',
    PAPER: '4debabd7dcf6d03922375e0946e1a71a85cf7846425586f0ad923b54c96efe7b',
    DATA: '97e2f92f0d7a33bd04c600714a56c19b97fd25bddde25ca2a2b5707886575f0c',
    GATE: '85b13d360c8164809f71b9288ea98085c0dbe1ece5680ca592d40282c55e800c',
}
LABELS = {'mean':'No improvement', 'stop':'Pass-1 screening failure',
          'veto':'Task-level regression veto','accept':'Accepted revision',
          'few':'Too few improved tasks'}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def get(url):
    raw = subprocess.check_output(['curl','--proto','=https','--proto-redir','=https',
                                   '-fsSL','--max-time','90',url])
    check(hashlib.sha256(raw).hexdigest() == PINS[url], 'Source changed: ' + url)
    return raw


def compare(pdf, study):
    page = subprocess.run(['pdftotext','-layout','-f','27','-l','27','-','-'],
                          input=pdf, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          check=True).stdout.decode().replace('−','-')
    rows = [s.split() for s in page.splitlines() if re.match(r'^\s*R\d+\s+',s)]
    web = study.decode().split('rounds: [',1)[1].split('\n  ]',1)[0]
    other = [json.loads(s.strip().rstrip(',')) for s in web.splitlines() if s.strip()]
    check(len(other)==len(rows)==len(TABLE)==30,'Expect 30 records in each source')
    for i,((k,c,b,r),row,raw) in enumerate(zip(TABLE,rows,other),1):
        target = [k,round(100*c/(15*k),2),round(100*b/45,2),
                  round(100*(3*c-k*b)/(45*k),2),LABELS[r]]
        check(row[0]=='R'+str(i) and row[5]==('Accept' if r=='accept' else 'Reject'),
              f'PDF round or decision {i}')
        check([int(row[1]),*map(float,row[2:5]),' '.join(row[6:])] == target == raw,
              f'Printed and online values disagree in round {i}')
    print('Matched 30 ordered records, both reported means, deltas, decisions and reasons.')


if __name__ == '__main__':
    compare(get(PAPER),get(DATA))
    for url in (GATE, RESUME, ROUND):
        get(url)
    print('Controller bytes match the pinned revision.')
