import unittest
from agents import researcher
from scripts.clip_discovery import candidate, discover

class ClipDiscoveryTests(unittest.TestCase):
    def test_valid_metadata(self):
        x=candidate({"id":"AbCdEf123_0","title":"GTA VI gameplay bug","channel":"Creator"}, "glitches")
        self.assertEqual(x["url"], "https://www.youtube.com/watch?v=AbCdEf123_0")
        self.assertEqual(x["reuse_permission"], "pending")
        self.assertFalse(x["publication_allowed"])

    def test_reject_malformed_metadata(self):
        self.assertIsNone(candidate({"id":"bad","title":"fake"},"test"))
        self.assertIsNone(candidate({"id":"AbCdEf123_0","title":""},"test"))

    def test_deduplicates_queries(self):
        def search(query):
            return {"entries":[{"id":"AbCdEf123_0","title":"GTA VI bug","channel":"Player"}]}
        report=discover(search=search,queries=["bugs","funny"])
        self.assertEqual(len(report["candidates"]), 1)
        self.assertEqual(report["search_diagnostics"][1]["new_candidates"], 0)

    def test_empty_search_is_not_success(self):
        report=discover(search=lambda _:{"entries":[]},queries=["bugs"])
        self.assertEqual(report["status"], "no_candidates_found")
        self.assertEqual(report["search_diagnostics"][0]["status"], "no_search_results")

    def test_search_failure_recorded(self):
        def broken(_): raise RuntimeError("unavailable")
        report=discover(search=broken,queries=["bugs"])
        self.assertEqual(report["errors"][0]["error_type"],"RuntimeError")
        self.assertFalse(report["publication_allowed"])

if __name__=="__main__":
    unittest.main()
