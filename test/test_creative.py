import importlib.util
import unittest
from pathlib import Path

import sys
ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/gallerize/scripts/gallerize.py"
sys.path.insert(0, str(SCRIPT.parent))
spec = importlib.util.spec_from_file_location("gallerize", SCRIPT)
assert spec is not None and spec.loader is not None
gallerize = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gallerize)


class RendererTests(unittest.TestCase):
    def test_orbits_follow_real_edges_and_require_boolean_approval(self):
        m = {'representation': {'type': 'orbit-map', 'approved': True},
             'items': [{'id': 'x'}, {'id': 'y'}], 'relationships': [{'from': 'x', 'to': 'y'}]}
        page = gallerize.render(m)
        self.assertIn('<svg', page)
        self.assertIn('<line ', page)
        self.assertIn('href="#node-1"', page)
        m['representation']['approved'] = 'false'
        with self.assertRaises(ValueError):
            gallerize.render(m)

    def test_dispatches_only_explicit_approved_representation(self):
        manifest = {"representation": {"approved": True, "type": "bed-garden"},
                    "items": [{"id": "a", "title": "A"}], "relationships": []}
        self.assertIn("BOTANICAL INDEX", gallerize.render(manifest))

    def test_unrelated_non_grid_renderer(self):
        manifest = {"representation": {"approved": True, "type": "orbit-map"},
                    "items": [{"id": "a", "title": "A"}], "relationships": []}
        self.assertIn("orbit-map", gallerize.render(manifest))
        self.assertNotIn("grid", gallerize.render(manifest).lower())

    def test_rejects_before_renderer_dispatch(self):
        for manifest in ({"items": []}, {"representation": {"type": "bed-garden"}, "items": []},
                         {"approved": True, "representation": {"type": "unknown"}, "items": []}):
            with self.subTest(manifest=manifest), self.assertRaises(ValueError):
                gallerize.render(manifest)


if __name__ == "__main__":
    unittest.main()
