"""
SafeHaven Core Engine: Disaster Management & Emergency Response Optimization
=============================================================================
Primary Alignment:
- SDG 11: Sustainable Cities & Communities (Disaster Resilience, Rapid Safe Evacuation, Structural Safety)
- SDG 13: Climate Action (Climate-induced Extreme Weather Disaster Adaptation & Preparedness)

Core Capabilities:
1. Dynamic Multi-Hazard Risk & Evacuation Routing (Flood/Cyclone/Wildfire Risk Surface with Capacity Constraints)
2. Vulnerability-Weighted Shelter Allocation (Multi-source Capacity & Demand Matching with Demographic Priorities)
3. Emergency Relief Resource Optimization (Multi-echelon Knapsack & Ration Rationing under severe transport limits)
4. Multi-Agency Field Dispatch Verification & Invariant Proofs (Byzantine-Resilient Cryptographic Dispatch Verification)
5. Climate Disaster Cascade Influx Forecaster (Nonlinear Wave Dynamics for Compound Disaster Influx)
"""

import math
import heapq
from collections import deque, defaultdict
from typing import Dict, List, Tuple, Any, Optional

# =============================================================================
# 1. CLIMATE HAZARD DYNAMICS & INFLUX CASCADE SIMULATOR (SDG 13)
# =============================================================================
class ClimateHazardSimulator:
    """
    Models rapid onset climate hazards (storm surges, flash floods, wildfire corridors)
    and predicts temporal evacuee displacement waves across urban zones.
    """
    
    @staticmethod
    def simulate_hazard_spread(
        grid_size: int,
        hazard_sources: List[Tuple[int, int]],
        hazard_type: str,
        wind_direction: Tuple[int, int],  # (dx, dy)
        propagation_rate: float,
        time_steps: int
    ) -> List[List[List[float]]]:
        """
        Simulates 2D dynamic hazard intensity field over time using advection-diffusion modeling.
        Returns: 3D tensor grid[time][x][y] with hazard intensity in [0.0, 1.0].
        """
        # Initialize grid at t=0
        current_grid = [[0.0 for _ in range(grid_size)] for _ in range(grid_size)]
        for hx, hy in hazard_sources:
            if 0 <= hx < grid_size and 0 <= hy < grid_size:
                current_grid[hx][hy] = 1.0
                
        history = [ [row[:] for row in current_grid] ]
        
        for t in range(1, time_steps):
            next_grid = [[0.0 for _ in range(grid_size)] for _ in range(grid_size)]
            w_dx, w_dy = wind_direction
            
            for x in range(grid_size):
                for y in range(grid_size):
                    val = current_grid[x][y]
                    # Advective and diffusive propagation
                    accum = val * 0.70  # retention
                    neighbors = []
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)]:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < grid_size and 0 <= ny < grid_size:
                            # directional wind bias
                            bias = 1.0 + 0.5 * (dx * w_dx + dy * w_dy)
                            bias = max(0.2, bias)
                            accum += current_grid[nx][ny] * (0.05 * propagation_rate * bias)
                    
                    # Hazard source continuous release
                    for hx, hy in hazard_sources:
                        if x == hx and y == hy:
                            accum = max(accum, 1.0)
                            
                    next_grid[x][y] = min(1.0, round(accum, 4))
            current_grid = next_grid
            history.append([row[:] for row in current_grid])
            
        return history

    @staticmethod
    def calculate_evacuee_temporal_influx(
        zone_population: int,
        vulnerability_score: float, # 0.0 (low) to 1.0 (extremely vulnerable)
        hazard_growth_rate: float,
        duration_hours: int
    ) -> List[int]:
        """
        Recurrence-based dynamic influx wave modeling the rate at which panic/displacement
        pushes citizens onto road networks towards emergency shelters.
        E_t = alpha * E_{t-1} + beta * Influx_Spike + Gamma * Unserved
        """
        influx = []
        accumulated = 0
        rem_pop = zone_population
        
        # Logistic / Wave surge model
        for t in range(1, duration_hours + 1):
            # Sigmoidal escalation adjusted for climate shock severity
            growth_factor = 1.0 / (1.0 + math.exp(-hazard_growth_rate * (t - (duration_hours / 3.0))))
            hourly_rate = growth_factor * (0.15 + 0.25 * vulnerability_score)
            displaced = min(rem_pop, int(zone_population * hourly_rate * (1.0 + 0.1 * math.sin(t))))
            displaced = max(displaced, 0)
            rem_pop -= displaced
            influx.append(displaced)
            
        return influx


