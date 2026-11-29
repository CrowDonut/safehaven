"""
SafeHaven: Live Dynamic Disaster Management & Emergency Response Optimization Platform
========================================================================================
Alignments:
- SDG 11: Sustainable Cities & Communities (Disaster Risk Reduction, Rapid Safe Evacuation)
- SDG 13: Climate Action (Climate Hazard Influx, Extreme Weather Real-time Adaptation)

Dynamic Features:
- Live Clock & Incident Tick Progression
- Dynamic Zone & Shelter Injection (Add/Delete/Modify live on the fly)
- Live Flood Surge & Road Inundation Step Simulator
- Automated Emergency Evacuation Dispatch Execution (Mutates live capacities & transit queues)
- Real-time Alert & Incident Event Logging
- Free 1-Click Cloud Deployment Guide & Ready Setup
"""

import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import sys
import os
import time
import random
import json

# Add parent path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.dm_engine import (
    ClimateHazardSimulator,
    ResilientEvacuationNetwork,
    ShelterAllocationOptimizer,
    ReliefResourceOptimizer,
    DispatchSecurityVerifier
)

# Page configuration
st.set_page_config(
    page_title="SafeHaven | Live Incident Command",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# SESSION STATE INITIALIZATION (DYNAMIC REACTIVE STATE)
# -----------------------------------------------------------------------------
if "incident_time_step" not in st.session_state:
    st.session_state.incident_time_step = 1

if "incident_logs" not in st.session_state:
    st.session_state.incident_logs = [
        {"time": "T+00:00", "type": "INFO", "msg": "SafeHaven Emergency Incident Command initialized."},
        {"time": "T+00:30", "type": "ALERT", "msg": "Hydrological sensors indicate rapidly rising sea surge in Sector 1."}
    ]

if "danger_zones" not in st.session_state:
    st.session_state.danger_zones = {
        "Zone 1 (Waterfront Informal)": {"population": 650, "vulnerability": 0.95, "evacuated": 0},
        "Zone 2 (Lowland Residential)": {"population": 500, "vulnerability": 0.70, "evacuated": 0},
        "Zone 3 (Downtown Commercial)": {"population": 400, "vulnerability": 0.35, "evacuated": 0},
        "Zone 4 (Upland Suburbs)": {"population": 300, "vulnerability": 0.20, "evacuated": 0}
    }

if "shelters" not in st.session_state:
    st.session_state.shelters = {
        "Shelter Alpha (Convention Center)": {"capacity": 800, "current_occupants": 0, "status": "Operational"},
        "Shelter Beta (College Gym)": {"capacity": 600, "current_occupants": 0, "status": "Operational"},
        "Shelter Gamma (Defense Bunker)": {"capacity": 550, "current_occupants": 0, "status": "Operational"}
    }

if "road_hazards" not in st.session_state:
    st.session_state.road_hazards = {
        ("Zone_Delta", "Junction_1"): 0.35,
        ("Zone_Delta", "Junction_2"): 0.10,
        ("Junction_1", "Junction_3"): 0.15,
        ("Junction_2", "Junction_3"): 0.05,
        ("Junction_3", "Safe_Hub_Alpha"): 0.05,
        ("Junction_3", "Safe_Hub_Beta"): 0.08,
        ("Junction_1", "Safe_Hub_Alpha"): 0.40
    }

if "convoy_dispatches" not in st.session_state:
    st.session_state.convoy_dispatches = []

# Helper function to append log
def add_log(msg_type: str, message: str):
    elapsed_hr = st.session_state.incident_time_step
    t_str = f"T+{elapsed_hr:02d}:00"
    st.session_state.incident_logs.insert(0, {"time": t_str, "type": msg_type, "msg": message})
    if len(st.session_state.incident_logs) > 50:
        st.session_state.incident_logs.pop()

# -----------------------------------------------------------------------------
# SIDEBAR: LIVE SIMULATION CONTROLS
# -----------------------------------------------------------------------------
with st.sidebar:
    st.title("🛡️ SafeHaven Ops")
    st.caption("Live Mission Control & Dynamic Response")

    st.markdown("""
    <div style='background-color:#1E88E5; padding:8px 12px; border-radius:6px; color:white; font-weight:bold; margin-bottom:12px;'>
      Active Incident: Cat-4 Cyclone & Flash Surge
    </div>
    """, unsafe_allow_html=True)

    st.subheader("⏱️ Live Incident Progression")
    st.metric("Elapsed Incident Time", f"Hour T+{st.session_state.incident_time_step}")
    
    col_step1, col_step2 = st.columns(2)
    with col_step1:
        if st.button("⏩ Advance 1 Hr", use_container_width=True):
            st.session_state.incident_time_step += 1
            # Randomly progress hazard conditions dynamically
            for edge in list(st.session_state.road_hazards.keys()):
                surge = round(random.uniform(-0.05, 0.12), 2)
                st.session_state.road_hazards[edge] = min(1.0, max(0.0, round(st.session_state.road_hazards[edge] + surge, 2)))
            add_log("UPDATE", f"Environment updated. Water level and debris fields shifted across corridors.")
            st.rerun()

    with col_step2:
        if st.button("🔄 Reset Ops", use_container_width=True):
            st.session_state.incident_time_step = 1
            for z in st.session_state.danger_zones.values():
                z["evacuated"] = 0
            for s in st.session_state.shelters.values():
                s["current_occupants"] = 0
            st.session_state.convoy_dispatches = []
            st.session_state.road_hazards = {
                ("Zone_Delta", "Junction_1"): 0.35,
                ("Zone_Delta", "Junction_2"): 0.10,
                ("Junction_1", "Junction_3"): 0.15,
                ("Junction_2", "Junction_3"): 0.05,
                ("Junction_3", "Safe_Hub_Alpha"): 0.05,
                ("Junction_3", "Safe_Hub_Beta"): 0.08,
                ("Junction_1", "Safe_Hub_Alpha"): 0.40
            }
            add_log("RESET", "Incident operational state reset to baseline hour T+01:00.")
            st.rerun()

    st.divider()
    st.subheader("🌐 Free Cloud Deployment")
    st.caption("Deploy this app globally on Streamlit Cloud for free:")
    st.code("1. Push to GitHub\n2. Open share.streamlit.io\n3. Select repo & deploy!", language="text")

# -----------------------------------------------------------------------------
# MAIN DASHBOARD TABS
# -----------------------------------------------------------------------------
tab_ops, tab_routing, tab_shelters, tab_relief, tab_hazard, tab_security, tab_deploy = st.tabs([
    "🚨 Live Incident Cockpit",
    "🛣️ Dynamic Evacuation Routing",
    "🏥 Live Shelter Allocation",
    "📦 Relief Airlift Knapsack",
    "🌊 Climate Surge Wave Simulator",
    "🔐 Field Order Verification",
    "☁️ Free Deployment Guide"
])

# =============================================================================
# 1. LIVE INCIDENT COCKPIT
# =============================================================================
with tab_ops:
    st.header("Live Incident Command & Emergency Event Log")
    
    # Calculate live aggregated metrics
    total_pop = sum(z["population"] for z in st.session_state.danger_zones.values())
    total_evacuated = sum(z["evacuated"] for z in st.session_state.danger_zones.values())
    total_shelter_cap = sum(s["capacity"] for s in st.session_state.shelters.values())
    total_shelter_occ = sum(s["current_occupants"] for s in st.session_state.shelters.values())
    severed_roads = sum(1 for r in st.session_state.road_hazards.values() if r >= 0.85)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Citizens In Peril", f"{total_pop - total_evacuated:,}", f"{total_evacuated} rescued")
    c2.metric("Total Evacuated", f"{total_evacuated:,} / {total_pop:,}", f"{round((total_evacuated/max(1, total_pop))*100, 1)}%")
    c3.metric("Shelter Capacity Used", f"{total_shelter_occ:,} / {total_shelter_cap:,}", f"{round((total_shelter_occ/max(1, total_shelter_cap))*100, 1)}%")
    c4.metric("Flooded/Impassable Roads", f"{severed_roads} Corridors", "Risk >= 85%", delta_color="inverse")

    st.divider()

    col_feed, col_add = st.columns([2, 1])
    with col_feed:
        st.subheader("Live Operations Broadcast Feed")
        for log in st.session_state.incident_logs[:8]:
            color = "#e74c3c" if log["type"] == "ALERT" else "#f39c12" if log["type"] == "WARN" else "#27ae60" if log["type"] == "SUCCESS" else "#3498db"
            st.markdown(f"<div style='border-left: 4px solid {color}; padding: 6px 10px; margin-bottom: 6px; background: rgba(120,120,120,0.08);'>"
                        f"<strong>[{log['time']}] {log['type']}:</strong> {log['msg']}</div>", unsafe_allow_html=True)

    with col_add:
        st.subheader("➕ Dynamic Field Intervention")
        st.caption("Add a newly identified danger zone or emergency pop-up shelter:")
        with st.form("add_zone_form"):
            new_z_name = st.text_input("New Endangered Zone Name", value="Zone 5 (Industrial Park)")
            new_z_pop = st.number_input("Endangered Population", 50, 5000, 350)
            new_z_vuln = st.slider("Demographic Vulnerability", 0.1, 1.0, 0.8, 0.05)
            if st.form_submit_button("Register Endangered Zone"):
                st.session_state.danger_zones[new_z_name] = {"population": new_z_pop, "vulnerability": new_z_vuln, "evacuated": 0}
                add_log("ALERT", f"New high-risk sector registered: {new_z_name} with {new_z_pop} residents.")
                st.rerun()

# =============================================================================
# 2. DYNAMIC EVACUATION ROUTING
# =============================================================================
with tab_routing:
    st.header("Real-Time Multi-Objective Evacuation Routing")
    st.markdown("Dynamically responds to road blockages, rising flash flood waters, and capacity constraints.")

    nodes = ["Zone_Delta", "Junction_1", "Junction_2", "Junction_3", "Safe_Hub_Alpha", "Safe_Hub_Beta"]
    net = ResilientEvacuationNetwork(nodes)
    
    # Coordinates for network drawing
    pos = {
        "Zone_Delta": (0, 1),
        "Junction_1": (1, 2),
        "Junction_2": (1, 0),
        "Junction_3": (2, 1),
        "Safe_Hub_Alpha": (3, 2),
        "Safe_Hub_Beta": (3, 0)
    }

    # Add edges with live session hazards
    net.add_corridor("Zone_Delta", "Junction_1", 4.0, 1200, st.session_state.road_hazards.get(("Zone_Delta", "Junction_1"), 0.3))
    net.add_corridor("Zone_Delta", "Junction_2", 6.0, 1500, st.session_state.road_hazards.get(("Zone_Delta", "Junction_2"), 0.1))
    net.add_corridor("Junction_1", "Junction_3", 3.0, 800, st.session_state.road_hazards.get(("Junction_1", "Junction_3"), 0.1))
    net.add_corridor("Junction_2", "Junction_3", 3.5, 1100, st.session_state.road_hazards.get(("Junction_2", "Junction_3"), 0.05))
    net.add_corridor("Junction_3", "Safe_Hub_Alpha", 5.0, 1600, st.session_state.road_hazards.get(("Junction_3", "Safe_Hub_Alpha"), 0.05))
    net.add_corridor("Junction_3", "Safe_Hub_Beta", 4.5, 1400, st.session_state.road_hazards.get(("Junction_3", "Safe_Hub_Beta"), 0.08))
    net.add_corridor("Junction_1", "Safe_Hub_Alpha", 3.5, 2000, st.session_state.road_hazards.get(("Junction_1", "Safe_Hub_Alpha"), 0.4))

    rcol1, rcol2 = st.columns([1, 2])
    with rcol1:
        st.subheader("Corridor Inundation Controls")
        st.caption("Adjust real-time road conditions:")
        edge_selected = st.selectbox("Select Road Segment", list(st.session_state.road_hazards.keys()), format_func=lambda x: f"{x[0]} ➔ {x[1]}")
        new_val = st.slider("Hazard / Flood Severity Index", 0.0, 1.0, float(st.session_state.road_hazards[edge_selected]), 0.05)
        if new_val != st.session_state.road_hazards[edge_selected]:
            st.session_state.road_hazards[edge_selected] = new_val
            add_log("WARN", f"Corridor {edge_selected[0]} ➔ {edge_selected[1]} hazard updated to {int(new_val*100)}%.")
            st.rerun()

        target_hub = st.selectbox("Destination Hub", ["Safe_Hub_Alpha", "Safe_Hub_Beta"])
        risk_penalty = st.slider("Risk Avoidance Multiplier", 1.0, 10.0, 4.0, 0.5)

        cost, path, telemetry = net.compute_safe_optimal_path("Zone_Delta", target_hub, risk_penalty)

    with rcol2:
        st.subheader("Optimal Safe Evacuation Path")
        if path:
            st.success(f"**Recommended Safe Path:** {' ➔ '.join(path)}")
            t1, t2, t3 = st.columns(3)
            t1.metric("Transit Distance", f"{telemetry.get('total_distance_km', 0)} km")
            t2.metric("Peak Hazard Risk", f"{round(telemetry.get('peak_hazard_risk', 0)*100, 1)}%", 
                      "Impassable" if telemetry.get('peak_hazard_risk', 0) >= 0.85 else "Passable")
            t3.metric("Throughput Capacity", f"{telemetry.get('bottleneck_capacity_per_hr', 0)} evac/hr")
        else:
            st.error("🚨 CRITICAL: All corridors to target hub are submerged or blocked! Dispatch airborne rescue.")

        # Graph Visualization
        G = nx.Graph()
        for u in net.adj:
            for v, attr in net.adj[u].items():
                if not G.has_edge(u, v):
                    G.add_edge(u, v, length=attr["length_km"], risk=attr["hazard_risk"])

        fig, ax = plt.subplots(figsize=(7, 4.2))
        node_colors = ['#e74c3c' if 'Zone' in n else '#2ecc71' if 'Safe' in n else '#3498db' for n in G.nodes()]
        nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_colors, node_size=1100)
        nx.draw_networkx_labels(G, pos, ax=ax, font_size=8, font_weight="bold")

        edge_colors = ['#c0392b' if G[u][v]['risk'] >= 0.80 else '#f39c12' if G[u][v]['risk'] >= 0.35 else '#27ae60' for u, v in G.edges()]
        nx.draw_networkx_edges(G, pos, ax=ax, edge_color=edge_colors, width=2.5)

        if path and len(path) > 1:
            opt_edges = list(zip(path[:-1], path[1:]))
            nx.draw_networkx_edges(G, pos, edgelist=opt_edges, ax=ax, edge_color='#2980b9', width=5.5)

        edge_labels = {(u, v): f"{G[u][v]['length']}k ({int(G[u][v]['risk']*100)}%)" for u, v in G.edges()}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, ax=ax, font_size=7)
        ax.set_title("Live Evacuation Network (Blue: Optimal Path | Red: High Hazard)")
        ax.axis('off')
        st.pyplot(fig)

