import unittest
from agents.community_manager import select_topics

class EditorialTests(unittest.TestCase):
    def test_unverified_rejected(self):
        self.assertEqual(select_topics([{"topic":"Rumor","verification":"pending","sources":[]}]), [])
    def test_rank_and_deduplicate(self):
        a={"topic":"A","verification":"verified","sources":["https://example.com"],"interest":5}
        b=dict(a,topic="B",interest=9)
        self.assertEqual([x["topic"] for x in select_topics([a,b,b])],["B","A"])

if __name__ == "__main__":
    unittest.main()
