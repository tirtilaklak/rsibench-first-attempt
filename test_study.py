import itertools as it
import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from certificate import possible
from compatible import TABLE
import reproduce


class StudyTests(unittest.TestCase):
    def test_all_two_task_completions(self):
        prefixes=[''.join(s) for n in range(4) for s in it.product('01',repeat=n)]
        for b in it.product(range(4),repeat=2):
            for pair in it.product(prefixes,repeat=2):
                totals=[[s.count('1')+sum(bits) for bits in it.product([0,1],repeat=3-len(s))]
                        for s in pair]
                # With just two tasks, both must gain. This implies the other checks.
                actual=any(x>b[0] and y>b[1] for x,y in it.product(*totals))
                self.assertEqual(possible(b,pair),actual)

    def test_veto_and_breadth(self):
        self.assertFalse(possible([3,0,0],['00','111','111']))
        self.assertFalse(possible([3,3,0],['111','111','1']))
        self.assertTrue(possible([3,0,0],['0','1','1']))
        for args in (([3],[]),([4],['0']),([2],['01x']),([False],['1'])):
            with self.assertRaises(ValueError):
                possible(*args)

    def test_stopping_after_one(self):
        from continuation import options,inventory
        seen=set()
        for q,rows in options(reproduce.HIST).items():
            b=[j for j,n in enumerate(inventory(q)[0]) for _ in range(n)]
            for m,opts in rows.items():
                for coeff,x in opts:
                    first=[s for n,y in zip(inventory(q)[0],x) for s in '1'*y+'0'*(n-y)]
                    result=possible(b,first)
                    seen.add((m,result))
                    self.assertEqual(int(result), coeff[0])
        self.assertEqual(seen,{(8,True),(8,False),(9,True),(9,False),(10,True),(11,True)})

    def test_record_corruption(self):
        from compatible import validate,witness
        profile=(0,0,4,0,1,10)
        panel=witness(profile)
        bad=list(TABLE)
        bad[8],bad[5]=bad[5],bad[8]
        with patch('compatible.TABLE',tuple(bad)),self.assertRaises(ValueError):
            validate(panel,profile)

    def test_same_totals_different_published_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            for f in reproduce.DATA.iterdir():
                (root/f.name).write_bytes(f.read_bytes())
            file=root/'sensitivity.csv'
            rows=file.read_text().splitlines()
            a,b=rows[80].split(','),rows[81].split(',')
            a[1],b[1]=b[1],a[1]
            rows[80],rows[81]=','.join(a),','.join(b)
            file.write_bytes(('\n'.join(rows)+'\n').encode('ascii'))
            # Forging a matching checksum list must still fail against regeneration.
            (root/'SHA256SUMS').write_bytes(''.join(reproduce.sha256(f.read_bytes()).hexdigest()+
                '  '+f.name+'\n' for f in sorted(root.glob('*.csv'))).encode('ascii'))
            with self.assertRaisesRegex(ValueError,'Mismatch'):
                reproduce.verify(root)


class DecisionTests(unittest.TestCase):
    def test_two_cases(self):
        import decision as d
        self.assertEqual(sum(x.count('1') for x in d.base),36)
        for name,want in [('A',(4,0,0)),('B',(4,4,4))]:
            c=d.proposals[name]
            self.assertEqual(c.count('1'),11)
            self.assertEqual(d.audit(d.base,c),(want,True))