# =============================================================================
# 3. LIVE SHELTER ALLOCATION & DYNAMIC DISPATCH EXECUTION
# =============================================================================
with tab_shelters:
    st.header("Dynamic Vulnerability-First Shelter Allocation & Live Dispatch")
    st.markdown("Allocate vulnerable populations and execute real-time evacuation orders that update shelter headcounts.")

    dist_matrix = {
        z: {s: round(random.uniform(2.5, 8.5), 1) for s in st.session_state.shelters}
        for z in st.session_state.danger_zones
    }

    # Run allocation optimizer on remaining populations
    active_demands = {z: {"population": d["population"] - d["evacuated"], "vulnerability": d["vulnerability"]}
                      for z, d in st.session_state.danger_zones.items() if d["population"] > d["evacuated"]}
    
    avail_shelters = {s: {"capacity": d["capacity"] - d["current_occupants"]}
                      for s, d in st.session_state.shelters.items()}

    scol_left, scol_right = st.columns([1, 1])
    with scol_left:
        st.subheader("Current Zone & Shelter Status")
        for z, d in st.session_state.danger_zones.items():
            rem = d["population"] - d["evacuated"]
            st.write(f"• **{z}**: {rem} unevacuated / {d['population']} total (Vuln: `{d['vulnerability']}`)")

        st.write("---")
        for s, d in st.session_state.shelters.items():
            st.write(f"• **{s}**: Occupancy `{d['current_occupants']}` / `{d['capacity']}` beds")

        if active_demands:
            alloc_plan = ShelterAllocationOptimizer.allocate_shelters(active_demands, avail_shelters, dist_matrix)
        else:
            alloc_plan = {"assignments": {}, "total_evacuated": 0, "total_demand": 0, "is_fully_covered": True, "shelter_utilization": {}}

    with scol_right:
        st.subheader("🚀 Execute Live Evacuation Convoy")
        st.caption("Select a zone and target shelter to dispatch a rescue convoy:")
        
        with st.form("dispatch_convoy_form"):
            disp_zone = st.selectbox("Origin Danger Zone", list(st.session_state.danger_zones.keys()))
            disp_shelter = st.selectbox("Target Safe Shelter", list(st.session_state.shelters.keys()))
            max_dispatch = max(1, st.session_state.danger_zones[disp_zone]["population"] - st.session_state.danger_zones[disp_zone]["evacuated"])
            disp_count = st.number_input("Number of Evacuees to Transport", 1, max(1, max_dispatch), min(100, max_dispatch))
            
            if st.form_submit_button("🚨 Authorize & Dispatch Convoy"):
                free_cap = st.session_state.shelters[disp_shelter]["capacity"] - st.session_state.shelters[disp_shelter]["current_occupants"]
                if disp_count > free_cap:
                    st.error(f"Cannot dispatch! {disp_shelter} only has {free_cap} available beds remaining.")
                else:
                    st.session_state.danger_zones[disp_zone]["evacuated"] += disp_count
                    st.session_state.shelters[disp_shelter]["current_occupants"] += disp_count
                    st.session_state.convoy_dispatches.append({
                        "time": f"T+{st.session_state.incident_time_step:02d}:00",
                        "zone": disp_zone,
                        "shelter": disp_shelter,
                        "count": disp_count
                    })
                    add_log("SUCCESS", f"Convoy successfully evacuated {disp_count} citizens from {disp_zone} to {disp_shelter}.")
                    st.success(f"Convoy Dispatched: {disp_count} citizens safely accommodated at {disp_shelter}!")
                    st.rerun()

        if st.session_state.convoy_dispatches:
            st.write("#### Recent Convoy Dispatches:")
            for c in reversed(st.session_state.convoy_dispatches[-4:]):
                st.info(f"[{c['time']}] {c['count']} evacuees: {c['zone']} ➔ {c['shelter']}")