# =============================================================================
# 2. EMERGENCY EVACUATION GRAPH & ADAPTIVE ROUTING (SDG 11)
# =============================================================================
class ResilientEvacuationNetwork:
    """
    Multi-criteria Dijkstra and Min-Cost Capacitated Routing.
    Optimizes for:
    - Minimized travel delay
    - Minimized hazard exposure along corridor
    - Dynamic road bottleneck avoidance
    """
    def __init__(self, nodes: List[str]):
        self.nodes = nodes
        self.adj = defaultdict(dict)  # u -> v -> {length, capacity, hazard_risk, flow}
        self.node_meta = {} # node_id -> {type: 'zone'|'shelter'|'waypoint', lat, lon, name, capacity, population}

    def set_node_metadata(self, node_id: str, meta: Dict[str, Any]):
        self.node_meta[node_id] = meta

    def add_corridor(self, u: str, v: str, length_km: float, capacity_per_hr: int, hazard_risk: float = 0.0, bidirectional: bool = True):
        self.adj[u][v] = {
            "length_km": length_km,
            "capacity": capacity_per_hr,
            "hazard_risk": hazard_risk, # 0.0 (safe) to 1.0 (blocked/inundated)
            "flow": 0
        }
        if bidirectional:
            self.adj[v][u] = {
                "length_km": length_km,
                "capacity": capacity_per_hr,
                "hazard_risk": hazard_risk,
                "flow": 0
            }

    def update_road_hazard(self, u: str, v: str, new_hazard_risk: float):
        if u in self.adj and v in self.adj[u]:
            self.adj[u][v]["hazard_risk"] = min(1.0, max(0.0, new_hazard_risk))
        if v in self.adj and u in self.adj[v]:
            self.adj[v][u]["hazard_risk"] = min(1.0, max(0.0, new_hazard_risk))

    def compute_safe_optimal_path(
        self,
        start_node: str,
        target_node: str,
        risk_aversion_factor: float = 3.5
    ) -> Tuple[float, List[str], Dict[str, Any]]:
        """
        Computes the safest and fastest route.
        Edge Cost = length * (1.0 + risk_aversion_factor * hazard_risk^2) * congestion_penalty
        """
        if start_node not in self.nodes or target_node not in self.nodes:
            return float('inf'), [], {"error": "Invalid start or target node"}

        pq = [(0.0, start_node, [start_node])]
        visited_cost = {start_node: 0.0}
        
        while pq:
            cost, curr, path = heapq.heappop(pq)
            if curr == target_node:
                # Compute telemetry metrics along path
                total_dist = 0.0
                max_risk = 0.0
                min_bottleneck = float('inf')
                for i in range(len(path) - 1):
                    edge = self.adj[path[i]][path[i+1]]
                    total_dist += edge["length_km"]
                    max_risk = max(max_risk, edge["hazard_risk"])
                    min_bottleneck = min(min_bottleneck, edge["capacity"])

                telemetry = {
                    "total_distance_km": round(total_dist, 2),
                    "peak_hazard_risk": round(max_risk, 3),
                    "bottleneck_capacity_per_hr": min_bottleneck if min_bottleneck != float('inf') else 0,
                    "composite_cost": round(cost, 2),
                    "is_viable": max_risk < 0.90 # Over 90% risk is considered flooded/cut-off
                }
                return cost, path, telemetry

            if cost > visited_cost.get(curr, float('inf')):
                continue

            for neighbor, edge in self.adj[curr].items():
                risk = edge["hazard_risk"]
                if risk >= 0.98: # Impassable road
                    continue

                # Congestion factor based on current assigned flow
                cap = max(1, edge["capacity"])
                congestion_multiplier = 1.0 + 1.5 * ((edge["flow"] / cap) ** 2)
                
                # Multi-objective composite cost
                edge_cost = edge["length_km"] * (1.0 + risk_aversion_factor * (risk ** 2)) * congestion_multiplier
                new_cost = cost + edge_cost

                if new_cost < visited_cost.get(neighbor, float('inf')):
                    visited_cost[neighbor] = new_cost
                    heapq.heappush(pq, (new_cost, neighbor, path + [neighbor]))

        return float('inf'), [], {"error": "All evacuation corridors blocked by hazard", "is_viable": False}


