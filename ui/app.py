"""
SafeHaven | National Disaster Management & Community Relief Portal
====================================================================
Comprehensive Pan-India Real-Time Disaster Response Platform
Aligned with:
  • UN SDG 11: Sustainable & Resilient Cities
  • UN SDG 13: Climate Action & Disaster Preparedness

Features:
- Pan-India Dense Disaster Mapping (50+ Real Zones) with OpenStreetMap
- Personalized "Disaster-Specific Action Assistant" (Flood, Cyclone, Landslide, Earthquake, Heatwave)
- Verified Emergency Shelter Database with Direct Helplines
- Real-Time Citizen Emergency Rescue Queue (SOS)
- Live National Disaster News & Official Bulletins
- Airdrop & Emergency Supply Packs
"""

import streamlit as st
import streamlit.components.v1 as components
import sys
import os
import json
import random
import math
from datetime import datetime

# Import Pan-India dataset, protocols, and live weather forecasting engine
# Ensure project root is on sys.path so core.live_weather imports reliably
_ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from pan_india_data import ALL_INDIA_DISASTER_ZONES, DISASTER_ASSISTANT_PROTOCOLS, LIVE_DISASTER_NEWS
from core.live_weather import (
    RAIN_THRESHOLD_HEAVY_24H,
    build_live_weather_bulletins,
    enrich_zones_with_weather,
    fetch_live_weather_batch,
)
from core.live_disasters import (
    fetch_gdacs_live_events,
    fetch_reliefweb_india_disasters,
    compute_zone_resource_needs,
)
from core.relief_dispatch import (
    build_sos_dispatch_email,
    get_relief_authority,
    load_sos_queue,
    save_sos_queue,
    send_smtp_dispatch,
)

