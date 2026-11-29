"""
SafeHaven Command Line Interface: Disaster Management Optimization Engine
==========================================================================
Interactive terminal tool for incident commanders and field planners.
Aligned with SDG 11 (Sustainable Cities) & SDG 13 (Climate Action).
"""

import sys
import os

# Add parent path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from core.dm_engine import (
    ClimateHazardSimulator,
    ResilientEvacuationNetwork,
    ShelterAllocationOptimizer,
    ReliefResourceOptimizer,
    DispatchSecurityVerifier
)

def print_banner():
    print("=" * 70)
    print("  🛡️  SAFEHAVEN: DISASTER MANAGEMENT & EMERGENCY OPTIMIZATION")
    print("  Alignment: SDG 11 (Resilient Cities) | SDG 13 (Climate Action)")
    print("=" * 70)

def demo_evacuation_routing():
    print("\n--- [1] DYNAMIC SAFE EVACUATION ROUTING ---")
    nodes = ["Zone_Coastal", "Junction_Alpha", "Junction_Beta", "Shelter_Highground"]
    net = ResilientEvacuationNetwork(nodes)
    net.add_corridor("Zone_Coastal", "Junction_Alpha", 3.0, 1000, hazard_risk=0.88)
    net.add_corridor("Zone_Coastal", "Junction_Beta", 5.0, 1500, hazard_risk=0.15)
    net.add_corridor("Junction_Alpha", "Shelter_Highground", 4.0, 1000, hazard_risk=0.20)
    net.add_corridor("Junction_Beta", "Shelter_Highground", 4.0, 1200, hazard_risk=0.10)

    cost, path, telemetry = net.compute_safe_optimal_path("Zone_Coastal", "Shelter_Highground")
    print(f"Optimal Evacuation Corridor: {' -> '.join(path)}")
    print(f"Total Transit Distance: {telemetry['total_distance_km']} km")
    print(f"Max Inundation Risk: {telemetry['peak_hazard_risk'] * 100}%")
    print(f"Minimum Bottleneck Flow: {telemetry['bottleneck_capacity_per_hr']} evacuees/hr")

def demo_shelter_allocation():
    print("\n--- [2] VULNERABILITY-WEIGHTED SHELTER ALLOCATION ---")
    danger_zones = {
        "Zone_A_Waterfront": {"population": 400, "vulnerability": 0.9},
        "Zone_B_Downtown": {"population": 300, "vulnerability": 0.4}
    }
    shelters = {
        "Shelter_Civic": {"capacity": 500},
        "Shelter_College": {"capacity": 300}
    }
    dist = {
        "Zone_A_Waterfront": {"Shelter_Civic": 3.0, "Shelter_College": 6.0},
        "Zone_B_Downtown": {"Shelter_Civic": 2.0, "Shelter_College": 2.5}
    }
    res = ShelterAllocationOptimizer.allocate_shelters(danger_zones, shelters, dist)
    print(f"Total Evacuated: {res['total_evacuated']} / {res['total_demand']}")
    print(f"Displacement Person-km: {res['total_person_km_displaced']} person-km")
    for s, allocs in res["assignments"].items():
        print(f"• {s} Occupancy:")
        for a in allocs:
            print(f"   - {a['evacuee_count']} from {a['zone_id']} ({a['distance_km']} km)")

def demo_airdrop_knapsack():
    print("\n--- [3] AIRLIFT EMERGENCY LOGISTICS (KNAPSACK) ---")
    items = [
        {"id": "W", "name": "Purification Units", "weight_kg": 40.0, "volume_m3": 0.25, "survival_utility_score": 180, "qty": 10},
        {"id": "M", "name": "Trauma Surgical Kits", "weight_kg": 15.0, "volume_m3": 0.15, "survival_utility_score": 190, "qty": 15},
        {"id": "R", "name": "Ration Crates", "weight_kg": 30.0, "volume_m3": 0.35, "survival_utility_score": 100, "qty": 20}
    ]
    res = ReliefResourceOptimizer.optimize_airdrop_payload(items, max_weight_kg=500.0, max_volume_m3=3.5)
    print(f"Gross Payload Weight: {res['payload_weight_kg']} kg ({res['weight_utilization_pct']}%)")
    print(f"Gross Cargo Volume: {res['payload_volume_m3']} m³ ({res['volume_utilization_pct']}%)")
    print(f"Total Survival Utility Delivered: {res['total_survival_utility']}")
    print(f"Manifest: {res['selected_manifest']}")

def demo_dispatch_verification():
    print("\n--- [4] MULTI-AGENCY DISPATCH VERIFICATION (CRT) ---")
    orders = [(4, 11), (9, 13), (15, 17)]
    valid, token, msg = DispatchSecurityVerifier.verify_dispatch_order(orders)
    print(f"Multi-Agency Order Validation: {valid}")
    print(f"Authenticated Master Token: {token}")

def main():
    print_banner()
    while True:
        print("\nSelect Operational Module:")
        print("[1] Dynamic Evacuation Routing")
        print("[2] Vulnerability-Weighted Shelter Allocation")
        print("[3] Emergency Airlift Payload Optimization")
        print("[4] Multi-Agency Cryptographic Dispatch Verification")
        print("[5] Run All System Demonstrations")
        print("[6] Exit")
        choice = input("\nEnter choice (1-6): ").strip()

        if choice == "1":
            demo_evacuation_routing()
        elif choice == "2":
            demo_shelter_allocation()
        elif choice == "3":
            demo_airdrop_knapsack()
        elif choice == "4":
            demo_dispatch_verification()
        elif choice == "5":
            demo_evacuation_routing()
            demo_shelter_allocation()
            demo_airdrop_knapsack()
            demo_dispatch_verification()
        elif choice == "6":
            print("SafeHaven Session Ended.")
            break
        else:
            print("Invalid choice, please select 1-6.")

if __name__ == "__main__":
    main()