# =============================================================================
# 4. RELIEF AIRLIFT KNAPSACK
# =============================================================================
with tab_relief:
    st.header("Emergency Aerial Payload Optimization (Knapsack)")
    st.markdown("Calculates optimal cargo configurations to maximize life-saving utility under vehicle weight & volume caps.")

    kcol1, kcol2 = st.columns([1, 1])
    with kcol1:
        st.subheader("Transport Asset Configuration")
        transport_mode = st.selectbox("Air / Amphibian Rescue Asset", [
            "CH-47 Chinook Heavy-Lift Helicopter",
            "UH-60 Blackhawk Utility Helicopter",
            "Amphibious High-Water Rescue Craft"
        ])
        
        if "Chinook" in transport_mode:
            w_cap, v_cap = 9500.0, 42.0
        elif "Blackhawk" in transport_mode:
            w_cap, v_cap = 1450.0, 11.0
        else:
            w_cap, v_cap = 2800.0, 19.0

        max_w = st.slider("Max Vehicle Payload Weight (kg)", 500.0, 15000.0, w_cap, 250.0)
        max_v = st.slider("Max Vehicle Cargo Space (m³)", 5.0, 60.0, v_cap, 1.0)

        relief_pool = [
            {"id": "WTR", "name": "Potable Water Purification Units (10,000L)", "weight_kg": 45.0, "volume_m3": 0.25, "survival_utility_score": 180, "qty": 40},
            {"id": "TRM", "name": "Field Trauma Surgical Kits", "weight_kg": 18.0, "volume_m3": 0.15, "survival_utility_score": 195, "qty": 30},
            {"id": "MRE", "name": "Emergency Ration Packs (100 meals)", "weight_kg": 35.0, "volume_m3": 0.40, "survival_utility_score": 110, "qty": 60},
            {"id": "PWR", "name": "Solar Generator & Comms Radio Beacon", "weight_kg": 28.0, "volume_m3": 0.20, "survival_utility_score": 140, "qty": 20},
            {"id": "SHL", "name": "Rapid Deployment Emergency Tents", "weight_kg": 50.0, "volume_m3": 0.60, "survival_utility_score": 90, "qty": 25}
        ]

        payload_solution = ReliefResourceOptimizer.optimize_airdrop_payload(relief_pool, max_w, max_v)

    with kcol2:
        st.subheader("Optimal Mission Manifest")
        pk1, pk2, pk3 = st.columns(3)
        pk1.metric("Gross Weight", f"{payload_solution['payload_weight_kg']} kg", f"{payload_solution['weight_utilization_pct']}% utilized")
        pk2.metric("Gross Volume", f"{payload_solution['payload_volume_m3']} m³", f"{payload_solution['volume_utilization_pct']}% utilized")
        pk3.metric("Survival Score", f"{payload_solution['total_survival_utility']}")

        st.write("#### Loaded Asset Breakdown:")
        for name, count in payload_solution["selected_manifest"].items():
            st.info(f"📦 **{count}x** {name}")

