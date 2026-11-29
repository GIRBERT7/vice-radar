import unittest
from agents.researcher import OfficialLinks
from agents.editorial_pipeline import run
from agents.prepare_production import prepare
from agents.production_history import manifest

class IntegratedTests(unittest.TestCase):
    def test_official_links(self):
        p=OfficialLinks("https://www.rockstargames.com/newswire")
        p.feed('<a href="/VI">GTA VI</a><a href="https://example.org">GTA VI rumor</a>')
        self.assertEqual(len(p.results),1)
        self.assertEqual(p.results[0]["verification"],"pending")

    def test_empty_queue(self):
        q=run([],[])
        self.assertEqual(q["briefs"],[])
        self.assertFalse(q["publication_allowed"])

    def test_reviewed_bridge(self):
        q=run([], [{"topic":"Tema de prueba","sources":["https://www.rockstargames.com/VI"],"evidence":["Texto de prueba."],"verification":"verified"}])
        plan=prepare(q["briefs"][0])
        self.assertEqual(len(plan["scenes"]),3)
        self.assertFalse(plan["publication_allowed"])

    def test_manifest_never_authorizes_publication(self):
        r=manifest({"video_sha256":"a"*64,"technical_status":"PASS","publication_allowed":True},123)
        self.assertFalse(r["publication_allowed"])

    def test_unreviewed_rejected(self):
        with self.assertRaises(ValueError):
            prepare({"status":"pending","evidence":["test"]})
