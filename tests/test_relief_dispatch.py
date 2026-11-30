"""
Unit Tests for SafeHaven State Relief Force Directory & SOS Email Dispatch
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.pan_india_data import ALL_INDIA_DISASTER_ZONES
from core.relief_dispatch import (
    build_sos_dispatch_email,
    get_relief_authority,
    load_sos_queue,
    save_sos_queue,
)


class TestReliefDispatch(unittest.TestCase):

    def test_all_dataset_states_have_relief_authority(self):
        states = set(z["state"] for z in ALL_INDIA_DISASTER_ZONES)
        for state in states:
            auth = get_relief_authority(state)
            self.assertIn("@", auth["email"])
            self.assertTrue(auth["agency"])
            self.assertTrue(auth["ndrf"])

    def test_build_sos_dispatch_email_and_mailto(self):
        ticket = {
            "id": "SOS-IN-777",
            "state": "Odisha",
            "district": "Puri",
            "zone_name": "Puri & Konark Coastal Belt",
            "disaster_type": "Cyclone / Heavy Winds",
            "landmark": "Near Puri Beach Road",
            "people": 6,
            "need": "Inflatable rescue boat, drinking water",
            "phone": "+91 98610 12345",
            "caller_name": "Subhashish Nayak",
        }
        zone = next(z for z in ALL_INDIA_DISASTER_ZONES if z["id"] == "ODI-01")
        dispatch = build_sos_dispatch_email(ticket, zone)

        self.assertEqual(dispatch["to"], "seoc.osdma@odisha.gov.in")
        self.assertIn("SOS-IN-777", dispatch["subject"])
        self.assertIn("Odisha", dispatch["subject"])
        self.assertTrue(dispatch["mailto_url"].startswith("mailto:seoc.osdma@odisha.gov.in?"))
        self.assertIn("OSDMA Multi-Purpose Cyclone Sanctuary", dispatch["body"])

    def test_sos_queue_persistence(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            qpath = os.path.join(tmpdir, "sos_queue.json")
            sample = [{"id": "SOS-1", "state": "Assam", "people": 4}]
            save_sos_queue(qpath, sample)
            loaded = load_sos_queue(qpath, [])
            self.assertEqual(loaded, sample)


if __name__ == "__main__":
    unittest.main()