# -----------------------------------------------------------------------------
# 1. PAGE SETUP & CLEAN CIVIC STYLING
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="SafeHaven India | National Disaster Management Portal",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional Civic Design (Clean Government / Relief Portal Aesthetic)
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
    .pill-purple { background: #f3e8ff; color: #6b21a8; }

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
    .news-card:hover { transform: translateX(3px); }

    /* Assistant Card */
    .assistant-card {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. LIVE WEATHER CACHE & SESSION STATE
# -----------------------------------------------------------------------------
@st.cache_data(ttl=600, show_spinner="Fetching live rainfall & weather telemetry...")
def load_live_weather():
    return fetch_live_weather_batch(ALL_INDIA_DISASTER_ZONES)

@st.cache_data(ttl=300, show_spinner="Fetching live GDACS disaster events...")
def load_gdacs_events():
    return fetch_gdacs_live_events()

@st.cache_data(ttl=600, show_spinner="Fetching ReliefWeb India disaster reports...")
def load_reliefweb():
    return fetch_reliefweb_india_disasters()

# Load all live data at module level (before sidebar / filter code)
weather_by_id, weather_meta = load_live_weather()
gdacs_events, gdacs_meta = load_gdacs_events()
reliefweb_events, rw_meta = load_reliefweb()

# Enrich ALL zones with live weather immediately
enriched_zones = enrich_zones_with_weather(ALL_INDIA_DISASTER_ZONES, weather_by_id)


if "selected_state_filter" not in st.session_state:
    st.session_state.selected_state_filter = "All India (Nationwide Overview)"

if "selected_hazard_filter" not in st.session_state:
    st.session_state.selected_hazard_filter = "All Hazards"

if "rain_filter" not in st.session_state:
    st.session_state.rain_filter = "All Rainfall Levels"

_SOS_QUEUE_FILE = os.path.join(_ROOT_DIR, "data", "sos_queue.json")
_DEFAULT_SOS_REPORTS = [
    {"id": "SOS-IN-901", "time": "5 mins ago", "state": "Odisha", "district": "Puri", "zone_name": "Puri & Konark Coastal Belt", "lat": 19.8135, "lon": 85.8312, "disaster_type": "Cyclone / Heavy Winds", "location": "Puri Waterfront & Pilgrim Town, Odisha", "people": 5, "need": "Elderly stretcher transport & potable water", "phone": "+91 98310 xxxxx", "status": "NDRF Inflatable Boat Dispatched"},
    {"id": "SOS-IN-900", "time": "16 mins ago", "state": "Assam", "district": "Cachar", "zone_name": "Silchar Barak Valley", "lat": 24.8333, "lon": 92.7789, "disaster_type": "Flood / Inundation", "location": "Silchar Barak Valley, Assam", "people": 11, "need": "First floor flooded, need baby milk and dry rations", "phone": "+91 94350 xxxxx", "status": "Local SDRF En Route"},
    {"id": "SOS-IN-899", "time": "30 mins ago", "state": "Kerala", "district": "Wayanad", "zone_name": "Wayanad (Meppadi, Mundakkai, Chooralmala)", "lat": 11.5534, "lon": 76.1260, "disaster_type": "Landslide / Road Cut-Off", "location": "Meppadi & Chooralmala, Wayanad, Kerala", "people": 7, "need": "Mudslide cut off access road, need air-drop rations", "phone": "+91 98470 xxxxx", "status": "Air Force Utility Helicopter Assigned"},
    {"id": "SOS-IN-898", "time": "42 mins ago", "state": "Maharashtra", "district": "Mumbai", "zone_name": "Mumbai Coastal & Mithi River Basin", "lat": 19.0760, "lon": 72.8777, "disaster_type": "Flood / Inundation", "location": "Kurla Central Lowlands, Mumbai, Maharashtra", "people": 4, "need": "Power cut & water entered ground floor", "phone": "+91 98200 xxxxx", "status": "Relocated to BKC Dome"},
    {"id": "SOS-IN-897", "time": "55 mins ago", "state": "Andhra Pradesh", "district": "NTR District", "zone_name": "Vijayawada & Krishna River Basin", "lat": 16.5062, "lon": 80.6480, "disaster_type": "Flood / Inundation", "location": "Singhnagar & Budameru Canal, Vijayawada, AP", "people": 8, "need": "Ground floor submerged, family on terrace", "phone": "+91 98480 xxxxx", "status": "Rescue Boat En Route"},
]

if "citizen_sos_reports" not in st.session_state:
    st.session_state.citizen_sos_reports = load_sos_queue(_SOS_QUEUE_FILE, _DEFAULT_SOS_REPORTS)

# -----------------------------------------------------------------------------
# 3. SIDEBAR: STATE & HAZARD FILTERS + OFFICIAL HELPLINES
# -----------------------------------------------------------------------------
with st.sidebar:
    st.image("https://img.icons8.com/color/96/india.png", width=54)
    st.title("National Disaster Desk")
    st.caption("Government of India • Civil Defense & NDRF")

    # State Selector
    all_states = sorted(list(set(z["state"] for z in ALL_INDIA_DISASTER_ZONES)))
    state_choices = ["All India (Nationwide Overview)"] + all_states
    
    st.markdown("### 🇮🇳 Territory Filter")
    picked_state = st.selectbox("Select State / Region:", state_choices, index=state_choices.index(st.session_state.selected_state_filter))
    
    if picked_state != st.session_state.selected_state_filter:
        st.session_state.selected_state_filter = picked_state
        st.rerun()

    # Hazard Type Filter
    all_hazards = ["All Hazards", "Flood", "Cyclone", "Landslide", "Heatwave"]
    picked_hazard = st.selectbox("Filter by Disaster Type:", all_hazards, index=all_hazards.index(st.session_state.selected_hazard_filter))
    if picked_hazard != st.session_state.selected_hazard_filter:
        st.session_state.selected_hazard_filter = picked_hazard
        st.rerun()

    rain_choices = [
        "All Rainfall Levels",
        "Active Rain (≥ 1 mm / 24h)",
        "Moderate+ Rain (≥ 15.6 mm / 24h)",
        "Heavy+ Rain (≥ 64.5 mm / 24h)",
    ]
    picked_rain = st.selectbox(
        "Filter by 24h Rain Forecast:",
        rain_choices,
        index=rain_choices.index(st.session_state.rain_filter),
    )
    if picked_rain != st.session_state.rain_filter:
        st.session_state.rain_filter = picked_rain
        st.rerun()

    st.markdown("---")
    st.markdown("### 🌦️ Live Intelligence Feeds")
    if weather_meta.get("source") == "live_open_meteo":
        st.success(f"🟢 **Open-Meteo Live** ({len(ALL_INDIA_DISASTER_ZONES)} zones)\n\nUpdated: {weather_meta['fetched_at']}")
    else:
        st.warning(f"🟡 **Open-Meteo Fallback**\n\nUpdated: {weather_meta['fetched_at']}")

    gdacs_label = "🟢 **GDACS UN Feed Live**" if gdacs_meta.get("source") == "gdacs_live" else "🟡 **GDACS Fallback**"
    rw_label = "🟢 **ReliefWeb UN Live**" if rw_meta.get("source") == "reliefweb_live" else "🟡 **ReliefWeb Fallback**"
    st.caption(f"{gdacs_label} ({len(gdacs_events)} India events)\n\n{rw_label} ({len(reliefweb_events)} reports)")

    if st.button("🔄 Refresh All Live Feeds", use_container_width=True):
        load_live_weather.clear()
        load_gdacs_events.clear()
        load_reliefweb.clear()
        st.rerun()

    st.markdown("---")
    st.markdown("### 🚨 24x7 Official Emergency Lines")
    st.markdown("""
    - **National Emergency Response Support:** 👉 **`112`**
    - **NDMA National Control Room:** 👉 **`011-26701728`**
    - **NDRF 24x7 Disaster HQ:** 👉 **`011-24363260`**
    - **Ambulance Triage Services:** 👉 **`108`**
    - **State Disaster Management (SDMA):** 👉 **`1070`**
    - **District Emergency Operations (DEOC):** 👉 **`1077`**
    """)
    st.caption("All lines are toll-free and functional across all telecom networks in India.")

# Apply filters to the already-enriched zones
filtered_zones = enriched_zones
if st.session_state.selected_state_filter != "All India (Nationwide Overview)":
    filtered_zones = [z for z in filtered_zones if z["state"] == st.session_state.selected_state_filter]

if st.session_state.selected_hazard_filter != "All Hazards":
    filtered_zones = [z for z in filtered_zones if z.get("disaster_type") == st.session_state.selected_hazard_filter]

if st.session_state.rain_filter == "Active Rain (≥ 1 mm / 24h)":
    filtered_zones = [z for z in filtered_zones if z.get("forecast_24h_mm", 0.0) >= 1.0 or z.get("live_rain_now_mm", 0.0) > 0.0]
elif st.session_state.rain_filter == "Moderate+ Rain (≥ 15.6 mm / 24h)":
    filtered_zones = [z for z in filtered_zones if z.get("forecast_24h_mm", 0.0) >= 15.6 or z.get("peak_hourly_mm", 0.0) >= 5.0]
elif st.session_state.rain_filter == "Heavy+ Rain (≥ 64.5 mm / 24h)":
    filtered_zones = [
        z for z in filtered_zones
        if z.get("forecast_24h_mm", 0.0) >= RAIN_THRESHOLD_HEAVY_24H or z.get("peak_hourly_mm", 0.0) >= 15.0
    ]

if st.session_state.selected_state_filter == "All India (Nationwide Overview)":
    map_center = [22.5937, 78.9629]
    map_zoom = 5
else:
    map_center = [filtered_zones[0]["lat"], filtered_zones[0]["lon"]] if filtered_zones else [22.5937, 78.9629]
    map_zoom = 8

# -----------------------------------------------------------------------------
# 4. TOP CIVIC BANNER & METRICS
# -----------------------------------------------------------------------------
st.markdown(f"""
<div class="nat-header">
    <div>
        <span class="live-dot"></span>
        <span style="font-size:1.15rem; font-weight:800; letter-spacing:0.02em;">SAFEHAVEN NATIONAL DISASTER MANAGEMENT PLATFORM</span>
        <span style="font-size:0.85rem; opacity:0.85; margin-left:14px;">| Live Common Operating Picture (COP)</span>
    </div>
    <div style="font-size:0.85rem; color:#cbd5e1;">
        Territory: <strong style="color:#ffffff;">{st.session_state.selected_state_filter}</strong> &nbsp;|&nbsp; Threat Filter: <strong style="color:#ffffff;">{st.session_state.selected_hazard_filter}</strong> &nbsp;|&nbsp; Active Zones: <strong style="color:#ffffff;">{len(filtered_zones)}</strong>
    </div>
</div>
""", unsafe_allow_html=True)

# Main Title & SDG Badges
c_tit, c_sdg = st.columns([3, 1])
with c_tit:
    st.title("🛡️ National Disaster Early Warning, Evacuation & Relief Portal")
    st.markdown("Real-time decision support mapping, verified high-ground shelter allocation, customized survival protocols, and emergency community SOS assistance across India.")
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
tot_red_alerts = sum(1 for z in filtered_zones if z.get("effective_status", z["status"]) == "Red Alert")
heavy_rain_zones = [
    z for z in filtered_zones
    if z.get("rain_alert_level") in ("Heavy Rain", "Very Heavy Rain", "Extremely Heavy Rain")
]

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

if not filtered_zones:
    c_empty, c_btn = st.columns([4, 1])
    with c_empty:
        st.info(
            f"ℹ️ **0 zones match your current filters** (`{st.session_state.selected_state_filter}` • "
            f"`{st.session_state.selected_hazard_filter}` • `{st.session_state.rain_filter}`). "
            "In live weather mode, no monitored zone currently meets that rainfall threshold."
        )
    with c_btn:
        if st.button("🔄 Reset Filters", use_container_width=True):
            st.session_state.selected_state_filter = "All India (Nationwide Overview)"
            st.session_state.selected_hazard_filter = "All Hazards"
            st.session_state.rain_filter = "All Rainfall Levels"
            st.rerun()

if heavy_rain_zones:
    top_rain_zone = max(heavy_rain_zones, key=lambda x: x.get("forecast_24h_mm", 0.0))
    st.warning(
        f"⛈️ **Live Heavy Rain & Flood Early Warning:** {len(heavy_rain_zones)} zone(s) forecasted for Heavy to Extremely Heavy Rain in the next 24h. "
        f"Highest: **{top_rain_zone['name']} ({top_rain_zone['state']})** — **{top_rain_zone['forecast_24h_mm']} mm / 24h** "
        f"(Peak {top_rain_zone['peak_hourly_mm']} mm/h)."
    )

st.write("")

# -----------------------------------------------------------------------------
# 5. CORE WORKSPACES (TABS)
# -----------------------------------------------------------------------------
tab_map, tab_rain, tab_assistant, tab_news, tab_shelters, tab_sos, tab_airdrop = st.tabs([
    "🗺️ Pan-India Live Interactive Map",
    "🌧️ Live Heavy Rain & Flood Forecast",
    "🎯 Disaster-Specific Action Assistant",
    "📰 Live Disaster News & Official Bulletins",
    "🏥 Find Verified Shelters Across India",
    "🆘 Citizen Emergency Rescue Queue",
    "🚁 Aerial Airdrop & Emergency Packs"
])

# =============================================================================
# WORKSPACE 1: PAN-INDIA DENSE INTERACTIVE MAP
# =============================================================================
with tab_map:
    st.markdown("### 🗺️ Pan-India Disaster Early Warning & Shelter Map")
    st.caption("Displays 50+ real-time floodplains, coastal storm surge zones, landslide corridors, and verified government emergency shelters across the country.")

    # High-density Interactive Leaflet Map with OpenStreetMap + Live Rain Radar + Forecast Rings
    map_zones = [
        {
            "id": z["id"],
            "name": z["name"],
            "district": z.get("district", ""),
            "state": z["state"],
            "disaster_type": z.get("disaster_type", "Natural Hazard"),
            "basin": z.get("basin", ""),
            "elevation_m": z.get("elevation_m", 0),
            "hazard": z["hazard"],
            "lat": z["lat"],
            "lon": z["lon"],
            "pop_at_risk": z["pop_at_risk"],
            "ndrf_teams": z.get("ndrf_teams", 1),
            "evacuation_route": z.get("evacuation_route", "District Highway"),
            "hospital_near": z.get("hospital_near", "District Hospital"),
            "shelter_near": z["shelter_near"],
            "shelter_cap": z["shelter_cap"],
            "shelter_free": z["shelter_free"],
            "shelter_lat": z.get("shelter_lat", z["lat"] + 0.025),
            "shelter_lon": z.get("shelter_lon", z["lon"] + 0.025),
            "shelter_address": z.get("shelter_address", z["shelter_near"]),
            "shelter_type": z.get("shelter_type", "Designated Shelter"),
            "status": z.get("effective_status", z["status"]),
            "base_status": z["status"],
            "escalated": z.get("escalated", False),
            "helpline": z["helpline"],
            "live_rain_now_mm": z.get("live_rain_now_mm", 0.0),
            "forecast_24h_mm": z.get("forecast_24h_mm", 0.0),
            "forecast_72h_mm": z.get("forecast_72h_mm", 0.0),
            "peak_hourly_mm": z.get("peak_hourly_mm", 0.0),
            "rain_prob_max": z.get("rain_prob_max", 0),
            "wind_kmh": z.get("wind_kmh", 0.0),
            "wind_gusts_kmh": z.get("wind_gusts_kmh", 0.0),
            "temp_c": z.get("temp_c", 28.0),
            "feels_like_c": z.get("feels_like_c", 28.0),
            "humidity_pct": z.get("humidity_pct", 70),
            "pressure_hpa": z.get("pressure_hpa", 1010.0),
            "cloud_cover_pct": z.get("cloud_cover_pct", 40),
            "weather_summary": z.get("weather_summary", "Active Weather"),
            "rain_alert_level": z.get("rain_alert_level", "Normal / Light"),
            "rain_alert_color": z.get("rain_alert_color", "#16a34a"),
            "triggered_hazards": z.get("triggered_hazards", []),
        }
        for z in filtered_zones
    ]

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
            <strong>Pan-India Live Map Legend:</strong><br/>
            🔴 <strong>Red / Orange Marker:</strong> Disaster Hazard Zone (Live-Escalated)<br/>
            🟣 <strong>Diamond Marker:</strong> Live GDACS UN Global Disaster Alert<br/>
            🔵 <strong>Blue / Purple Ring:</strong> Heavy Rain &amp; Flood Forecast Footprint (24h)<br/>
            🌧️ <strong>Live Rain Radar:</strong> Toggle satellite radar in top-right layers<br/>
            🟢 <strong>Green Marker:</strong> Verified Safe Shelter (Real Coordinates &amp; Beds)<br/>
            📍 Click any marker for live telemetry, shelter navigation &amp; helplines.
        </div>
        <script>
            var center = {json.dumps(map_center)};
            var zoom = {map_zoom};
            var map = L.map('national_map', {{ minZoom: 4, maxZoom: 18 }}).setView(center, zoom);

            // 100% Free OpenStreetMap Global Tiles (Double braces for Python f-string escaping)
            var osmLayer = L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                maxNativeZoom: 19,
                maxZoom: 18,
                attribution: '&copy; OpenStreetMap contributors'
            }}).addTo(map);

            var hazardLayer = L.layerGroup().addTo(map);
            var gdacsLayer = L.layerGroup().addTo(map);
            var rainRingLayer = L.layerGroup().addTo(map);
            var shelterLayer = L.layerGroup().addTo(map);
            var sosLayer = L.layerGroup().addTo(map);

            var layerControl = L.control.layers(
                {{ "OpenStreetMap": osmLayer }},
                {{
                    "🚨 Disaster Hazard Zones": hazardLayer,
                    "🌍 Live GDACS UN Alerts": gdacsLayer,
                    "🌧️ Heavy Rain & Flood Forecast Rings": rainRingLayer,
                    "🏥 Verified Safe Shelters": shelterLayer,
                    "🆘 Citizen SOS Requests": sosLayer
                }},
                {{ collapsed: false }}
            ).addTo(map);

            // Live RainViewer Precipitation Radar Overlay
            // maxNativeZoom: 7 prevents "Zoom level not supported" errors when zooming into cities/states
            fetch('https://api.rainviewer.com/public/weather-maps.json')
                .then(function(r) {{ return r.json(); }})
                .then(function(data) {{
                    if (data && data.radar && data.radar.past && data.radar.past.length > 0) {{
                        var latest = data.radar.past[data.radar.past.length - 1];
                        var radarLayer = L.tileLayer(data.host + latest.path + '/256/{{z}}/{{x}}/{{y}}/2/1_1.png', {{
                            maxNativeZoom: 7,
                            maxZoom: 18,
                            opacity: 0.50,
                            zIndex: 450,
                            attribution: 'RainViewer Live Weather Radar'
                        }});
                        radarLayer.addTo(map);
                        layerControl.addOverlay(radarLayer, '🛰️ Live Rain Radar (RainViewer)');
                    }}
                }})
                .catch(function() {{}});

            var zones = {json.dumps(map_zones)};
            
            for (var i = 0; i < zones.length; i++) {{
                var z = zones[i];

                // 0. Heavy Rain & Flood Forecast Footprint Ring (when rain >= 15.6mm/24h or >= 5mm/h)
                if (z.forecast_24h_mm >= 15.6 || z.peak_hourly_mm >= 5.0) {{
                    var ringRadiusMeters = Math.min(85000, 18000 + z.forecast_24h_mm * 320);
                    var ringColor = z.forecast_24h_mm >= 204.5 ? '#9333ea' : (z.forecast_24h_mm >= 64.5 ? '#2563eb' : '#0284c7');
                    var rainRing = L.circle([z.lat, z.lon], {{
                        radius: ringRadiusMeters,
                        color: ringColor,
                        weight: 2,
                        dashArray: '5, 5',
                        fillColor: ringColor,
                        fillOpacity: z.forecast_24h_mm >= 64.5 ? 0.22 : 0.12
                    }}).addTo(rainRingLayer);

                    rainRing.bindTooltip(
                        "🌧️ " + z.name + ": " + z.forecast_24h_mm + " mm / 24h (" + z.rain_alert_level + ")"
                    );
                }}

                // 1. Hazard Zone Marker
                var hazMarker = L.circleMarker([z.lat, z.lon], {{
                    radius: Math.max(12, Math.min(22, z.pop_at_risk / 4000)),
                    fillColor: z.status === 'Red Alert' ? '#dc2626' : (z.status === 'Orange Alert' ? '#ea580c' : '#ca8a04'),
                    color: '#ffffff',
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 0.85
                }}).addTo(hazardLayer);

                var triggersHtml = (z.triggered_hazards && z.triggered_hazards.length > 0)
                    ? "<br/>• <strong style='color:#9333ea;'>Live Triggers:</strong> " + z.triggered_hazards.join(", ")
                    : "";
                var escalatedBadge = z.escalated ? " <span style='color:#dc2626; font-weight:bold;'>(↑ Live Escalated)</span>" : "";

                hazMarker.bindPopup(
                    "<div style='min-width:270px; font-size:12.5px; line-height:1.45;'>" +
                    "<strong style='font-size:14px; color:#b91c1c;'>🚨 " + z.name + " (" + z.state + ")</strong><br/>" +
                    "• District / Basin: <strong>" + z.district + "</strong> • " + z.basin + " (" + z.elevation_m + "m)<br/>" +
                    "• Disaster: <strong>" + (z.disaster_type || 'Natural Hazard') + "</strong> — " + z.hazard + "<br/>" +
                    "• Population at Risk: <strong>" + z.pop_at_risk.toLocaleString() + "</strong> | NDRF Teams: <strong>" + z.ndrf_teams + "</strong><br/>" +
                    "• Alert Level: <span style='background:#fee2e2; color:#991b1b; padding:2px 6px; border-radius:4px; font-weight:bold;'>" + z.status + "</span>" + escalatedBadge + "<br/>" +
                    "<hr style='margin:6px 0; border:none; border-top:1px solid #e2e8f0;'/>" +
                    "<strong style='color:#0284c7;'>🌧️ Live Weather &amp; Rain Forecast (" + z.weather_summary + "):</strong><br/>" +
                    "• Rain Now: <strong>" + z.live_rain_now_mm + " mm/h</strong> | Prob: <strong>" + z.rain_prob_max + "%</strong><br/>" +
                    "• 24h Forecast: <strong>" + z.forecast_24h_mm + " mm</strong> (Peak: <strong>" + z.peak_hourly_mm + " mm/h</strong>) | 72h: <strong>" + z.forecast_72h_mm + " mm</strong><br/>" +
                    "• Wind: <strong>" + z.wind_kmh + " km/h</strong> (Gusts: " + z.wind_gusts_kmh + " km/h) | Pressure: <strong>" + z.pressure_hpa + " hPa</strong><br/>" +
                    "• Temp: <strong>" + z.temp_c + "°C</strong> (Feels " + z.feels_like_c + "°C) | Humidity: <strong>" + z.humidity_pct + "%</strong><br/>" +
                    "• Rain Alert: <strong style='color:" + z.rain_alert_color + ";'>" + z.rain_alert_level + "</strong>" +
                    triggersHtml +
                    "<hr style='margin:6px 0; border:none; border-top:1px solid #e2e8f0;'/>" +
                    "• 🛣️ Evac Route: <strong>" + z.evacuation_route + "</strong><br/>" +
                    "• 🏥 Trauma Hospital: <strong>" + z.hospital_near + "</strong><br/>" +
                    "• 📞 Helpline: <strong>" + z.helpline + " / 112</strong>" +
                    "</div>",
                    {{ maxWidth: 340 }}
                );

                // 2. Verified Safe Shelter Marker (Real Coordinates)
                var shelterLat = z.shelter_lat;
                var shelterLon = z.shelter_lon;
                
                var shMarker = L.circleMarker([shelterLat, shelterLon], {{
                    radius: 11,
                    fillColor: '#16a34a',
                    color: '#ffffff',
                    weight: 2.5,
                    opacity: 1,
                    fillOpacity: 0.95
                }}).addTo(shelterLayer);

                var mapsNavUrl = "https://www.google.com/maps/dir/?api=1&origin=" + z.lat + "," + z.lon + "&destination=" + shelterLat + "," + shelterLon;
                shMarker.bindPopup(
                    "<div style='min-width:240px; font-size:12.5px; line-height:1.45;'>" +
                    "<strong style='font-size:14px; color:#15803d;'>🏥 " + z.shelter_near + "</strong><br/>" +
                    "• Type: <strong>" + z.shelter_type + "</strong><br/>" +
                    "• Address: <strong>" + z.shelter_address + "</strong> (" + z.state + ")<br/>" +
                    "• Free Beds Available: <strong style='color:#15803d;'>" + z.shelter_free.toLocaleString() + "</strong> / " + z.shelter_cap.toLocaleString() + "<br/>" +
                    "• Facilities: <strong>Free Meals, Doctors, Power Backup</strong><br/>" +
                    "• Emergency Helpline: <strong>" + z.helpline + " / 112</strong><br/>" +
                    "<a href='" + mapsNavUrl + "' target='_blank' style='display:inline-block; margin-top:6px; color:#0284c7; font-weight:bold;'>📍 Open Evacuation Route in Google Maps &rarr;</a>" +
                    "</div>"
                );

                // Line connecting hazard zone to nearest real shelter
                L.polyline([[z.lat, z.lon], [shelterLat, shelterLon]], {{
                    color: '#0284c7',
                    weight: 2,
                    opacity: 0.65,
                    dashArray: '4, 6'
                }}).addTo(shelterLayer);
            }}

            // 3. Live GDACS UN Global Disaster Events Layer
            var gdacsEvents = {json.dumps(gdacs_events)};
            for (var g = 0; g < gdacsEvents.length; g++) {{
                var ev = gdacsEvents[g];
                if (!ev.lat || !ev.lon) continue;
                var evColor = ev.alert_level === 'Red' ? '#7c3aed' : (ev.alert_level === 'Orange' ? '#db2777' : '#0d9488');
                var gdMarker = L.marker([ev.lat, ev.lon], {{
                    icon: L.divIcon({{
                        className: 'gdacs-diamond',
                        html: "<div style='width:18px;height:18px;background:" + evColor + ";border:2px solid #fff;transform:rotate(45deg);box-shadow:0 0 10px " + evColor + ";'></div>",
                        iconSize: [18, 18],
                        iconAnchor: [9, 9]
                    }})
                }}).addTo(gdacsLayer);

                gdMarker.bindPopup(
                    "<div style='min-width:250px; font-size:12.5px; line-height:1.45;'>" +
                    "<strong style='font-size:13.5px; color:" + evColor + ";'>🌍 " + ev.source + ": " + ev.title + "</strong><br/>" +
                    "• Event Type: <strong>" + ev.event_type + "</strong> | Alert: <strong>" + ev.alert_level + "</strong><br/>" +
                    "• Population Affected: <strong>" + ev.population_affected + "</strong><br/>" +
                    "• Details: " + ev.description + "<br/>" +
                    "<a href='" + ev.link + "' target='_blank' style='display:inline-block; margin-top:6px; color:#0284c7; font-weight:bold;'>🔗 View Official GDACS Bulletin &rarr;</a>" +
                    "</div>"
                );
            }}

            // 4. Active Citizen SOS Rescue Requests Layer
            var sosReports = {json.dumps(st.session_state.citizen_sos_reports)};
            for (var s = 0; s < sosReports.length; s++) {{
                var sr = sosReports[s];
                if (!sr.lat || !sr.lon) continue;
                var sosMarker = L.marker([sr.lat, sr.lon], {{
                    icon: L.divIcon({{
                        className: 'sos-badge',
                        html: "<div style='background:#dc2626;color:#fff;font-weight:800;font-size:10px;padding:2px 5px;border-radius:4px;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,0.4);'>SOS</div>",
                        iconSize: [34, 20],
                        iconAnchor: [17, 10]
                    }})
                }}).addTo(sosLayer);

                sosMarker.bindPopup(
                    "<div style='min-width:230px; font-size:12.5px; line-height:1.45;'>" +
                    "<strong style='color:#dc2626;'>🆘 " + sr.id + " — " + sr.location + "</strong><br/>" +
                    "• Stranded: <strong>" + sr.people + " citizens</strong><br/>" +
                    "• Urgent Need: <strong>" + sr.need + "</strong><br/>" +
                    "• Status: <strong>" + sr.status + "</strong>" +
                    "</div>"
                );
            }}
        </script>
    </body>
    </html>
    """
    components.html(map_html, height=650)
    st.info("💡 **Tip:** Click on any marker on the map to view live threat levels, 24h/72h rainfall forecasts, nearest emergency shelter capacity, and direct state helplines.")

# =============================================================================
# WORKSPACE 1B: LIVE HEAVY RAIN & FLOOD FORECAST
# =============================================================================
with tab_rain:
    st.markdown("### 🌧️ Live Heavy Rain Forecasting & Compound Disaster Alerts")
    st.write("Real-time 72-hour precipitation telemetry (Open-Meteo) evaluated against **IMD Heavy Rain thresholds** (≥64.5 mm/24h Heavy, ≥115.6 mm/24h Very Heavy, ≥204.5 mm/24h Extremely Heavy) to trigger flood, landslide, and cyclone alerts.")

    rain_sorted = sorted(
        filtered_zones,
        key=lambda z: (z.get("forecast_24h_mm", 0.0), z.get("peak_hourly_mm", 0.0)),
        reverse=True,
    )
    escalated_count = sum(1 for z in filtered_zones if z.get("escalated"))
    max_24h_mm = max((z.get("forecast_24h_mm", 0.0) for z in filtered_zones), default=0.0)

    rc1, rc2, rc3 = st.columns(3)
    rc1.metric("Zones with Heavy+ Rain (≥64.5mm/24h)", len(heavy_rain_zones))
    rc2.metric("Peak 24h Forecasted Rainfall", f"{max_24h_mm:.1f} mm")
    rc3.metric("Live Weather-Escalated Alerts", escalated_count)

    st.markdown("---")
    if not rain_sorted:
        st.info("No zones match the current territory/hazard filter.")
    else:
        r_col1, r_col2 = st.columns([1.15, 1])
        with r_col1:
            st.markdown("#### 🚨 Priority Rainfall & Flood/Landslide Watchlist")
            for z in rain_sorted[:10]:
                triggers = ", ".join(z.get("triggered_hazards") or ["Monitoring normal threshold"])
                esc_tag = " • ↑ LIVE ESCALATED" if z.get("escalated") else ""
                st.markdown(f"""
                <div style="background:#ffffff; border:1px solid #e2e8f0; border-left:5px solid {z.get('rain_alert_color', '#0284c7')}; border-radius:8px; padding:12px 16px; margin-bottom:10px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <strong style="color:#0f172a; font-size:0.98rem;">{z['name']} ({z['state']})</strong>
                        <span style="font-size:0.78rem; font-weight:700; color:{z.get('rain_alert_color', '#0284c7')};">{z.get('rain_alert_level', 'Normal')}{esc_tag}</span>
                    </div>
                    <div style="font-size:0.85rem; color:#334155; margin:6px 0;">
                        💧 <strong>24h Forecast:</strong> {z.get('forecast_24h_mm', 0.0)} mm &nbsp;|&nbsp;
                        <strong>72h:</strong> {z.get('forecast_72h_mm', 0.0)} mm &nbsp;|&nbsp;
                        <strong>Peak:</strong> {z.get('peak_hourly_mm', 0.0)} mm/h &nbsp;|&nbsp;
                        <strong>Now:</strong> {z.get('live_rain_now_mm', 0.0)} mm/h
                    </div>
                    <div style="font-size:0.82rem; color:#475569;">
                        🌬️ Wind: <strong>{z.get('wind_kmh', 0.0)} km/h</strong> (Gusts {z.get('wind_gusts_kmh', 0.0)}) &nbsp;|&nbsp;
                        🌡️ {z.get('temp_c', 28.0)}°C &nbsp;|&nbsp;
                        💧 RH {z.get('humidity_pct', 70)}% &nbsp;|&nbsp;
                        🧭 {z.get('pressure_hpa', 1010.0)} hPa<br/>
                        ⚠️ <strong>Triggers:</strong> {triggers} &nbsp;|&nbsp;
                        🛡️ <strong>NDRF Teams:</strong> {z.get('ndrf_teams', 1)}
                    </div>
                </div>
                """, unsafe_allow_html=True)

        with r_col2:
            st.markdown("#### 📊 72-Hour Hourly Rainfall Forecast")
            zone_labels = [f"{z['name']} ({z['state']}) — {z.get('forecast_24h_mm', 0.0)} mm/24h" for z in rain_sorted]
            picked_idx = st.selectbox("Inspect Zone 72h Forecast:", range(len(rain_sorted)), format_func=lambda idx: zone_labels[idx])
            sel_zone = rain_sorted[picked_idx]

            times = sel_zone.get("hourly_times", [])
            precips = sel_zone.get("hourly_precip", [])
            probs = sel_zone.get("hourly_prob", [])

            if times and precips:
                short_times = [t[-5:] if len(t) >= 5 and "T" in t else t for t in times]
                chart_rows = {
                    f"{i:02d} ({short_times[i]})": precips[i]
                    for i in range(min(len(short_times), len(precips)))
                }
                st.caption(f"Hourly Precipitation (mm/h) for **{sel_zone['name']}** — Max Rain Prob: **{sel_zone.get('rain_prob_max', 0)}%**")
                st.bar_chart(chart_rows, height=280)
            else:
                st.info("Hourly forecast series unavailable for this zone.")

            if sel_zone.get("triggered_hazards"):
                st.error(f"**Active Compound Triggers:** {', '.join(sel_zone['triggered_hazards'])}")
            st.info(f"🏥 **Nearest Shelter:** {sel_zone['shelter_near']} ({sel_zone['shelter_free']:,} free beds) • Helpline: **{sel_zone['helpline']} / 112**")

# =============================================================================
# WORKSPACE 2: DISASTER-SPECIFIC ACTION ASSISTANT (USER'S KEY SUGGESTION)
# =============================================================================
with tab_assistant:
    st.markdown("### 🎯 Disaster-Specific Action Assistant & Immediate Survival Protocols")
    st.write("Different disasters demand completely different life-saving responses. Select the exact crisis you or your community are currently facing to receive targeted, step-by-step guidance, essential emergency kit items, and tailored SOS recommendations:")

    chosen_disaster = st.radio(
        "👉 What disaster are you or your family currently facing?",
        ["Flood", "Cyclone", "Landslide", "Earthquake", "Heatwave"],
        horizontal=True
    )

    proto = DISASTER_ASSISTANT_PROTOCOLS[chosen_disaster]

    st.markdown(f"""
    <div class="assistant-card" style="border-left:6px solid {proto['color']};">
        <h3 style="margin:0 0 12px 0; color:#0f172a;">{proto['title']}</h3>
    </div>
    """, unsafe_allow_html=True)

    ast_col1, ast_col2 = st.columns([1.6, 1])
    with ast_col1:
        st.markdown("#### ⚡ Immediate Life-Saving Steps (Do These Right Now):")
        for step in proto["immediate_steps"]:
            st.markdown(f"- {step}")

        st.markdown("---")
        st.markdown(f"#### 🆘 Recommended SOS Request for {chosen_disaster}:")
        st.info(f"💡 If submitting an emergency request for {chosen_disaster}, request: **{proto['sos_recommended']}**.")

    with ast_col2:
        st.markdown("#### 🎒 Emergency Survival Go-Bag (Pack Immediately):")
        st.write("Keep these packed in a waterproof backpack near your door:")
        for it in proto["kit_items"]:
            st.markdown(f"""
            <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:6px; padding:8px 12px; margin-bottom:6px; font-size:0.88rem; color:#334155;">
                ✓ <strong>{it}</strong>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("""
        <div style="background:#fef2f2; border:1px solid #fecaca; border-radius:8px; padding:12px; margin-top:14px;">
            <strong style="color:#991b1b;">📞 Immediate Emergency Dispatch:</strong><br/>
            <span style="font-size:0.88rem; color:#7f1d1d;">Call <strong>112</strong> (National) or <strong>1070</strong> (State Disaster Authority). Lines are toll-free.</span>
        </div>
        """, unsafe_allow_html=True)

