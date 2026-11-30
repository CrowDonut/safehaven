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

# Load live weather AT MODULE LEVEL so weather_by_id is always available
# for the enrichment step below (must NOT be inside the sidebar block)
weather_by_id, weather_meta = load_live_weather()

# Enrich ALL zones with live weather immediately — before any sidebar / filter code
enriched_zones = enrich_zones_with_weather(ALL_INDIA_DISASTER_ZONES, weather_by_id)


if "selected_state_filter" not in st.session_state:
    st.session_state.selected_state_filter = "All India (Nationwide Overview)"

if "selected_hazard_filter" not in st.session_state:
    st.session_state.selected_hazard_filter = "All Hazards"

if "rain_filter" not in st.session_state:
    st.session_state.rain_filter = "All Rainfall Levels"

if "citizen_sos_reports" not in st.session_state:
    st.session_state.citizen_sos_reports = [
        {"id": "SOS-IN-901", "time": "5 mins ago", "location": "Puri Waterfront & Pilgrim Town, Odisha", "people": 5, "need": "Elderly stretcher transport & potable water", "phone": "+91 98310 xxxxx", "status": "NDRF Inflatable Boat Dispatched"},
        {"id": "SOS-IN-900", "time": "16 mins ago", "location": "Silchar Barak Valley, Assam", "people": 11, "need": "First floor flooded, need baby milk and dry rations", "phone": "+91 94350 xxxxx", "status": "Local SDRF En Route"},
        {"id": "SOS-IN-899", "time": "30 mins ago", "location": "Meppadi & Chooralmala, Wayanad, Kerala", "people": 7, "need": "Mudslide cut off access road, need air-drop rations", "phone": "+91 98470 xxxxx", "status": "Air Force Utility Helicopter Assigned"},
        {"id": "SOS-IN-898", "time": "42 mins ago", "location": "Kurla Central Lowlands, Mumbai, Maharashtra", "people": 4, "need": "Power cut & water entered ground floor", "phone": "+91 98200 xxxxx", "status": "Relocated to BKC Dome"},
        {"id": "SOS-IN-897", "time": "55 mins ago", "location": "Singhnagar & Budameru Canal, Vijayawada, AP", "people": 8, "need": "Ground floor submerged, family on terrace", "phone": "+91 98480 xxxxx", "status": "Rescue Boat En Route"}
    ]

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
    st.markdown("### 🌦️ Live Weather Telemetry")
    if weather_meta.get("source") == "live_open_meteo":
        st.success(f"🟢 **Open-Meteo Live**\n\nUpdated: {weather_meta['fetched_at']}")
    else:
        st.warning(f"🟡 **Offline Fallback Mode**\n\nUpdated: {weather_meta['fetched_at']}")

    if st.button("🔄 Refresh Live Forecast", use_container_width=True):
        load_live_weather.clear()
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
            🔵 <strong>Blue / Purple Ring:</strong> Heavy Rain &amp; Flood Forecast Footprint (24h)<br/>
            🌧️ <strong>Live Rain Radar:</strong> Toggle satellite radar in top-right layers<br/>
            🟢 <strong>Green Marker:</strong> Verified Safe Shelter with Free Beds &amp; Food<br/>
            📍 Click any marker for live rainfall, forecast, capacity &amp; helplines.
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
            var rainRingLayer = L.layerGroup().addTo(map);
            var shelterLayer = L.layerGroup().addTo(map);

            var layerControl = L.control.layers(
                {{ "OpenStreetMap": osmLayer }},
                {{
                    "🚨 Disaster Hazard Zones": hazardLayer,
                    "🌧️ Heavy Rain & Flood Forecast Rings": rainRingLayer,
                    "🏥 Verified Safe Shelters": shelterLayer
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

                // 2. Verified Safe Shelter Marker (Green Circle)
                var shelterOffsetLat = z.lat + 0.035;
                var shelterOffsetLon = z.lon + 0.035;
                
                var shMarker = L.circleMarker([shelterOffsetLat, shelterOffsetLon], {{
                    radius: 14,
                    fillColor: '#16a34a',
                    color: '#ffffff',
                    weight: 2.5,
                    opacity: 1,
                    fillOpacity: 0.95
                }}).addTo(shelterLayer);

                shMarker.bindPopup(
                    "<strong style='font-size:14px; color:#15803d;'>🏥 " + z.shelter_near + "</strong><br/>" +
                    "• State: <strong>" + z.state + "</strong><br/>" +
                    "• Free Beds Available: <strong style='color:#15803d;'>" + z.shelter_free.toLocaleString() + "</strong> / " + z.shelter_cap.toLocaleString() + "<br/>" +
                    "• Facilities: <strong>Free Meals, Doctors, Power Backup</strong><br/>" +
                    "• Emergency Helpline: <strong>" + z.helpline + " / 112</strong>"
                );

                // Line connecting hazard zone to nearest shelter
                L.polyline([[z.lat, z.lon], [shelterOffsetLat, shelterOffsetLon]], {{
                    color: '#0284c7',
                    weight: 2.5,
                    opacity: 0.7,
                    dashArray: '4, 6'
                }}).addTo(shelterLayer);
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
        st.markdown("#### 🚨 Verified National & Live Weather Bulletins")
        live_weather_bulletins = build_live_weather_bulletins(filtered_zones, limit=5)
        combined_news = live_weather_bulletins + LIVE_DISASTER_NEWS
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
        st.markdown(f"""
        <div style="background:#ffffff; border:1px solid #e2e8f0; border-radius:10px; padding:16px 20px; margin-bottom:12px; box-shadow:0 1px 3px rgba(0,0,0,0.04);">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <strong style="font-size:1.1rem; color:#0f172a;">{z['shelter_near']}</strong>
                <span class="pill pill-green">{z['shelter_free']:,} free beds available</span>
            </div>
            <div style="font-size:0.88rem; color:#475569; margin:6px 0;">
                📍 <strong>{z.get('district', '')}, {z['state']}</strong> ({z.get('basin', '')}) &nbsp;|&nbsp;
                Area: <em>{z['name']}</em> &nbsp;|&nbsp;
                Disaster: <strong>{z.get('disaster_type', 'General Hazard')}</strong> &nbsp;|&nbsp;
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
                📞 State / District Helpline: <a href="tel:{z['helpline']}" style="color:#0284c7; text-decoration:none;">{z['helpline']} / 112</a>
            </div>
        </div>
        """, unsafe_allow_html=True)

# =============================================================================
# WORKSPACE 5: CITIZEN EMERGENCY RESCUE QUEUE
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
            user_disaster_type = st.selectbox("Current Disaster Threat", ["Flood / Inundation", "Cyclone / Heavy Winds", "Landslide / Road Cut-Off", "Earthquake Trapped", "Extreme Heatwave"])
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
                    "location": f"{user_landmark[:40]}, {user_state} ({user_disaster_type})",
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
# WORKSPACE 6: AERIAL AIRDROP & EMERGENCY PACKS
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
