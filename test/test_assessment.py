"""Local policy and package checks. No model calls or live training data."""
import hashlib
import json
import importlib
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills'
GB = SKILLS / 'gradebook/scripts'
sys.path[:0] = [str(GB), str(SKILLS / 'student-drills/scripts')]
policy = importlib.import_module('assessment')
runner = importlib.import_module('run_student')


class AssessmentTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.course = self.root / 'courses' / 'sample'
        self.course.mkdir(parents=True)
        self.alt = dict(policy.DEFAULT, bands={'ready': [10, 8], 'revise': [5, 4], 'fail': [0, 0]},
                        pass_band='ready', max_attempts=5, must_pass_weight=4,
                        weights={'notes': 0.5}, repeat_limit=3)

    def sign(self, config):
        raw = json.dumps(config).encode()
        (self.course / 'assessment-policy.json').write_bytes(raw)
        lines = ['Policy SHA-256: ' + hashlib.sha256(raw).hexdigest()]
        (self.course / 'rubrics').mkdir(exist_ok=True)
        for name in ('lab', 'x'):
            path = self.course / 'rubrics' / (name + '.md')
            path.write_bytes(b'signed rubric')
            lines.append(f'Rubric SHA-256: rubrics/{name}.md ' + hashlib.sha256(path.read_bytes()).hexdigest())
        (self.course / 'SIGNOFF.md').write_text('\n'.join(lines))

    def cli(self, *args, ok=True):
        p = subprocess.run([sys.executable, '-B', str(GB / 'gradebook.py'), '--root', str(self.root),
                            *args], text=True, capture_output=True)
        self.assertEqual(p.returncode, 0 if ok else 2, p.stderr + p.stdout)
        return p.stdout

    def record(self, event, *args, **kwargs):
        return self.cli('record', '--course', 'sample', '--student', 'demo', '--event', event,
                        *args, **kwargs)

    def test_default(self):
        self.cli('policy', '--course', 'sample')
        self.assertEqual(json.loads((self.course / 'assessment-policy.json').read_text()), policy.DEFAULT)
        self.assertEqual(policy.rollup(policy.DEFAULT, {'core':'A','notes':'F'}, ['core']), 'B')
        self.assertEqual(policy.rollup(policy.DEFAULT, {'core':'F','notes':'A'}, ['core']), 'F')
        self.assertEqual(policy.rollup(policy.DEFAULT, {'x':'B','y':'A'}, []), 'A')
        self.assertEqual(policy.rollup(policy.DEFAULT, {'x':'F','y':'B'}, []), 'C')
        with self.assertRaises(ValueError):
            policy.rollup(policy.DEFAULT, {'x':'I'}, [])

    def test_custom(self):
        self.sign(self.alt)
        self.assertEqual(policy.rollup(self.alt, {'core':'ready','notes':'fail'}, ['core']), 'ready')
        self.assertEqual(policy.rollup(self.alt, {'core':'revise','notes':'ready'}, ['core']), 'fail')
        self.record('attempt','--exam','lab','--attempt','1','--scores','{"core":"ready","notes":"fail"}',
                    '--must-pass','core','--self-grade','revise')
        self.record('graduated','--skill','lab','--grade','revise',ok=False)
        self.record('graduated','--skill','lab','--grade','ready')
        self.assertIn('ready',self.cli('transcript'))
        self.assertIn('10.00',self.cli('show'))
        self.cli('render')
        self.assertIn('ready',(self.root/'GRADEBOOK.md').read_text())
        event=json.loads((self.root/'gradebook.json').read_text())['events'][0]
        self.assertEqual(event['calibration_gap'],-5)
        self.assertIn('policy_sha256',event)

    def test_rubric_hashes_required_and_drift_blocked(self):
        self.sign(self.alt)
        rubric = self.course / 'rubrics' / 'x.md'
        self.record('signoff')
        args=['run_student','--course',str(self.course),'--student','demo','--exam','x','--prompt','example','--attempt','1']
        with patch.object(runner,'find_hermes',return_value=None) as lookup, patch.object(sys,'argv',args):
            self.assertEqual(runner.main(),2)
            lookup.assert_called_once()
        rubric.write_text('changed')
        self.record('attempt','--exam','x','--attempt','1','--grade','ready',ok=False)
        with patch.object(runner,'find_hermes',return_value=None) as lookup, patch.object(sys,'argv',args):
            self.assertEqual(runner.main(),3)
            lookup.assert_not_called()

    def test_drift_and_missing(self):
        self.record('signoff',ok=False)
        self.sign(self.alt)
        self.record('signoff')
        (self.course/'assessment-policy.json').write_text('{}')
        self.record('signoff',ok=False)
        self.sign(policy.DEFAULT)
        self.record('signoff',ok=False)

    def test_limits(self):
        self.sign(policy.DEFAULT)
        args = ('--exam','x','--attempt')
        self.record('attempt',*args,'1','--grade','I')
        self.record('attempt',*args,'1','--grade','C')
        self.record('attempt',*args,'1','--grade','C',ok=False)
        self.record('attempt',*args,'4','--grade','B',ok=False)
        self.record('attempt',*args,'2','--grade','ready',ok=False)
        self.record('graduated','--grade','I','--skill','x',ok=False)

    def test_runner_never_launches(self):
        self.sign(self.alt)
        self.record('signoff')
        for n in range(1,5):
            self.record('attempt','--exam','x','--attempt',str(n),'--grade','revise',
                        '--failure-key',f'R{n}:missing-output')
        args=['run_student','--course',str(self.course),'--student','demo','--exam','x','--prompt','example','--attempt']
        with patch.object(runner,'find_hermes',return_value=None) as lookup:
            for n, expected in [('5',2),('6',3)]:
                lookup.reset_mock()
                with patch.object(sys,'argv',args+[n]):
                    self.assertEqual(runner.main(),expected)
                self.assertEqual(lookup.called,n=='5')
            (self.course/'assessment-policy.json').write_text('{}')
            lookup.reset_mock()
            with patch.object(sys,'argv',args+['1']):
                self.assertEqual(runner.main(),3)
            lookup.assert_not_called()

    def test_repeat_stop_before_launch(self):
        self.sign(self.alt)
        self.record('signoff')
        def failed(i, ok=True):
            self.record('attempt','--exam','x','--attempt',str(i),'--grade','revise',
                        '--failure-key','R2:missing-output',ok=ok)
        for i in (1,2,3):
            failed(i)
        failed(4, False)
        args=['run_student','--course',str(self.course),'--student','demo','--exam','x','--prompt','example','--attempt','4']
        with patch.object(runner,'find_hermes',return_value=None) as lookup, patch.object(sys,'argv',args):
            self.assertEqual(runner.main(),3)
            lookup.assert_not_called()

    def test_cross_policy_and_legacy(self):
        legacy = dict(student='demo',course='earlier',grade='B',event='attempt',ts='2000-01-01')
        (self.root/'gradebook.json').write_text(json.dumps(dict(version=1,events=[legacy])))
        self.sign(self.alt)
        self.record('attempt','--exam','lab','--attempt','1','--grade','ready')
        output = self.cli('show')
        self.assertIn('3.00 (B)', output)
        self.assertIn('10.00 (ready)', output)
        self.assertNotIn('6.50', output)

    def test_documented_defaults(self):
        text=(SKILLS/'course-and-assessment-design/SKILL.md').read_text(encoding='utf8')
        self.assertEqual(json.loads(re.findall(r'```json(.*?)```',text,re.S)[0]),policy.DEFAULT)

    def test_invalid(self):
        for change in [dict(max_attempts=0),dict(repeat_limit=-1),dict(pass_band='F'),
                       dict(bands={'I':[1,1],'no':[0,0]}),dict(weights={'x':-1}),
                       dict(version=99),dict(must_pass_weight=float('nan'))]:
            with self.assertRaises(ValueError): policy.validate(dict(policy.DEFAULT,**change))

    def test_eval_inventory(self):
        cases=json.loads((ROOT/'evals/course-and-assessment-design/cases.json').read_text(encoding='utf8'))
        self.assertEqual(len(cases),len({x['id'] for x in cases}))
        self.assertGreaterEqual(len(cases),8)
        for case in cases:
            self.assertTrue(case['prompt'] and case['must'] and case['reject'])
        for name in ('course-and-assessment-design','course-design','train','student-drills','gradebook'):
            self.assertIn('assessment-policy.json',(SKILLS/name/'SKILL.md').read_text(encoding='utf8'))


if __name__ == '__main__': unittest.main()
