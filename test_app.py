import os
import tempfile
import unittest

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()

from app import can_donate, eligible


class BloodTests(AppCase):
    def test_compatibility(self):
        self.assertTrue(can_donate("O-", "A+"))
        self.assertFalse(can_donate("A+", "O-"))
        self.assertTrue(can_donate("A+", "AB+"))

    def test_recent_donor_not_eligible(self):
        donor = {"last_donation": "2026-11-20"}
        self.assertFalse(eligible(donor))

    def test_fulfill_matches_eligible_donor(self):
        r = self.c.post("/requests/1/fulfill")
        self.assertEqual(r.status_code, 302)
        self.assertIn(b"fulfilled", self.c.get("/t/requests/").data)

    def test_fulfill_uses_universal_donor_when_needed(self):
        # Request 1 needs A+. The A+ donor donated recently, but the eligible
        # O- donor is compatible, so the match must fall back to O-.
        self.c.post("/requests/1/fulfill")
        self.assertIn(b"Aline Uwase", self.c.get("/t/donations/").data)
        self.assertIn(b"Wait", self.c.get("/donors/2").data)

    def test_donor_profile_shows_wait(self):
        r = self.c.get("/donors/2")
        self.assertIn(b"Wait", r.data)
