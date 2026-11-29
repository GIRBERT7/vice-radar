import unittest
from agents.license_review import classify
from scripts.clip_license_scan import scan

class LicenseTests(unittest.TestCase):
    def test_cc_is_not_approval(self):
        r=classify({"license":"CC BY 4.0"})
        self.assertEqual(r["license_status"],"cc_candidate")
        self.assertEqual(r["reuse_permission"],"pending")
        self.assertFalse(r["publication_allowed"])
    def test_unknown(self):
        self.assertEqual(classify({})["license_status"],"unknown_or_restricted")
    def test_lookup_failure(self):
        def lookup(url): raise RuntimeError("unavailable")
        r=scan([{"url":"https://example.com"}],lookup)
        self.assertEqual(r["results"][0]["lookup_status"],"failed")
        self.assertFalse(r["publication_allowed"])
