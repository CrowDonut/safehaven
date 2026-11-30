"""
Unit Tests for SafeHaven Live Disaster Intelligence (GDACS, ReliefWeb, Resource Needs)
"""

import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.live_disasters import (
    compute_zone_resource_needs,
    fetch_gdacs_live_events,
    fetch_reliefweb_india_disasters,
)


class TestLiveDisasters(unittest.TestCase):

    def test_gdacs_offline_fallback(self):
        with patch("urllib.request.urlopen", side_effect=OSError("Offline")):
            events, meta = fetch_gdacs_live_events()
        self.assertEqual(meta["source"], "gdacs_fallback")
        self.assertGreater(len(events), 0)
        self.assertIn("title", events[0])

    def test_reliefweb_offline_fallback(self):
        with patch("urllib.request.urlopen", side_effect=OSError("Offline")):
            events, meta = fetch_reliefweb_india_disasters()
        self.assertEqual(meta["source"], "reliefweb_fallback")
        self.assertGreater(len(events), 0)

    def test_compute_zone_resource_needs_ranking(self):
        zones = [
            {"id": "Z1", "name": "Low Zone", "district": "D1", "state": "S1", "disaster_type": "Flood", "status": "Yellow Alert", "pop_at_risk": 5000, "shelter_cap": 6000, "shelter_free": 4000, "forecast_24h_mm": 10.0, "wind_kmh": 12.0},
            {"id": "Z2", "name": "Critical Zone", "district": "D2", "state": "S2", "disaster_type": "Cyclone", "status": "Red Alert", "pop_at_risk": 80000, "shelter_cap": 10000, "shelter_free": 2000, "forecast_24h_mm": 180.0, "wind_kmh": 140.0},
        ]
        needs = compute_zone_resource_needs(zones)
        self.assertEqual(needs[0]["id"], "Z2")
        self.assertEqual(needs[0]["water_liters"], 240000)
        self.assertEqual(needs[0]["shelter_gap"], 70000)
        self.assertGreater(needs[0]["urgency_score"], needs[1]["urgency_score"])


if __name__ == "__main__":
    unittest.main()
