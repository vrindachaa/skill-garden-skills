"""Regression checks for orchestration configuration and skill boundaries."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ('batch-harness-design', 'cost-gated-fanout', 'interactive-web-visuals')


class OperationsContract(unittest.TestCase):
    def test_project_config_contract_is_shared_by_orchestration_skills(self):
        harness = (ROOT / 'skills/batch-harness-design/SKILL.md').read_text(encoding='utf-8')
        cost = (ROOT / 'skills/cost-gated-fanout/SKILL.md').read_text(encoding='utf-8')
        contract = '## Optional project configuration'
        self.assertIn(contract, harness)
        self.assertIn(contract, cost)
        section = lambda text: text.split(contract, 1)[1].split('\n## Define the unit', 1)[0] if '\n## Define the unit' in text else text.split(contract, 1)[1].split('\n## Price the real route', 1)[0]
        self.assertEqual(section(harness), section(cost))
        for term in ('defaults', 'conflict', 'billing', 'authorization', 'concurrency', 'retry'):
            self.assertIn(term, section(harness).lower())
        self.assertIn('```md', section(harness))

    def test_recovery_billing_and_visual_boundaries(self):
        harness = (ROOT / 'skills/batch-harness-design/SKILL.md').read_text(encoding='utf-8').lower()
        cost = (ROOT / 'skills/cost-gated-fanout/SKILL.md').read_text(encoding='utf-8').lower()
        visual = (ROOT / 'skills/interactive-web-visuals/SKILL.md').read_text(encoding='utf-8').lower()
        for text in (harness, cost):
            self.assertIn('repetition alone does not prove permanence', text)
        self.assertIn('approval', cost)
        self.assertIn('shared state', cost)
        self.assertIn('showstopper-design', visual)
        self.assertIn('gallerize', visual)
        for term in ('computed style', 'negative', 'reduced-motion', 'keyboard', 'export', 'accessibility'):
            self.assertIn(term, visual)
        self.assertIn('web rendering and verification only', visual)

    def test_eval_cases_have_required_shape(self):
        for name in SKILLS:
            with self.subTest(skill=name):
                cases = json.loads((ROOT / 'evals' / name / 'cases.json').read_text(encoding='utf-8'))
                self.assertTrue(cases)
                for case in cases:
                    self.assertTrue(case['id'].strip())
                    self.assertTrue(case['prompt'].strip())
                    for key in ('must', 'reject'):
                        self.assertTrue(case[key])
                        self.assertTrue(all(isinstance(item, str) and item.strip() for item in case[key]))
