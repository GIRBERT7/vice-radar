import unittest
from agents.scriptwriter import build_brief
from agents.seo import metadata

class ContentTests(unittest.TestCase):
    def test_unverified(self):
        for fn in (build_brief, metadata):
            with self.assertRaises(ValueError):
                fn({"topic":"Rumor"})
    def test_reviewed(self):
        topic={"topic":"Detalle de prueba","verification":"verified","sources":["https://example.com"],"evidence":"Fixture"}
        self.assertEqual(build_brief(topic)["duration_seconds"],45)
        self.assertTrue(metadata(topic)["approval_required"])
