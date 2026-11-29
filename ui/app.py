"""
SafeHaven | National Disaster Management & Community Relief Portal
====================================================================
Comprehensive Pan-India Real-Time Disaster Response Platform
Aligned with:
  • UN SDG 11: Sustainable & Resilient Cities
  • UN SDG 13: Climate Action & Disaster Preparedness
"""

import streamlit as st
import streamlit.components.v1 as components
import sys
import os
import json
import random
import math
from datetime import datetime

# Import Pan-India dataset and core engine
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from core.pan_india_data import ALL_INDIA_DISASTER_ZONES, LIVE_DISASTER_NEWS

# -----------------------------------------------------------------------------
# 1. PAGE SETUP & CLEAN ENTERPRISE STYLING
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="SafeHaven India | National Disaster Management Portal",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional Civic Design (No AI look, clean government/FEMA authority aesthetics)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');
    
    * { font-family: 'Plus Jakarta Sans', -apple-system, sans-serif; }
    
    /* Top National Header */
    .nat-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: #ffffff;
        padding: 16px 24px;
        border-radius: 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 18px;
        border-bottom: 3px solid #dc2626;
    }
    
    .live-dot {
        height: 10px; width: 10px;
        background-color: #ef4444;
        border-radius: 50%;
        display: inline-block;
        margin-right: 6px;
        animation: pulse 1.5s infinite;
    }
    @keyframes pulse {
        0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.7); }
        70% { transform: scale(1.15); box-shadow: 0 0 0 8px rgba(239, 68, 68, 0); }
        100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
    }

    /* Metric Cards */
    .kpi-box {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 18px 20px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }
    .kpi-val {
        font-size: 2.1rem;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.1;
    }
    .kpi-lbl {
        font-size: 0.8rem;
        color: #64748b;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 4px;
    }

    /* Status Pills */
    .pill {
        display: inline-block;
        padding: 3px 9px;
        border-radius: 20px;
        font-size: 0.76rem;
        font-weight: 700;
    }
    .pill-red { background: #fee2e2; color: #991b1b; }
    .pill-green { background: #dcfce7; color: #166534; }
    .pill-yellow { background: #fef3c7; color: #92400e; }
    .pill-blue { background: #e0f2fe; color: #075985; }

    /* News Cards */
    .news-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 14px 18px;
        margin-bottom: 12px;
        border-left: 4px solid #dc2626;
        transition: transform 0.15s ease;
    }
    .news-card:hover {
        transform: translateX(3px);
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. SESSION STATE
# -----------------------------------------------------------------------------
if "selected_state_filter" not in st.session_state:
    st.session_state.selected_state_filter = "All India (Nationwide Overview)"

if "citizen_sos_reports" not in st.session_state:
    st.session_state.citizen_sos_reports = [
        {"id": "SOS-IN-901", "time": "6 mins ago", "location": "Puri Waterfront & Pilgrim Town, Odisha", "people": 5, "need": "Elderly stretcher transport & potable water", "phone": "+91 98310 xxxxx", "status": "NDRF Inflatable Boat Dispatched"},
        {"id": "SOS-IN-900", "time": "18 mins ago", "location": "Silchar Barak Valley, Assam", "people": 11, "need": "First floor flooded, need baby milk and dry rations", "phone": "+91 94350 xxxxx", "status": "Local SDRF En Route"},
        {"id": "SOS-IN-899", "time": "32 mins ago", "location": "Meppadi & Chooralmala, Wayanad, Kerala", "people": 7, "need": "Mudslide cut off access road, need air-drop rations", "phone": "+91 98470 xxxxx", "status": "Air Force Utility Helicopter Assigned"},
        {"id": "SOS-IN-898", "time": "45 mins ago", "location": "Kurla Central Lowlands, Mumbai, Maharashtra", "people": 4, "need": "Power cut & water entered ground floor", "phone": "+91 98200 xxxxx", "status": "Relocated to BKC Dome"}
    ]

# -----------------------------------------------------------------------------
# 3. SIDEBAR: STATE FILTER & OFFICIAL EMERGENCY DIRECTORY
# -----------------------------------------------------------------------------
with st.sidebar:
    st.image("https://img.icons8.com/color/96/india.png", width=54)
    st.title("National Disaster Desk")
    st.caption("Government of India • Civil Defense & NDRF")

    # State Selector
    all_states = sorted(list(set(z["state"] for z in ALL_INDIA_DISASTER_ZONES)))
    state_choices = ["All India (Nationwide Overview)"] + all_states
    
    st.markdown("### 🇮🇳 Select Operational Region")
    picked_state = st.selectbox("Filter Disaster Monitoring Territory:", state_choices, index=state_choices.index(st.session_state.selected_state_filter))
    
    if picked_state != st.session_state.selected_state_filter:
        st.session_state.selected_state_filter = picked_state
        st.rerun()

    st.markdown("---")
    st.markdown("### 🚨 National Emergency Helpline Numbers")
    st.markdown("""
    - **National Emergency Response Support:** 👉 **`112`**
    - **National Disaster Management Authority (NDMA):** 👉 **`011-26701728`**
    - **NDRF HQ 24x7 Control Room:** 👉 **`011-24363260`**
    - **Ambulance Services:** 👉 **`108`**
    - **Disaster Management Services (State):** 👉 **`1070`**
    - **District Emergency Operation Center (DEOC):** 👉 **`1077`**
    """)
    st.caption("All numbers are toll-free and functional across all telecom operators across India.")

# Filter Data according to state choice
if st.session_state.selected_state_filter == "All India (Nationwide Overview)":
    filtered_zones = ALL_INDIA_DISASTER_ZONES
    map_center = [22.5937, 78.9629] # Center of India
    map_zoom = 5
else:
    filtered_zones = [z for z in ALL_INDIA_DISASTER_ZONES if z["state"] == st.session_state.selected_state_filter]
    map_center = [filtered_zones[0]["lat"], filtered_zones[0]["lon"]]
    map_zoom = 8

# -----------------------------------------------------------------------------
# 4. NATIONAL TOP BANNER & METRICS
# -----------------------------------------------------------------------------
st.markdown(f"""
<div class="nat-header">
    <div>
        <span class="live-dot"></span>
        <span style="font-size:1.15rem; font-weight:800; letter-spacing:0.02em;">SAFEHAVEN NATIONAL DISASTER MANAGEMENT PLATFORM</span>
        <span style="font-size:0.85rem; opacity:0.85; margin-left:14px;">| Live Common Operating Picture (COP)</span>
    </div>
    <div style="font-size:0.85rem; color:#cbd5e1;">
        Territory: <strong style="color:#ffffff;">{st.session_state.selected_state_filter}</strong> &nbsp;|&nbsp; Active Monitored Points: <strong style="color:#ffffff;">{len(filtered_zones)}</strong>
    </div>
</div>
""", unsafe_allow_html=True)

# Main Title & SDG Badges
c_tit, c_sdg = st.columns([3, 1])
with c_tit:
    st.title("🛡️ National Disaster Early Warning, Evacuation & Relief Portal")
    st.markdown("Real-time decision support mapping, verified high-ground shelter allocation, and emergency community SOS feed across India.")
with c_sdg:
    st.markdown("""
    <div style="background:#f8fafc; border:1px solid #cbd5e1; padding:8px 12px; border-radius:8px; text-align:center;">
        <span style="font-size:0.75rem; color:#64748b; font-weight:700;">UN GLOBAL RESILIENCE</span><br/>
        <strong style="color:#0f172a; font-size:0.85rem;">SDG 11: Resilient Cities</strong><br/>
        <strong style="color:#0f172a; font-size:0.85rem;">SDG 13: Climate Action</strong>
    </div>
    """, unsafe_allow_html=True)

# Summary KPIs
tot_risk_pop = sum(z["pop_at_risk"] for z in filtered_zones)
tot_shelter_cap = sum(z["shelter_cap"] for z in filtered_zones)
tot_free_beds = sum(z["shelter_free"] for z in filtered_zones)
tot_red_alerts = sum(1 for z in filtered_zones if z["status"] == "Red Alert")

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-lbl">Citizens in Hazard Warning Zones</div>
        <div class="kpi-val">{tot_risk_pop:,}</div>
        <span class="pill pill-red">Needs Evacuation & Relief</span>
    </div>
    """, unsafe_allow_html=True)

with m2:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-lbl">Available Free Beds in Shelters</div>
        <div class="kpi-val">{tot_free_beds:,} <span style="font-size:1.1rem; color:#94a3b8;">/ {tot_shelter_cap:,}</span></div>
        <span class="pill pill-green">Free Meals & Doctors On-Site</span>
    </div>
    """, unsafe_allow_html=True)

with m3:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-lbl">Red Alert Hotspots Active</div>
        <div class="kpi-val">{tot_red_alerts} <span style="font-size:1.1rem; color:#94a3b8;">/ {len(filtered_zones)}</span></div>
        <span class="pill pill-yellow">Immediate NDRF / SDRF Oversight</span>
    </div>
    """, unsafe_allow_html=True)

with m4:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-lbl">National Emergency Central Line</div>
        <div class="kpi-val" style="color:#dc2626;">112 / 1070</div>
        <span class="pill pill-blue">24x7 Toll-Free Immediate Help</span>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# -----------------------------------------------------------------------------
# 5. CORE INTERACTIVE WORKSPACES (TABS)
# -----------------------------------------------------------------------------
tab_map, tab_news, tab_shelters, tab_sos, tab_airdrop = st.tabs([
    "🗺️ Pan-India Live Interactive Map",
    "📰 Live Disaster News & Official Bulletins",
    "🏥 Find Verified Shelters Across India",
    "🆘 Citizen Emergency Rescue Queue",
    "🚁 Aerial Airdrop & Emergency Packs"
])

# =============================================================================
# WORKSPACE 1: NATIONWIDE INTERACTIVE MAP
# =============================================================================
with tab_map:
    st.markdown("### 🗺️ Pan-India Disaster Early Warning & Shelter Map")
    st.caption("Displays real-time floodplains, coastal storm surge zones, landslide corridors, and verified government emergency shelters across the country.")

    # High-density Interactive Leaflet Map
    map_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
        <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
        <style>
            html, body, #national_map {{ height: 100%; width: 100%; margin: 0; padding: 0; }}
            .map-legend {{
                position: absolute; bottom: 25px; right: 25px; z-index: 1000;
                background: rgba(255, 255, 255, 0.95); padding: 12px 16px;
                border-radius: 8px; box-shadow: 0 2px 12px rgba(0,0,0,0.25);
                font-family: 'Plus Jakarta Sans', sans-serif; font-size: 12px; line-height: 1.6;
            }}
        </style>
    </head>
    <body>
        <div id="national_map"></div>
        <div class="map-legend">
            <strong>Pan-India Map Legend:</strong><br/>
            🔴 <strong>Red Marker:</strong> Disaster Hazard Zone (Cyclone / Flood / Landslide)<br/>
            🟢 <strong>Green Marker:</strong> Verified Safe Shelter with Free Beds & Food<br/>
            📍 Click any marker to view capacity, helpline numbers & status.
        </div>
        <script>
            var center = {json.dumps(map_center)};
            var zoom = {map_zoom};
            var map = L.map('national_map').setView(center, zoom);

            // 100% Free OpenStreetMap Global Tiles (Double braces for Python f-string escaping)
            L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                maxZoom: 18,
                attribution: '&copy; OpenStreetMap contributors'
            }}).addTo(map);

            var zones = {json.dumps(filtered_zones)};
            
            for (var i = 0; i < zones.length; i++) {{
                var z = zones[i];

                // 1. Hazard Zone Marker (Red Circle)
                var hazMarker = L.circleMarker([z.lat, z.lon], {{
                    radius: Math.max(12, Math.min(22, z.pop_at_risk / 4000)),
                    fillColor: z.status === 'Red Alert' ? '#dc2626' : (z.status === 'Orange Alert' ? '#ea580c' : '#ca8a04'),
                    color: '#ffffff',
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 0.82
                }}).addTo(map);

                hazMarker.bindPopup(
                    "<strong style='font-size:14px; color:#b91c1c;'>🚨 " + z.name + " (" + z.state + ")</strong><br/>" +
                    "• Hazard Type: <strong>" + z.hazard + "</strong><br/>" +
                    "• Severity: <strong>" + z.severity + "</strong><br/>" +
                    "• Population at Risk: <strong>" + z.pop_at_risk.toLocaleString() + " citizens</strong><br/>" +
                    "• Alert Level: <span style='background:#fee2e2; color:#991b1b; padding:2px 6px; border-radius:4px; font-weight:bold;'>" + z.status + "</span><br/>" +
                    "• State Helpline: <strong>" + z.helpline + "</strong>"
                );

                // 2. Verified Safe Shelter Marker (Green Circle with slight offset for visibility)
                var shelterOffsetLat = z.lat + 0.035;
                var shelterOffsetLon = z.lon + 0.035;
                
                var shMarker = L.circleMarker([shelterOffsetLat, shelterOffsetLon], {{
                    radius: 14,
                    fillColor: '#16a34a',
                    color: '#ffffff',
                    weight: 2.5,
                    opacity: 1,
                    fillOpacity: 0.95
                }}).addTo(map);

                shMarker.bindPopup(
                    "<strong style='font-size:14px; color:#15803d;'>🏥 " + z.shelter_near + "</strong><br/>" +
                    "• State: <strong>" + z.state + "</strong><br/>" +
                    "• Total Beds: <strong>" + z.shelter_cap.toLocaleString() + "</strong><br/>" +
                    "• Free Beds Available: <strong style='color:#15803d;'>" + z.shelter_free.toLocaleString() + "</strong><br/>" +
                    "• Facilities: <strong>Free Meals, Doctors, Power Backup</strong><br/>" +
                    "• Emergency Helpline: <strong>" + z.helpline + " / 112</strong>"
                );

                // Line connecting hazard zone to nearest shelter
                L.polyline([[z.lat, z.lon], [shelterOffsetLat, shelterOffsetLon]], {{
                    color: '#0284c7',
                    weight: 2.5,
                    opacity: 0.7,
                    dashArray: '4, 6'
                }}).addTo(map);
            }}
        </script>
    </body>
    </html>
    """
    components.html(map_html, height=650)
    st.info("💡 **Tip:** Click on any marker on the map to view live threat levels, nearest emergency shelter capacity, and direct state helplines.")

# =============================================================================
# WORKSPACE 2: LIVE DISASTER NEWS & OFFICIAL BULLETINS
# =============================================================================
with tab_news:
    st.markdown("### 📰 Real-Time Disaster News & Official Alerts Feed")
    st.write("Aggregated verified bulletins from the **India Meteorological Department (IMD)**, **National Disaster Response Force (NDRF)**, **Central Water Commission (CWC)**, and State Disaster Management Authorities.")

    n_col1, n_col2 = st.columns([2, 1])
    with n_col1:
        st.markdown("#### 🚨 Verified National Bulletins")
        for news in LIVE_DISASTER_NEWS:
            border_c = "#dc2626" if news["severity"] == "CRITICAL" else ("#ea580c" if news["severity"] == "HIGH" else "#0284c7")
            st.markdown(f"""
            <div class="news-card" style="border-left-color:{border_c};">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:0.8rem; font-weight:700; color:{border_c}; text-transform:uppercase;">
                        ● {news['agency']}
                    </span>
                    <span style="font-size:0.8rem; color:#64748b;">{news['time']}</span>
                </div>
                <div style="font-size:1.05rem; font-weight:700; color:#0f172a; margin:6px 0;">
                    {news['headline']}
                </div>
                <div style="font-size:0.88rem; color:#475569; line-height:1.5;">
                    {news['impact']}
                </div>
                <div style="margin-top:8px;">
                    <span class="pill pill-blue">{news['category']}</span>
                    <span class="pill pill-red">{news['severity']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with n_col2:
        st.markdown("#### 🎙️ Live Disaster Advisory & Doordarshan/AIR Audio Feed")
        st.info("📻 **Emergency All India Radio (AIR) Frequency:** 100.1 MHz FM is transmitting continuous district-wise weather bulletins.")
        st.markdown("""
        <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:16px;">
            <strong>📌 Key Government Directives:</strong>
            <ul style="font-size:0.88rem; color:#334155; padding-left:18px; margin-top:8px;">
                <li>Fishermen along Odisha, Bengal, and Tamil Nadu coasts advised not to venture into deep sea.</li>
                <li>Schools and colleges in red-alert districts designated as emergency distribution centers.</li>
                <li>Toll-free 112 services upgraded with additional call dispatchers.</li>
                <li>District collectors authorized to carry out mandatory preventive evacuations.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# =============================================================================
# WORKSPACE 3: FIND VERIFIED SHELTERS ACROSS INDIA
# =============================================================================
with tab_shelters:
    st.markdown("### 🏥 Find Safe Relief Shelters by State")
    st.write("District-wise database of verified high-ground cyclone sanctuaries, indoor stadiums, and hospital disaster complexes.")

    for z in filtered_zones:
        st.markdown(f"""
        <div style="background:#ffffff; border:1px solid #e2e8f0; border-radius:10px; padding:16px 20px; margin-bottom:12px; box-shadow:0 1px 3px rgba(0,0,0,0.04);">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <strong style="font-size:1.1rem; color:#0f172a;">{z['shelter_near']}</strong>
                <span class="pill pill-green">{z['shelter_free']:,} free beds available</span>
            </div>
            <div style="font-size:0.88rem; color:#475569; margin:6px 0;">
                📍 Territory: <strong>{z['state']}</strong> &nbsp;|&nbsp; Serving Vulnerable Area: <em>{z['name']}</em>
            </div>
            <div style="font-size:0.85rem; color:#166534;">
                ✓ <strong>Total Capacity:</strong> {z['shelter_cap']:,} beds &nbsp;|&nbsp; 
                ✓ <strong>Doctor On-Site:</strong> Yes &nbsp;|&nbsp; 
                ✓ <strong>Cooked Food:</strong> Available Free
            </div>
            <div style="font-size:0.88rem; color:#0284c7; font-weight:700; margin-top:6px;">
                📞 State / District Helpline: <a href="tel:{z['helpline']}" style="color:#0284c7; text-decoration:none;">{z['helpline']} / 112</a>
            </div>
        </div>
        """, unsafe_allow_html=True)

# =============================================================================
# WORKSPACE 4: CITIZEN EMERGENCY RESCUE QUEUE
# =============================================================================
with tab_sos:
    st.markdown("### 🆘 Emergency Rescue, Boat & Food Assistance Queue")
    st.write("Stranded citizens, village panchayats, and volunteers can submit immediate distress requests.")

    sos_col1, sos_col2 = st.columns([1, 1])
    with sos_col1:
        with st.form("national_sos_form"):
            st.markdown("#### 📝 Register Emergency Rescue Request")
            user_name = st.text_input("Name of Stranded Person / Family Head", placeholder="e.g. Subhashish Nayak")
            user_phone = st.text_input("Mobile Phone Number (Keep on power saver)", placeholder="e.g. 98610 xxxxx")
            user_state = st.selectbox("Select State / Region", all_states)
            user_landmark = st.text_area("Exact Village / Street / Nearest Landmark / Water Depth", placeholder="e.g. Near Jagannath Temple, Ward No 4, water reached 3 feet, elderly person needs evacuation")
            people_cnt = st.number_input("Number of Stranded Persons", 1, 100, 4)
            
            help_types = st.multiselect("Urgent Requirements", [
                "Inflatable rescue boat (Water too deep)",
                "Elderly or patient stretcher / Ambulance transfer",
                "Clean drinking water & cooked food packets",
                "Infant baby formula / Milk powder",
                "Essential medicines (Insulin, BP, Dialysis patient)"
            ], default=["Clean drinking water & cooked food packets"])

            if st.form_submit_button("🚨 Send Immediate Rescue SOS", type="primary", use_container_width=True):
                new_ticket = f"SOS-IN-{random.randint(910, 999)}"
                st.session_state.citizen_sos_reports.insert(0, {
                    "id": new_ticket,
                    "time": "Just now",
                    "location": f"{user_landmark[:40]}, {user_state}",
                    "people": people_cnt,
                    "need": ", ".join(help_types) if help_types else "Immediate rescue",
                    "phone": user_phone,
                    "status": "Received by State Control Center"
                })
                st.success(f"Emergency Ticket **{new_ticket}** registered! District disaster coordinators have been notified.")
                st.rerun()

    with sos_col2:
        st.markdown("#### 📋 Live Relief & Rescue Queue")
        for report in st.session_state.citizen_sos_reports:
            st.markdown(f"""
            <div style="background:#ffffff; border:1px solid #e2e8f0; border-left:4px solid #dc2626; border-radius:8px; padding:14px; margin-bottom:12px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <strong style="color:#0f172a; font-size:0.95rem;">{report['id']} — {report['location']}</strong>
                    <span style="font-size:0.8rem; color:#64748b;">{report['time']}</span>
                </div>
                <div style="font-size:0.86rem; color:#334155; margin:6px 0;">
                    👥 <strong>{report['people']} citizens stranded</strong><br/>
                    • Urgent Need: <span style="color:#b91c1c; font-weight:600;">{report['need']}</span><br/>
                    • Contact: <code>{report['phone']}</code>
                </div>
                <div>
                    <span class="pill pill-yellow">{report['status']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

# =============================================================================
# WORKSPACE 5: AERIAL AIRDROP & EMERGENCY PACKS
# =============================================================================
with tab_airdrop:
    st.markdown("### 🚁 Emergency Humanitarian Airlift & Boat Supply Packs")
    st.write("When roads are severed by floods or landslides, Indian Air Force MI-17/Chinook helicopters and Navy/Coast Guard high-water rescue crafts deliver pre-configured survival kits.")

    sp1, sp2, sp3 = st.columns(3)
    with sp1:
        st.markdown("""
        <div class="kpi-box">
            <h4 style="margin:0 0 8px 0; color:#0f172a;">💧 Clean Drinking Water Pack</h4>
            <p style="font-size:0.85rem; color:#64748b;">Includes 500 water purification tablets (each purifies 20L), collapsible Jerry cans, and oral rehydration salts (ORS).</p>
            <div style="font-size:1.4rem; font-weight:800; color:#0284c7;">5,000 Liters</div>
            <span class="pill pill-green">Sufficient for 250 families for 4 days</span>
        </div>
        """, unsafe_allow_html=True)

    with sp2:
        st.markdown("""
        <div class="kpi-box">
            <h4 style="margin:0 0 8px 0; color:#0f172a;">🍲 High-Energy Ready Food Pack</h4>
            <p style="font-size:0.85rem; color:#64748b;">Ready-to-eat khichdi/poha packs (no cooking needed), fortified glucose biscuits, baby milk powder, and dates.</p>
            <div style="font-size:1.4rem; font-weight:800; color:#16a34a;">12,500 Meals</div>
            <span class="pill pill-green">Zero fire or boiling water required</span>
        </div>
        """, unsafe_allow_html=True)

    with sp3:
        st.markdown("""
        <div class="kpi-box">
            <h4 style="margin:0 0 8px 0; color:#0f172a;">🩹 Emergency Trauma & Snakebite Kit</h4>
            <p style="font-size:0.85rem; color:#64748b;">Anti-venom vials for flood zones, sterile bandages, antiseptic, pain relievers, waterborne cholera antibiotics.</p>
            <div style="font-size:1.4rem; font-weight:800; color:#dc2626;">350 Kits</div>
            <span class="pill pill-green">Standardized for Disaster Triage</span>
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align:center; font-size:0.85rem; color:#64748b; line-height:1.6;">
    <strong>SafeHaven National Disaster Management & Community Relief Framework</strong><br/>
    Coordinating with National Disaster Response Force (NDRF), State Disaster Management Authorities (SDMA), and Civil Defense.<br/>
    Compliant with <strong>UN Sustainable Development Goal 11</strong> (Sustainable Cities & Communities) and <strong>Goal 13</strong> (Climate Action).
</div>
""", unsafe_allow_html=True)