# =============================================================================
# 5. CLIMATE SURGE WAVE SIMULATOR (SDG 13)
# =============================================================================
with tab_hazard:
    st.header("Compound Climate Hazard Influx & Surge Simulator (SDG 13)")
    st.markdown("Models temporal flood propagation and dynamic evacuee influx waves.")

    hcol1, hcol2 = st.columns(2)
    with hcol1:
        st.subheader("Dynamic Evacuee Surge Forecaster")
        target_pop = st.slider("Zone Population", 1000, 20000, 6500, 500)
        v_score = st.slider("Climate Vulnerability Score", 0.1, 1.0, 0.8, 0.05)
        g_rate = st.slider("Hazard Surge Escalation Rate", 0.1, 1.0, 0.45, 0.05)
        horizon = st.slider("Forecast Duration (Hours)", 6, 36, 18)

        surge_wave = ClimateHazardSimulator.calculate_evacuee_temporal_influx(target_pop, v_score, g_rate, horizon)

        fig_w, ax_w = plt.subplots(figsize=(6, 3.8))
        ax_w.plot(range(1, horizon + 1), surge_wave, marker='o', color='#e74c3c', lw=2.5, label='Hourly Displaced Population')
        ax_w.fill_between(range(1, horizon + 1), surge_wave, color='#e74c3c', alpha=0.2)
        ax_w.set_xlabel("Elapsed Time (Hours)")
        ax_w.set_ylabel("Displaced Citizens per Hour")
        ax_w.set_title("Hourly Evacuee Influx Wave (SDG 13 Adaptation)")
        ax_w.grid(True, linestyle="--", alpha=0.5)
        ax_w.legend()
        st.pyplot(fig_w)

    with hcol2:
        st.subheader("2D Dynamic Flood Spread Surface")
        heat_steps = ClimateHazardSimulator.simulate_hazard_spread(
            grid_size=12,
            hazard_sources=[(2, 2), (2, 3)],
            hazard_type="Surge",
            wind_direction=(1, 1),
            propagation_rate=1.4,
            time_steps=8
        )
        step_sel = st.slider("Simulation Step", 0, len(heat_steps)-1, len(heat_steps)-1)

        fig_hm, ax_hm = plt.subplots(figsize=(5.5, 4.0))
        cax = ax_hm.imshow(heat_steps[step_sel], cmap='YlOrRd', vmin=0.0, vmax=1.0, origin='lower')
        fig_hm.colorbar(cax, ax=ax_hm, label="Inundation Severity (0=Dry, 1=Submerged)")
        ax_hm.set_title(f"Hazard Surface at Step t={step_sel}")
        st.pyplot(fig_hm)