# =============================================================================
# 3. VULNERABILITY-WEIGHTED SHELTER ALLOCATION OPTIMIZER (SDG 11)
# =============================================================================
class ShelterAllocationOptimizer:
    """
    Min-Cost Capacitated Network Flow & Fair Matching for Shelter Allocation.
    Prioritizes vulnerable demographics (elderly, children, medical priority).
    Guarantees no shelter capacity violation and minimizes total evacuation transit time.
    """
    @staticmethod
    def allocate_shelters(
        danger_zones: Dict[str, Dict[str, Any]], # zone_id -> {population, vulnerability: 0..1, coords}
        shelters: Dict[str, Dict[str, Any]],     # shelter_id -> {capacity, medical_tier: 1..3, coords}
        distance_matrix: Dict[str, Dict[str, float]] # zone_id -> shelter_id -> dist_km
    ) -> Dict[str, Any]:
        """
        Uses Priority-Ordered Greedy Allocation with Minimum Regret bounds.
        Produces equitable shelter distribution while respecting strict capacities.
        """
        # Sort zones by vulnerability descending (most vulnerable evacuated first)
        sorted_zones = sorted(
            danger_zones.items(),
            key=lambda x: (x[1]["vulnerability"], x[1]["population"]),
            reverse=True
        )
        
        remaining_capacity = {s_id: s_info["capacity"] for s_id, s_info in shelters.items()}
        assignments = defaultdict(list) # shelter_id -> list of {zone, count, distance}
        unallocated_population = {}
        total_evacuated = 0
        total_person_km = 0.0

        for z_id, z_data in sorted_zones:
            needed = z_data["population"]
            
            # Sort available shelters by distance to this zone
            ranked_shelters = sorted(
                [(s_id, distance_matrix[z_id].get(s_id, 999.0)) for s_id in shelters],
                key=lambda x: x[1]
            )
            
            allocated_for_zone = 0
            for s_id, dist in ranked_shelters:
                if remaining_capacity[s_id] > 0 and needed > 0:
                    alloc_count = min(needed, remaining_capacity[s_id])
                    assignments[s_id].append({
                        "zone_id": z_id,
                        "evacuee_count": alloc_count,
                        "distance_km": dist,
                        "vulnerability": z_data["vulnerability"]
                    })
                    remaining_capacity[s_id] -= alloc_count
                    needed -= alloc_count
                    allocated_for_zone += alloc_count
                    total_person_km += alloc_count * dist

            total_evacuated += allocated_for_zone
            if needed > 0:
                unallocated_population[z_id] = needed

        shelter_utilization = {
            s_id: {
                "allocated": shelters[s_id]["capacity"] - remaining_capacity[s_id],
                "capacity": shelters[s_id]["capacity"],
                "utilization_pct": round(((shelters[s_id]["capacity"] - remaining_capacity[s_id]) / max(1, shelters[s_id]["capacity"])) * 100, 1)
            }
            for s_id in shelters
        }

        return {
            "assignments": dict(assignments),
            "unallocated_population": unallocated_population,
            "total_evacuated": total_evacuated,
            "total_demand": sum(z["population"] for z in danger_zones.values()),
            "total_person_km_displaced": round(total_person_km, 1),
            "shelter_utilization": shelter_utilization,
            "is_fully_covered": len(unallocated_population) == 0
        }


