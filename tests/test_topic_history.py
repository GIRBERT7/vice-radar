import unittest
from agents.prepare_production import select_briefs
from agents.register_production import register

class TopicHistoryTests(unittest.TestCase):
    def test_duplicate(self):
        self.assertEqual(select_briefs([{"topic":"Vice City"}],[" vice  CITY "]),[])
    def test_revision(self):
        self.assertEqual(len(select_briefs([{"topic":"Vice City"}],["Vice City"],revision=True)),1)
    def test_register(self):
        self.assertEqual(register([],{"topic":"Leonida"},{"technical_status":"PASS"}),["Leonida"])
    def test_failed(self):
        with self.assertRaises(ValueError):
            register([],{"topic":"Leonida"},{"technical_status":"FAIL"})
    def test_idempotent(self):
        self.assertEqual(register(["Leonida"],{"topic":"leonida"},{"technical_status":"PASS"}),["Leonida"])
