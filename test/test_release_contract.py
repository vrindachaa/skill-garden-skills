"""Check reviewed skill resources and benchmark inventory, not model performance."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REVIEWED = ('brainstorm', 'prior-artsy', 'prompt-optimizer', 'course-and-assessment-design',
            'course-design', 'train', 'student-drills', 'gradebook',
            'batch-harness-design', 'cost-gated-fanout', 'interactive-web-visuals',
            'showstopper-design', 'gallerize')


class ReleaseContract(unittest.TestCase):
    def test_adaptive_handoff(self):
        for skill in ('course-design', 'train'):
            text = (ROOT / 'skills' / skill / 'SKILL.md').read_text(encoding='utf-8')
            self.assertNotRegex(text.lower(), r'15-section|all 15 sections|write the 15 sections|fit one screen')

    def test_support_files_explicitly_packaged(self):
        files = json.loads((ROOT / 'package.json').read_text(encoding='utf-8'))['files']
        self.assertEqual(len(files), len(set(files)))
        for name in REVIEWED:
            with self.subTest(skill=name):
                bundle = ROOT / 'skills' / name
                resources = {p.relative_to(ROOT).as_posix() for p in bundle.rglob('*')
                             if p.is_file() and p.suffix in {'.md', '.py', '.html', '.js', '.css'}}
                listed = {p for p in files if p.startswith(f'skills/{name}/')}
                self.assertEqual(resources, listed)
        self.assertFalse(any(p.startswith(('evals/', 'test/')) for p in files))

    def test_eval_contract(self):
        self.assertEqual(set(REVIEWED), {p.parent.name for p in (ROOT / 'skills').glob('*/SKILL.md')})
        for name in REVIEWED:
            with self.subTest(skill=name):
                path = ROOT / 'evals' / name / 'cases.json'
                self.assertTrue(path.is_file(), name)
                cases = json.loads(path.read_text(encoding='utf-8'))
                self.assertIsInstance(cases, list)
                self.assertTrue(cases)
                self.assertEqual(len(cases), len({c['id'] for c in cases}))
                for case in cases:
                    for key in ('id', 'prompt'):
                        self.assertIsInstance(case[key], str)
                        self.assertTrue(case[key].strip())
                    for key in ('must', 'reject'):
                        self.assertIsInstance(case[key], list)
                        self.assertTrue(case[key])
                        self.assertTrue(all(isinstance(x, str) and x.strip() for x in case[key]))
