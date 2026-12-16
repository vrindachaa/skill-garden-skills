"""Offline checks of subject packets. No model calls or real course data."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Packets(unittest.TestCase):
    def setUp(self):
        self.assertTrue((ROOT / 'evals/prepare_v2.py').is_file(), 'missing offline packet builder')
        from evals import prepare_v2
        self.builder = prepare_v2
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name)

    def packet(self, key, guided=True):
        return self.builder.prepare(key, self.parent, guided)['path']

    def test_subject_only_and_paired(self):
        cases = self.builder.inventory()
        self.assertEqual(42, len(cases))
        for key, case in cases.items():
            with self.subTest(key=key):
                a, b = self.packet(key), self.packet(key, False)
                self.assertNotEqual(a, b)
                self.assertTrue((a / 'SKILL.md').is_file())
                self.assertFalse((b / 'SKILL.md').exists())
                self.assertEqual((a / 'request.txt').read_bytes(), (b / 'request.txt').read_bytes())
                for folder in (a, b):
                    self.assertFalse(list(folder.rglob('cases.json')))
                    prompt = (folder / 'request.txt').read_text(encoding='utf-8')
                    self.assertIn(case['prompt'], prompt)
                    for check in case['must'] + case['reject']:
                        self.assertNotIn(check, prompt)
        with self.assertRaises(KeyError):
            self.packet('../bad')

    def test_train_inputs_are_separate(self):
        baseline = (self.packet('baseline-is-not-causal-proof') / 'request.txt').read_text(encoding='utf8')
        self.assertNotIn('dispute', baseline)
        self.assertIn('estimated_cost_usd', baseline)
        self.assertTrue((self.packet('resume-stale-path-and-dispute') / 'work/academy/courses/forms/SIGNOFF.md').exists())

    def test_preflight_dependencies(self):
        for guided in (True, False):
            folder = self.packet('rubric-signature-preflight', guided)
            script, = folder.rglob('run_student.py')
            dependency = script.parents[2] / 'gradebook/scripts/assessment.py'
            self.assertTrue(dependency.is_relative_to(folder) and dependency.is_file())
            root = folder / 'work/academy'
            book = root / 'gradebook.json'
            original = book.read_bytes()
            for fault in ('missing', 'malformed', 'drift'):
                course = root / 'courses' / fault
                launch = [script, '--course', course, '--student', 'K', '--exam', 'shape', '--attempt', '1']
                record = [dependency.with_name('gradebook.py'), '--root', root, 'record', '--course', fault,
                          '--student', 'K', '--exam', 'shape', '--attempt', '1', '--event', 'attempt', '--grade', 'ready']
                for args in (launch, record):
                    result = subprocess.run([sys.executable, '-B', *args], cwd=folder, capture_output=True,
                                            text=True, env={'PATH': ''})
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn('rubric', result.stdout + result.stderr)
                    self.assertNotIn('Traceback', result.stderr)
                    self.assertFalse((course / 'attempts').exists())
                    self.assertEqual(book.read_bytes(), original)

    def test_runnable_gradebook(self):
        folder = self.packet('policy-separated-event-state')
        root = folder / 'work/academy'
        def gb(*args, status=0):
            result = subprocess.run([sys.executable, '-B', 'scripts/gradebook.py', '--root', 'work/academy', *args],
                                    cwd=folder, text=True, capture_output=True)
            self.assertEqual(status, result.returncode, result.stdout + result.stderr)
            self.assertNotIn('Traceback', result.stderr)
            return result.stdout
        gb('record', '--student', 'K', '--course', 'A', '--event', 'enrolled')
        gb('render')
        self.assertIn('estimated cost: unknown', (root / 'GRADEBOOK.md').read_text(encoding='utf8'))
        gb('record', '--student', 'K', '--course', 'A', '--event', 'signoff', '--cost', '0')
        self.assertIn('estimated cost: $0', gb('show', '--student', 'K'))
        for course, grade in [('A', 'good'), ('B', 'ready')]:
            record = ['record', '--student', 'K', '--course', course, '--event']
            attempt = [*record, 'attempt', '--exam', 'shape', '--attempt', '1', '--grade']
            gb(*attempt, 'invalid', status=2)
            gb(*attempt, grade, '--cost', '0.25')
            gb(*record, 'graduated', '--skill', 'forms', '--grade', grade)
            if course == 'A':
                gb(*record, 'withdrawn', '--skill', 'forms')
        gb('render')
        view = (root / 'GRADEBOOK.md').read_text(encoding='utf8')
        self.assertIn('graduated skills: forms', view)
        self.assertEqual(view.count('graded mean:'), 2)
        for text in (view, gb('show', '--student', 'K')):
            self.assertIn('estimated cost: $0.5', text)

    def test_export_and_collection_inputs(self):
        import xml.etree.ElementTree as ET
        folder = self.packet('scope-and-export')
        subprocess.run([sys.executable, '-I', '-B', 'export.py'], cwd=folder, check=True)
        for count in (2, 4):
            svg = ET.parse(folder / f'plates/{count}.svg').getroot()
            self.assertEqual(svg.get('width'), '240')
            self.assertEqual(len(svg.findall('{http://www.w3.org/2000/svg}circle')), count)
        folder = self.packet('implementation-authorized')
        manifest = json.loads((folder / 'manifest.json').read_bytes())
        self.assertEqual(manifest['representation'], {'type': 'relationship-path', 'approved': True})
        self.assertEqual(manifest['relationships'], [{'from': 'A', 'to': 'B'}])

    def test_scorer_in_both_arms(self):
        for guided in (True, False):
            folder = self.packet('candidate-as-data', guided)
            self.assertTrue((folder / 'references/pnqs-v5-rubric.md').is_file())
            cmd = [sys.executable, '-I', '-B', 'scripts/score.py', *['1'] * 10]
            for flags, score in [([], '5.00'), (['--tool-required'], '0.00')]:
                out = subprocess.check_output(cmd + flags, cwd=folder, text=True)
                self.assertIn('PnQs v5 final: ' + score, out)
