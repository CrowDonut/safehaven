"""
Unit Tests for SafeHaven Disaster Management Optimization Engine
Testing real-world operational compliance, invariants, and edge cases.
"""

import unittest
import sys
import os

# Add parent directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.dm_engine import (
    ClimateHazardSimulator,
    ResilientEvacuationNetwork,
    ShelterAllocationOptimizer,
    ReliefResourceOptimizer,
    DispatchSecurityVerifier
)

class TestSafeHavenEngine(unittest.TestCase):

    def test_climate_hazard_spread(self):
        grid = ClimateHazardSimulator.simulate_hazard_spread(
            grid_size=8,
            hazard_sources=[(0, 0)],
            hazard_type="Flash Flood",
            wind_direction=(1, 1),
            propagation_rate=1.2,
            time_steps=5
        )
        self.assertEqual(len(grid), 5)
        # Hazard source should remain high
        self.assertGreaterEqual(grid[-1][0][0], 0.9)
        # Propagation should reach neighboring cells
        self.assertGreater(grid[-1][1][1], 0.0)

    def test_evacuation_routing_and_hazard_avoidance(self):
        nodes = ["Zone_Coastal", "Junction_Central", "Safe_Shelter_Alpha", "Safe_Shelter_Beta"]
        net = ResilientEvacuationNetwork(nodes)
        
        # Route 1: Short but flooded
        net.add_corridor("Zone_Coastal", "Safe_Shelter_Alpha", length_km=5.0, capacity_per_hr=500, hazard_risk=0.99)
        # Route 2: Longer but safe
        net.add_corridor("Zone_Coastal", "Junction_Central", length_km=4.0, capacity_per_hr=1000, hazard_risk=0.05)
        net.add_corridor("Junction_Central", "Safe_Shelter_Beta", length_km=4.0, capacity_per_hr=1000, hazard_risk=0.10)

        # Cost and path to Beta
        cost, path, telemetry = net.compute_safe_optimal_path("Zone_Coastal", "Safe_Shelter_Beta")
        self.assertEqual(path, ["Zone_Coastal", "Junction_Central", "Safe_Shelter_Beta"])
        self.assertTrue(telemetry["is_viable"])
        self.assertLess(telemetry["peak_hazard_risk"], 0.20)

    def test_shelter_allocation_equity(self):
        danger_zones = {
            "Z1_Slum_Waterfront": {"population": 300, "vulnerability": 0.95},
            "Z2_Suburbs": {"population": 200, "vulnerability": 0.40}
        }
        shelters = {
            "Shelter_North": {"capacity": 250},
            "Shelter_East": {"capacity": 300}
        }
        dist = {
            "Z1_Slum_Waterfront": {"Shelter_North": 3.0, "Shelter_East": 8.0},
            "Z2_Suburbs": {"Shelter_North": 4.0, "Shelter_East": 2.0}
        }
        result = ShelterAllocationOptimizer.allocate_shelters(danger_zones, shelters, dist)
        self.assertTrue(result["is_fully_covered"])
        self.assertEqual(result["total_evacuated"], 500)
        self.assertEqual(len(result["unallocated_population"]), 0)

    def test_multidimensional_airdrop_knapsack(self):
        items = [
            {"id": "W1", "name": "Purification Tablets", "weight_kg": 5.0, "volume_m3": 0.05, "survival_utility_score": 100, "qty": 10},
            {"id": "M1", "name": "Field Trauma Surgery Kit", "weight_kg": 15.0, "volume_m3": 0.20, "survival_utility_score": 150, "qty": 5},
            {"id": "F1", "name": "Emergency Rations Crate", "weight_kg": 25.0, "volume_m3": 0.35, "survival_utility_score": 80, "qty": 10}
        ]
        result = ReliefResourceOptimizer.optimize_airdrop_payload(items, max_weight_kg=100.0, max_volume_m3=1.0)
        self.assertGreater(result["total_survival_utility"], 0)
        self.assertLessEqual(result["payload_weight_kg"], 100.0)
        self.assertLessEqual(result["payload_volume_m3"], 1.0)

    def test_dispatch_authentication_crt(self):
        # 3 Command Bases co-signing an order
        # Secret X = 328, mod = (5, 7, 11)
        # 328 % 5 = 3, 328 % 7 = 6, 328 % 11 = 9
        secrets = [(3, 5), (6, 7), (9, 11)]
        valid, token, msg = DispatchSecurityVerifier.verify_dispatch_order(secrets)
        self.assertTrue(valid)
        self.assertEqual(token, 328 % (5 * 7 * 11))

    def test_safety_invariants(self):
        safe, violations = DispatchSecurityVerifier.check_evacuation_safety_invariants(
            route_status={"id": "R4", "hazard_risk": 0.92},
            shelter_status={"name": "Stadium Safehouse", "capacity": 500, "current_occupancy": 480},
            evacuee_count=50
        )
        self.assertFalse(safe)
        self.assertEqual(len(violations), 2)

if __name__ == "__main__":
    unittest.main()
