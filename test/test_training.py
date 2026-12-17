"""Training packet contract checks; no model calls or student data."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TrainingContract(unittest.TestCase):
    def test_adaptive_evidence_and_signed_provenance(self):
        design = (ROOT / 'skills/course-design/SKILL.md').read_text(encoding='utf-8')
        syllabus = (ROOT / 'skills/course-design/templates/SYLLABUS.md').read_text(encoding='utf-8')
        exam = (ROOT / 'skills/course-design/templates/EXAM.md').read_text(encoding='utf-8')
        self.assertIn('no fixed section count', design)
        self.assertIn('Evidence contract', syllabus)
        self.assertIn('Disclosed must-pass', exam)
        self.assertIn('never a must-pass', exam)
        self.assertIn('invalidat', syllabus.lower())
        self.assertIn('estimated_cost_usd', design)

    def test_all_requested_eval_cases_are_valid(self):
        for skill in ('course-design', 'train', 'gradebook', 'student-drills'):
            with self.subTest(skill=skill):
                cases = json.loads((ROOT / 'evals' / skill / 'cases.json').read_text(encoding='utf-8'))
                self.assertTrue(cases)
                for c in cases:
                    self.assertTrue(c['id'].strip() and c['prompt'].strip())
                    for key in ('must', 'reject'):
                        self.assertTrue(c[key])
                        self.assertTrue(all(isinstance(x, str) and x.strip() for x in c[key]))

    def test_training_keeps_learning_installation_and_resume_separate(self):
        train = (ROOT / 'skills/train/SKILL.md').read_text(encoding='utf-8')
        drills = (ROOT / 'skills/student-drills/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('Resume existing coursework', train)
        self.assertIn('Installation is not learning', (ROOT / 'skills/course-design/templates/SYLLABUS.md').read_text(encoding='utf-8'))
        self.assertIn('Baseline comparability and recovery', drills)
        self.assertIn('never duplicate a live run', drills)


if __name__ == '__main__':
    unittest.main()