# =============================================================================
# WORKSPACE 3: LIVE DISASTER NEWS & OFFICIAL BULLETINS
# =============================================================================
with tab_news:
    st.markdown("### 📰 Real-Time Disaster News & Official Alerts Feed")
    st.write("Aggregated verified bulletins from the **India Meteorological Department (IMD)**, **National Disaster Response Force (NDRF)**, **Central Water Commission (CWC)**, and State Disaster Management Authorities.")

    n_col1, n_col2 = st.columns([2, 1])
    with n_col1:
        st.markdown("#### 🚨 Live GDACS UN Alerts, Weather & National Bulletins")
        gdacs_news = [
            {
                "agency": f"{ev['source']} ({ev['event_type']})",
                "time": ev.get("pub_date", "Live")[:16],
                "headline": ev["title"],
                "impact": f"{ev['description']} (Affected: {ev.get('population_affected', 'Unknown')})",
                "category": f"GDACS {ev['alert_level']}",
                "severity": ev["severity"],
            }
            for ev in gdacs_events[:4]
        ]
        rw_news = [
            {
                "agency": rw["source"],
                "time": rw["date"],
                "headline": rw["name"],
                "impact": f"UN OCHA Status: {rw['status']} • Type: {rw['type']}",
                "category": "UN ReliefWeb",
                "severity": "HIGH" if rw["status"] == "Alert" else "ADVISORY",
            }
            for rw in reliefweb_events[:4]
        ]
        live_weather_bulletins = build_live_weather_bulletins(filtered_zones, limit=4)
        combined_news = gdacs_news + live_weather_bulletins + rw_news + LIVE_DISASTER_NEWS
        for news in combined_news:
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
# WORKSPACE 4: FIND VERIFIED SHELTERS ACROSS INDIA
# =============================================================================
with tab_shelters:
    st.markdown("### 🏥 Find Safe Relief Shelters by State")
    st.write("District-wise database of verified high-ground cyclone sanctuaries, indoor stadiums, and hospital disaster complexes.")

    for z in filtered_zones:
        s_lat = z.get("shelter_lat", z["lat"])
        s_lon = z.get("shelter_lon", z["lon"])
        gmaps_url = f"https://www.google.com/maps/dir/?api=1&origin={z['lat']},{z['lon']}&destination={s_lat},{s_lon}"
        st.markdown(f"""
        <div style="background:#ffffff; border:1px solid #e2e8f0; border-radius:10px; padding:16px 20px; margin-bottom:12px; box-shadow:0 1px 3px rgba(0,0,0,0.04);">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <strong style="font-size:1.1rem; color:#0f172a;">{z['shelter_near']} <span style="font-size:0.82rem; font-weight:500; color:#64748b;">({z.get('shelter_type', 'Shelter')})</span></strong>
                <span class="pill pill-green">{z['shelter_free']:,} free beds available</span>
            </div>
            <div style="font-size:0.88rem; color:#475569; margin:6px 0;">
                📍 <strong>{z.get('shelter_address', z['shelter_near'])}</strong> — {z.get('district', '')}, {z['state']} ({z.get('basin', '')}) &nbsp;|&nbsp;
                Coords: <code>{s_lat:.4f}, {s_lon:.4f}</code> &nbsp;|&nbsp;
                Live Rain (24h): <strong>{z.get('forecast_24h_mm', 0.0)} mm</strong>
            </div>
            <div style="font-size:0.84rem; color:#334155; margin-bottom:4px;">
                🛣️ <strong>Evacuation Route:</strong> {z.get('evacuation_route', 'District Highway')} &nbsp;|&nbsp;
                🏥 <strong>Nearest Trauma Hospital:</strong> {z.get('hospital_near', 'District Hospital')} &nbsp;|&nbsp;
                🛡️ <strong>NDRF Teams:</strong> {z.get('ndrf_teams', 1)}
            </div>
            <div style="font-size:0.85rem; color:#166534;">
                ✓ <strong>Total Capacity:</strong> {z['shelter_cap']:,} beds &nbsp;|&nbsp; 
                ✓ <strong>Doctor On-Site:</strong> Yes &nbsp;|&nbsp; 
                ✓ <strong>Cooked Food:</strong> Available Free
            </div>
            <div style="font-size:0.88rem; color:#0284c7; font-weight:700; margin-top:6px;">
                📞 Helpline: <a href="tel:{z['helpline']}" style="color:#0284c7; text-decoration:none;">{z['helpline']} / 112</a>
                &nbsp;&nbsp;|&nbsp;&nbsp;
                <a href="{gmaps_url}" target="_blank" style="color:#0284c7; text-decoration:none;">🗺️ Open Directions in Google Maps &rarr;</a>
            </div>
        </div>
        """, unsafe_allow_html=True)

