import unittest
from agents.researcher import allowed
from agents.verifier import review_candidate

class ResearchTests(unittest.TestCase):
    def test_source_allowlist(self):
        self.assertTrue(allowed("https://www.rockstargames.com/VI"))
        self.assertFalse(allowed("https://rockstargames.com.example.org/"))
    def test_url_is_not_verification(self):
        result = review_candidate({"sources":["https://www.rockstargames.com/VI"],"verification":"verified"})
        self.assertEqual(result["verification"],"pending")
    def test_missing_source(self):
        self.assertEqual(review_candidate({})["verification"],"rejected")
