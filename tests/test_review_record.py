import tempfile
import unittest
from pathlib import Path
from agents.review_record import review_record,matches_video

class ReviewTests(unittest.TestCase):
    def test_changed_video_invalidates_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"video.mp4"
            p.write_bytes(b"first")
            r=review_record(p,{"technical_status":"PASS"})
            self.assertTrue(matches_video(r,p))
            self.assertFalse(r["publication_allowed"])
            self.assertFalse(r["human_approval"])
            p.write_bytes(b"second")
            self.assertFalse(matches_video(r,p))