# =============================================================================
# WORKSPACE 5: CITIZEN EMERGENCY RESCUE QUEUE & STATE RELIEF DISPATCH
# =============================================================================
with tab_sos:
    st.markdown("### 🆘 Emergency Rescue, Boat & Food Assistance — Direct State/City Relief Dispatch")
    st.write("Select your State & City/Zone, specify urgent requirements, and dispatch an official SOS alert directly to the respective **State Disaster Management Authority (SDMA / SEOC)** and **NDRF Battalion**.")

    sos_col1, sos_col2 = st.columns([1.05, 1])
    with sos_col1:
        st.markdown("#### 📝 Register & Route Emergency SOS")
        user_state = st.selectbox("1. Select State / UT", all_states, key="sos_state_pick")
        state_zones = [z for z in enriched_zones if z["state"] == user_state]
        zone_options = [f"{z['name']} ({z.get('district', '')})" for z in state_zones]
        picked_zone_idx = st.selectbox(
            "2. Select City / District / Monitored Zone",
            range(len(state_zones)),
            format_func=lambda idx: zone_options[idx],
            key="sos_zone_pick",
        ) if state_zones else None
        selected_sos_zone = state_zones[picked_zone_idx] if picked_zone_idx is not None else None

        target_auth = get_relief_authority(user_state)
        st.info(
            f"📡 **Auto-Routed Relief Force for {user_state}:**\n\n"
            f"• **Authority:** {target_auth['agency']}\n"
            f"• **Control Room Email:** `{target_auth['email']}` (CC: `hq.ndrf@nic.in`)\n"
            f"• **Assigned NDRF:** {target_auth['ndrf']} | **Helpline:** `{target_auth['helpline']} / 112`"
        )

        with st.form("national_sos_form"):
            user_name = st.text_input("Name of Stranded Person / Family Head", placeholder="e.g. Subhashish Nayak")
            user_phone = st.text_input("Mobile Phone Number (Keep on power saver)", placeholder="e.g. +91 98610 xxxxx")
            user_disaster_type = st.selectbox("Current Disaster Threat", ["Flood / Inundation", "Cyclone / Heavy Winds", "Landslide / Road Cut-Off", "Earthquake Trapped", "Extreme Heatwave"])
            user_landmark = st.text_area("Exact Village / Street / Nearest Landmark / Water Depth", placeholder="e.g. Near Jagannath Temple, Ward No 4, water reached 3 feet, elderly person needs evacuation")
            people_cnt = st.number_input("Number of Stranded Persons", 1, 500, 4)

            help_types = st.multiselect("Urgent Requirements", [
                "Inflatable rescue boat (Water too deep)",
                "Elderly or patient stretcher / Ambulance transfer",
                "Clean drinking water & cooked food packets",
                "Infant baby formula / Milk powder",
                "Essential medicines (Insulin, BP, Dialysis patient)",
                "Helicopter airdrop (Road cut off)",
            ], default=["Clean drinking water & cooked food packets"])

            with st.expander("⚙️ Optional: Direct SMTP Auto-Email Configuration"):
                st.caption("Configure SMTP (e.g. Gmail App Password) to send immediately without opening your email app, or leave blank to use one-click Email Client / Dispatch Brief.")
                smtp_host = st.text_input("SMTP Host", value=os.environ.get("SAFEHAVEN_SMTP_HOST", "smtp.gmail.com"))
                smtp_port = st.number_input("SMTP Port", value=int(os.environ.get("SAFEHAVEN_SMTP_PORT", 587)), step=1)
                smtp_user = st.text_input("Sender Email", value=os.environ.get("SAFEHAVEN_SMTP_USER", ""))
                smtp_pass = st.text_input("App Password", value=os.environ.get("SAFEHAVEN_SMTP_PASS", ""), type="password")

            if st.form_submit_button("🚨 Register SOS & Prepare Relief Force Dispatch", type="primary", use_container_width=True):
                new_ticket_id = f"SOS-IN-{random.randint(910, 9999)}"
                zone_label = selected_sos_zone["name"] if selected_sos_zone else user_state
                district_label = selected_sos_zone.get("district", "") if selected_sos_zone else ""
                landmark_clean = user_landmark.strip() or zone_label
                new_ticket = {
                    "id": new_ticket_id,
                    "time": "Just now",
                    "created_at": datetime.now().strftime("%d %b %Y, %I:%M %p IST"),
                    "caller_name": user_name.strip() or "Citizen Reporter",
                    "state": user_state,
                    "district": district_label,
                    "zone_name": zone_label,
                    "lat": selected_sos_zone["lat"] if selected_sos_zone else None,
                    "lon": selected_sos_zone["lon"] if selected_sos_zone else None,
                    "disaster_type": user_disaster_type,
                    "landmark": landmark_clean,
                    "location": f"{landmark_clean[:45]}, {district_label}, {user_state}",
                    "people": int(people_cnt),
                    "need": ", ".join(help_types) if help_types else "Immediate rescue",
                    "phone": user_phone.strip() or "Not provided",
                    "status": f"Routed to {target_auth['agency']}",
                }

                dispatch = build_sos_dispatch_email(new_ticket, selected_sos_zone)
                if smtp_user and smtp_pass:
                    ok, smtp_msg = send_smtp_dispatch(
                        to_email=dispatch["to"],
                        subject=dispatch["subject"],
                        body=dispatch["body"],
                        smtp_host=smtp_host,
                        smtp_port=int(smtp_port),
                        smtp_user=smtp_user,
                        smtp_password=smtp_pass,
                        cc_email=dispatch["cc"],
                    )
                    if ok:
                        new_ticket["status"] = f"Emailed to {target_auth['email']}"
                        st.success(f"✅ {smtp_msg}")
                    else:
                        st.warning(f"⚠️ {smtp_msg} — Use the one-click email button below.")

                st.session_state.citizen_sos_reports.insert(0, new_ticket)
                save_sos_queue(_SOS_QUEUE_FILE, st.session_state.citizen_sos_reports)
                st.session_state.last_sos_dispatch = dispatch
                st.success(f"Emergency Ticket **{new_ticket_id}** saved & plotted on map! Click below to email **{target_auth['email']}**.")

        if "last_sos_dispatch" in st.session_state:
            d = st.session_state.last_sos_dispatch
            st.markdown("#### 📤 Dispatch Action Ready")
            dc1, dc2 = st.columns(2)
            with dc1:
                st.link_button(f"📧 Email {d['to']}", d["mailto_url"], use_container_width=True, type="primary")
            with dc2:
                st.download_button(
                    "📄 Download Dispatch Brief (.txt)",
                    data=d["body"],
                    file_name="sos_dispatch_brief.txt",
                    mime="text/plain",
                    use_container_width=True,
                )

    with sos_col2:
        st.markdown("#### 📋 Persistent Relief & Rescue Queue (Map-Linked)")
        for idx, report in enumerate(st.session_state.citizen_sos_reports):
            rep_state = report.get("state", "India")
            matching_zone = next((z for z in enriched_zones if z["name"] == report.get("zone_name")), None)
            rep_dispatch = build_sos_dispatch_email(report, matching_zone)
            st.markdown(f"""
            <div style="background:#ffffff; border:1px solid #e2e8f0; border-left:4px solid #dc2626; border-radius:8px; padding:14px; margin-bottom:8px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <strong style="color:#0f172a; font-size:0.95rem;">{report['id']} — {report['location']}</strong>
                    <span style="font-size:0.8rem; color:#64748b;">{report['time']}</span>
                </div>
                <div style="font-size:0.86rem; color:#334155; margin:6px 0;">
                    👥 <strong>{report['people']} citizens stranded</strong><br/>
                    • Urgent Need: <span style="color:#b91c1c; font-weight:600;">{report['need']}</span><br/>
                    • Contact: <code>{report['phone']}</code> &nbsp;|&nbsp; Authority: <code>{rep_dispatch['to']}</code>
                </div>
                <div>
                    <span class="pill pill-yellow">{report['status']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            ac1, ac2 = st.columns([1.4, 1])
            with ac1:
                st.link_button(f"📧 Mail {rep_state} Relief Force", rep_dispatch["mailto_url"], use_container_width=True)
            with ac2:
                if st.button("✅ Mark Dispatched", key=f"mark_disp_{report['id']}_{idx}", use_container_width=True):
                    st.session_state.citizen_sos_reports[idx]["status"] = f"Dispatched to {rep_dispatch['agency']}"
                    save_sos_queue(_SOS_QUEUE_FILE, st.session_state.citizen_sos_reports)
                    st.rerun()

# =============================================================================
# WORKSPACE 6: DYNAMIC RELIEF & AIRDROP RESOURCE PLANNER
# =============================================================================
with tab_airdrop:
    st.markdown("### 🚁 Live Relief Logistics & Aerial Airdrop Resource Planner")
    st.write("Dynamically calculates daily potable water, ready-to-eat meals, trauma kits, rescue boats, and helicopter sorties required across active disaster zones based on population at risk, shelter gaps, and live rainfall.")

    zone_needs = compute_zone_resource_needs(filtered_zones)
    if not zone_needs:
        st.info("No active zones match the current filters.")
    else:
        tot_water = sum(n["water_liters"] for n in zone_needs)
        tot_meals = sum(n["food_meals"] for n in zone_needs)
        tot_kits = sum(n["trauma_kits"] for n in zone_needs)
        tot_boats = sum(n["rescue_boats"] for n in zone_needs)
        tot_helis = sum(n["helicopters"] for n in zone_needs)
        tot_gap = sum(n["shelter_gap"] for n in zone_needs)

        ar1, ar2, ar3, ar4 = st.columns(4)
        ar1.metric("Daily Water Needed (3L/person)", f"{tot_water:,} L")
        ar2.metric("Daily Ready Meals Needed", f"{tot_meals:,}")
        ar3.metric("Trauma & Snakebite Kits", f"{tot_kits:,}")
        ar4.metric("Rescue Boats / Helicopters", f"{tot_boats} Boats • {tot_helis} Helis")

        st.caption(f"Total Shelter Capacity Deficit across selected zones: **{tot_gap:,} citizens** requiring temporary tented / airlift relief.")
        st.markdown("---")

        st.markdown("#### 🎯 Top Priority Dispatch Zones (Ranked by Live Urgency Score)")
        for n in zone_needs[:8]:
            urg_color = "#dc2626" if n["urgency_score"] >= 80 else ("#ea580c" if n["urgency_score"] >= 50 else "#0284c7")
            st.markdown(f"""
            <div style="background:#ffffff; border:1px solid #e2e8f0; border-left:5px solid {urg_color}; border-radius:8px; padding:12px 16px; margin-bottom:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <strong style="color:#0f172a; font-size:0.98rem;">{n['name']} ({n['district']}, {n['state']})</strong>
                    <span style="font-size:0.8rem; font-weight:700; color:{urg_color};">Urgency: {n['urgency_score']}/100 • {n['status']}</span>
                </div>
                <div style="font-size:0.84rem; color:#334155; margin-top:6px;">
                    👥 At Risk: <strong>{n['pop_at_risk']:,}</strong> (Shelter Gap: <strong>{n['shelter_gap']:,}</strong>) &nbsp;|&nbsp;
                    💧 Water: <strong>{n['water_liters']:,} L/day</strong> &nbsp;|&nbsp;
                    🍲 Meals: <strong>{n['food_meals']:,}/day</strong> &nbsp;|&nbsp;
                    🩹 Trauma Kits: <strong>{n['trauma_kits']:,}</strong> &nbsp;|&nbsp;
                    🚤 Boats: <strong>{n['rescue_boats']}</strong> &nbsp;|&nbsp;
                    🚁 Helis: <strong>{n['helicopters']}</strong>
                </div>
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
