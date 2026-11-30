"""
Unit Tests for SafeHaven Live Heavy Rain Forecasting & Compound Disaster Alerts
"""

import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.live_weather import (
    build_live_weather_bulletins,
    classify_rainfall_alert,
    enrich_zones_with_weather,
    evaluate_compound_disaster,
    fetch_live_weather_batch,
)


class TestLiveWeatherForecasting(unittest.TestCase):

    def test_imd_rainfall_classification_thresholds(self):
        self.assertEqual(classify_rainfall_alert(10.0, 2.0)["level"], "Normal / Light")
        self.assertEqual(classify_rainfall_alert(30.0, 6.0)["level"], "Moderate Rain")
        self.assertEqual(classify_rainfall_alert(75.0, 12.0)["level"], "Heavy Rain")
        self.assertEqual(classify_rainfall_alert(140.0, 22.0)["level"], "Very Heavy Rain")
        self.assertEqual(classify_rainfall_alert(220.0, 40.0)["level"], "Extremely Heavy Rain")
        # Hourly cloudburst trigger even if 24h sum is lower
        self.assertEqual(classify_rainfall_alert(55.0, 55.0)["level"], "Extremely Heavy Rain")

    def test_compound_disaster_escalation(self):
        zone = {
            "id": "UTK-TEST",
            "name": "Test Hill Slope",
            "state": "Uttarakhand",
            "disaster_type": "Landslide",
            "status": "Yellow Alert",
            "hazard": "Slope Instability",
        }
        weather = {
            "forecast_24h_mm": 130.0,
            "peak_hourly_mm": 32.0,
            "wind_kmh": 25.0,
            "temp_c": 22.0,
        }
        result = evaluate_compound_disaster(zone, weather)
        self.assertEqual(result["effective_status"], "Red Alert")
        self.assertTrue(result["escalated"])
        self.assertIn("Landslide & Debris Mudflow Trigger", result["triggered_hazards"])

    def test_enrich_and_bulletins(self):
        zones = [
            {
                "id": "Z1",
                "name": "Mumbai Lowlands",
                "state": "Maharashtra",
                "disaster_type": "Flood",
                "status": "Orange Alert",
                "hazard": "Urban Flooding",
                "lat": 19.07,
                "lon": 72.87,
            }
        ]
        weather_by_id = {
            "Z1": {
                "live_rain_now_mm": 18.5,
                "forecast_24h_mm": 165.0,
                "forecast_72h_mm": 280.0,
                "peak_hourly_mm": 35.0,
                "rain_prob_max": 95,
                "wind_kmh": 42.0,
                "temp_c": 26.0,
                "hourly_times": ["2026-11-30T10:00"],
                "hourly_precip": [18.5],
                "hourly_prob": [95],
            }
        }
        enriched = enrich_zones_with_weather(zones, weather_by_id)
        self.assertEqual(enriched[0]["effective_status"], "Red Alert")
        self.assertEqual(enriched[0]["rain_alert_level"], "Very Heavy Rain")

        bulletins = build_live_weather_bulletins(enriched, limit=5)
        self.assertEqual(len(bulletins), 1)
        self.assertIn("Very Heavy Rain", bulletins[0]["headline"])
        self.assertIn("Flash Flood & River Overflow Warning", bulletins[0]["impact"])

    def test_offline_fallback_when_network_unavailable(self):
        zones = [
            {
                "id": "Z-OFF",
                "name": "Guwahati",
                "state": "Assam",
                "disaster_type": "Flood",
                "status": "Red Alert",
                "lat": 26.14,
                "lon": 91.73,
            }
        ]
        with patch("urllib.request.urlopen", side_effect=OSError("Network unreachable")):
            weather_by_id, meta = fetch_live_weather_batch(zones)
        self.assertEqual(meta["source"], "offline_fallback")
        self.assertIn("Z-OFF", weather_by_id)
        self.assertGreater(weather_by_id["Z-OFF"]["forecast_24h_mm"], 0.0)


if __name__ == "__main__":
    unittest.main()