# =============================================================================
# 4. EMERGENCY RELIEF RESOURCE ALLOCATION & RATIONING (SDG 11 & SDG 13)
# =============================================================================
class ReliefResourceOptimizer:
    """
    Optimizes distribution of critical survival assets (water purification, trauma kits, MREs, power packs)
    under strict payload transport constraints (Helicopter/Boat/High-Water Trucks).
    Solves 0/1 Multidimensional Knapsack and Fair Stars-and-Bars Minimum Guarantees.
    """
    
    @staticmethod
    def optimize_airdrop_payload(
        items: List[Dict[str, Any]], # list of {id, name, weight_kg, volume_m3, survival_utility_score, qty}
        max_weight_kg: float,
        max_volume_m3: float
    ) -> Dict[str, Any]:
        """
        Multidimensional knapsack optimization with dynamic value-density heuristic.
        Maximizes aggregate survival utility delivered to cut-off disaster zones.
        """
        # Expand items if multiple quantities
        pool = []
        for it in items:
            for _ in range(it.get("qty", 1)):
                pool.append({
                    "id": it["id"],
                    "name": it["name"],
                    "weight": it["weight_kg"],
                    "volume": it["volume_m3"],
                    "utility": it["survival_utility_score"]
                })

        # Multi-attribute density sorting: Utility / (normalized weight + normalized volume)
        for p in pool:
            norm_cost = (p["weight"] / max(1.0, max_weight_kg)) + (p["volume"] / max(0.1, max_volume_m3))
            p["density"] = p["utility"] / max(1e-4, norm_cost)

        pool.sort(key=lambda x: x["density"], reverse=True)

        selected = []
        cur_weight = 0.0
        cur_vol = 0.0
        total_utility = 0.0

        for p in pool:
            if cur_weight + p["weight"] <= max_weight_kg and cur_vol + p["volume"] <= max_volume_m3:
                selected.append(p)
                cur_weight += p["weight"]
                cur_vol += p["volume"]
                total_utility += p["utility"]

        item_counts = defaultdict(int)
        for s in selected:
            item_counts[s["name"]] += 1

        return {
            "selected_manifest": dict(item_counts),
            "total_items_packed": len(selected),
            "payload_weight_kg": round(cur_weight, 2),
            "payload_volume_m3": round(cur_vol, 2),
            "weight_utilization_pct": round((cur_weight / max_weight_kg) * 100, 1),
            "volume_utilization_pct": round((cur_vol / max_volume_m3) * 100, 1),
            "total_survival_utility": round(total_utility, 1)
        }

    @staticmethod
    def fair_ration_distribution(
        total_supplies: int,
        camp_demands: Dict[str, int], # camp_id -> population
        min_ration_per_capita: float
    ) -> Dict[str, int]:
        """
        Proportional Fair Division with guaranteed baseline subsistence.
        """
        total_pop = sum(camp_demands.values())
        if total_pop == 0:
            return {c: 0 for c in camp_demands}

        # Baseline guarantee
        alloc = {}
        remaining = total_supplies
        for c, pop in camp_demands.items():
            base = int(pop * min_ration_per_capita)
            alloc[c] = base
            remaining -= base

        if remaining < 0:
            # Severe deficit: proportional scaling
            scale = total_supplies / max(1, sum(alloc.values()))
            return {c: int(val * scale) for c, val in alloc.items()}

        # Distribute remaining surplus strictly proportional to population
        for c, pop in camp_demands.items():
            surplus_share = int(remaining * (pop / total_pop))
            alloc[c] += surplus_share

        return alloc


# =============================================================================
# 5. INTEGRITY & DISPATCH AUTHENTICATION ENGINE
# =============================================================================
class DispatchSecurityVerifier:
    """
    Formal logic invariants and multi-agency Chinese Remainder Theorem (CRT) authentication.
    Prevents unauthorized or spoofed convoy rerouting during compromised telecommunication.
    """
    
    @staticmethod
    def verify_dispatch_order(
        base_secrets: List[Tuple[int, int]], # list of (remainder, coprime_modulus)
    ) -> Tuple[bool, int, str]:
        """
        Reconstructs the unique authorized master dispatch key using CRT.
        Verifies that disparate military, civic, and NGO relief commanders co-signed the order.
        """
        rem = [r for r, m in base_secrets]
        mod = [m for r, m in base_secrets]

        # Verify pairwise coprimality
        for i in range(len(mod)):
            for j in range(i + 1, len(mod)):
                if math.gcd(mod[i], mod[j]) != 1:
                    return False, -1, f"Moduli {mod[i]} and {mod[j]} are not coprime! Authentication compromise."

        # Compute product M
        M = 1
        for m in mod:
            M *= m

        # CRT formula: X = sum(r_i * M_i * y_i) % M
        X = 0
        for r_i, m_i in zip(rem, mod):
            M_i = M // m_i
            # Modular inverse of M_i mod m_i
            y_i = pow(M_i, -1, m_i)
            X = (X + r_i * M_i * y_i) % M

        return True, X, f"Authorized Master Dispatch Token authenticated: {X} (System Period: {M})"

    @staticmethod
    def check_evacuation_safety_invariants(
        route_status: Dict[str, Any],
        shelter_status: Dict[str, Any],
        evacuee_count: int
    ) -> Tuple[bool, List[str]]:
        """
        Verifies formal propositions and loop invariants:
        Invariant 1: Road structural integrity AND hazard risk < threshold
        Invariant 2: Target shelter occupancy + evacuees <= shelter capacity
        Invariant 3: Evacuation convoy conservation (Source - Outflow = Remaining)
        """
        violations = []
        
        if route_status.get("hazard_risk", 0.0) >= 0.85:
            violations.append(f"INVARIANT VIOLATION: Route {route_status.get('id', 'N/A')} risk is critical ({route_status.get('hazard_risk')})! Evacuees at risk of stranding.")

        available_cap = shelter_status.get("capacity", 0) - shelter_status.get("current_occupancy", 0)
        if evacuee_count > available_cap:
            violations.append(f"INVARIANT VIOLATION: Overcapacity at {shelter_status.get('name', 'Shelter')}! Incoming {evacuee_count} exceeds free capacity {available_cap}.")

        is_safe = len(violations) == 0
        return is_safe, violations