# =============================================================================
# 6. FIELD ORDER VERIFICATION & DISPATCH AUTHENTICATION
# =============================================================================
with tab_security:
    st.header("Multi-Agency Byzantine-Resilient Order Verification")
    st.markdown("Prevents unauthorized or spoofed convoy rerouting across damaged field communication networks using CRT.")

    scol1, scol2 = st.columns(2)
    with scol1:
        st.subheader("Cryptographic Multi-Agency Consensus (CRT)")
        m1, m2, m3 = 11, 13, 17
        st.caption(f"Coprime Key Space: $M = {m1} \\times {m2} \\times {m3} = {m1*m2*m3:,}$")
        
        t1 = st.number_input("Civil Defense Base Token (mod 11)", 0, m1-1, 4)
        t2 = st.number_input("Armed Forces Command Token (mod 13)", 0, m2-1, 9)
        t3 = st.number_input("Municipal Taskforce Token (mod 17)", 0, m3-1, 15)

        valid, master_token, msg = DispatchSecurityVerifier.verify_dispatch_order([(t1, m1), (t2, m2), (t3, m3)])
        if valid:
            st.success(f"🔐 **Cryptographic Consensus Reached!**")
            st.info(f"Verified Master Dispatch Authenticator: `{master_token}`")
        else:
            st.error(f"Authentication Failure: {msg}")

    with scol2:
        st.subheader("Safety Invariant Verifier")
        chk_road = st.slider("Target Route Hazard Risk", 0.0, 1.0, 0.35, 0.05)
        chk_cap = st.number_input("Facility Capacity", 100, 2000, 800)
        chk_occ = st.number_input("Current Occupants", 0, 2000, 720)
        chk_convoy = st.number_input("Convoy Size", 10, 500, 100)

        is_safe, violations = DispatchSecurityVerifier.check_evacuation_safety_invariants(
            route_status={"id": "Corridor-A", "hazard_risk": chk_road},
            shelter_status={"name": "Facility A", "capacity": chk_cap, "current_occupancy": chk_occ},
            evacuee_count=chk_convoy
        )

        if is_safe:
            st.success("✅ All Invariants Passed. Safe to dispatch.")
        else:
            st.error("🚨 Invariant Violations:")
            for v in violations:
                st.write(f"• {v}")

# =============================================================================
# 7. FREE CLOUD DEPLOYMENT GUIDE
# =============================================================================
with tab_deploy:
    st.header("☁️ 100% Free Cloud Deployment Options")
    st.markdown("""
    You can deploy SafeHaven publicly to the internet with **zero hosting cost** so evaluators, 
    teammates, and reviewers can access it via a live public HTTPS URL.
    """)

    d1, d2, d3 = st.columns(3)
    
    with d1:
        st.subheader("Option 1: Streamlit Community Cloud (Recommended)")
        st.markdown("""
        **Cost:** 100% Free forever  
        **Live URL:** `https://safehaven-emergency.streamlit.app`  
        **Setup Time:** 2 minutes

        **Steps:**
        1. Create a free account on [github.com](https://github.com).
        2. Create a repository named `safehaven` and push these project files.
        3. Go to [share.streamlit.io](https://share.streamlit.io) and click **"New app"**.
        4. Select your repo and set main file path to `ui/app.py`.
        5. Click **"Deploy!"**
        """)

    with d2:
        st.subheader("Option 2: Render.com")
        st.markdown("""
        **Cost:** Free tier (Web Services)  
        **Live URL:** `https://safehaven.onrender.com`  

        **Steps:**
        1. Push to GitHub.
        2. Sign up on [render.com](https://render.com).
        3. Create a **New Web Service** linked to your repo.
        4. Set Start Command:
        `python -m streamlit run ui/app.py --server.port $PORT --server.address 0.0.0.0`
        """)

    with d3:
        st.subheader("Option 3: Hugging Face Spaces")
        st.markdown("""
        **Cost:** Free CPU instance  
        **Live URL:** `https://huggingface.co/spaces/...`  

        **Steps:**
        1. Sign up on [huggingface.co](https://huggingface.co).
        2. Create a **New Space**, choose **Streamlit** SDK.
        3. Upload your files or push via git.
        4. Instantly live with persistent public link!
        """)

    st.info("💡 **Ready to Deploy:** We have already configured `requirements.txt` and repository files in the project folder so it builds automatically without configuration hassles.")
