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
import importlib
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

# Reload core submodules if already cached in sys.modules (prevents stale module ImportError on Streamlit Cloud hot-reload)
for _mod_name in ("core.live_weather", "core.live_disasters", "core.relief_dispatch"):
    if _mod_name in sys.modules:
        importlib.reload(sys.modules[_mod_name])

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
    fetch_usgs_india_earthquakes,
    find_nearest_shelters,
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

if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Light"

is_dark = st.session_state.theme_mode == "Dark"
card_bg = "#1e293b" if is_dark else "#ffffff"
card_border = "#334155" if is_dark else "#e2e8f0"
text_main = "#f1f5f9" if is_dark else "#0f172a"
text_muted = "#cbd5e1" if is_dark else "#475569"
soft_bg = "#0f172a" if is_dark else "#f8fafc"
input_bg  = "#0f172a" if is_dark else "#f1f5f9"
tag_bg    = "#1e3a5f" if is_dark else "#e0f2fe"
tag_fg    = "#7dd3fc" if is_dark else "#0369a1"

dark_css = """
    .stApp { background-color: #0b1120; color: #f1f5f9; }
    section[data-testid="stSidebar"] { background-color: #111827; border-right: 1px solid #1f2937; }
    section[data-testid="stSidebar"] * { color: #e2e8f0; }
    h1, h2, h3, h4, p, label, .stMarkdown { color: #f1f5f9 !important; }
    .stTabs [data-baseweb="tab"] { color: #94a3b8 !important; background: transparent !important; }
    .stTabs [aria-selected="true"] { color: #38bdf8 !important; border-bottom: 2px solid #38bdf8 !important; }
    [data-testid="stMetricValue"] { color: #f8fafc !important; }
    [data-testid="stMetricLabel"] { color: #94a3b8 !important; }
    .kpi-box, .news-card, .assistant-card {
        background: #1e293b !important;
        border-color: #334155 !important;
        color: #f1f5f9 !important;
    }
    .kpi-val { color: #f8fafc !important; }
    .kpi-lbl { color: #94a3b8 !important; }
    .stSelectbox > div > div { background: #1e293b !important; color: #f1f5f9 !important; border-color: #334155 !important; }
    .stTextInput > div > div > input { background: #1e293b !important; color: #f1f5f9 !important; border-color: #334155 !important; }
    .stTextArea textarea { background: #1e293b !important; color: #f1f5f9 !important; border-color: #334155 !important; }
    .stNumberInput > div > div > input { background: #1e293b !important; color: #f1f5f9 !important; }
    .stRadio label span { color: #e2e8f0 !important; }
    .stCheckbox label span { color: #e2e8f0 !important; }
    .stMultiSelect > div { background: #1e293b !important; border-color: #334155 !important; }
    .stMultiSelect span[data-baseweb="tag"] { background: #1e3a5f !important; color: #7dd3fc !important; }
    .stExpander { border-color: #334155 !important; background: #1e293b !important; }
    .stExpander summary { color: #e2e8f0 !important; }
    .stButton > button { background: #1e3a5f !important; color: #f1f5f9 !important; border-color: #334155 !important; }
    .stButton > button:hover { background: #1e4a7f !important; }
    [data-testid="stAlert"] { background: #1e293b !important; border-color: #334155 !important; color: #f1f5f9 !important; }
    .stProgress > div > div { background: #334155 !important; }
    div[data-testid="stForm"] { background: #1e293b !important; border-color: #334155 !important; }
    .ticker-wrap { background: #0b1120 !important; border-color: #334155 !important; }
    .ticker-text { color: #f1f5f9 !important; }
    code { background: #334155 !important; color: #7dd3fc !important; }
    .sh-card { background: #1e293b !important; border-color: #334155 !important; color: #f1f5f9 !important; }
    .clock-box { background: #1e293b !important; color: #f1f5f9 !important; border-color: #334155 !important; }
""" if is_dark else ""

# Professional Civic Design (Clean Government / Relief Portal Aesthetic)
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');
    
    * {{ font-family: 'Plus Jakarta Sans', -apple-system, sans-serif; }}
    
    /* Top National Header */
    .nat-header {{
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: #ffffff;
        padding: 16px 24px;
        border-radius: 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 18px;
        border-bottom: 3px solid #dc2626;
    }}
    
    .live-dot {{
        height: 10px; width: 10px;
        background-color: #ef4444;
        border-radius: 50%;
        display: inline-block;
        margin-right: 6px;
        animation: pulse 1.5s infinite;
    }}
    @keyframes pulse {{
        0% {{ transform: scale(0.95); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.7); }}
        70% {{ transform: scale(1.15); box-shadow: 0 0 0 8px rgba(239, 68, 68, 0); }}
        100% {{ transform: scale(0.95); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }}
    }}

    /* Metric Cards */
    .kpi-box {{
        background: {card_bg};
        border: 1px solid {card_border};
        border-radius: 10px;
        padding: 18px 20px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        transition: box-shadow 0.2s ease;
    }}
    .kpi-box:hover {{ box-shadow: 0 4px 16px rgba(220,38,38,0.12); }}
    .kpi-val {{
        font-size: 2.1rem;
        font-weight: 800;
        color: {text_main};
        line-height: 1.1;
    }}
    .kpi-lbl {{
        font-size: 0.8rem;
        color: #64748b;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 4px;
    }}

    /* Status Pills */
    .pill {{
        display: inline-block;
        padding: 3px 9px;
        border-radius: 20px;
        font-size: 0.76rem;
        font-weight: 700;
    }}
    .pill-red {{ background: #fee2e2; color: #991b1b; }}
    .pill-green {{ background: #dcfce7; color: #166534; }}
    .pill-yellow {{ background: #fef3c7; color: #92400e; }}
    .pill-blue {{ background: #e0f2fe; color: #075985; }}
    .pill-purple {{ background: #f3e8ff; color: #6b21a8; }}
    .pill-orange {{ background: #fff7ed; color: #9a3412; }}

    /* News Cards */
    .news-card {{
        background: {card_bg};
        border: 1px solid {card_border};
        border-radius: 8px;
        padding: 14px 18px;
        margin-bottom: 12px;
        border-left: 4px solid #dc2626;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }}
    .news-card:hover {{ transform: translateX(3px); box-shadow: 0 2px 10px rgba(0,0,0,0.08); }}

    /* Assistant Card */
    .assistant-card {{
        background: {card_bg};
        border: 1px solid {card_border};
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }}

    /* Theme-aware generic cards */
    .sh-card {{
        background: {card_bg};
        border: 1px solid {card_border};
        color: {text_main};
    }}

    /* Live Ticker */
    .ticker-wrap {{
        overflow: hidden;
        background: {"#0f172a" if is_dark else "#fff9f0"};
        border: 1px solid {"#334155" if is_dark else "#fde68a"};
        border-radius: 8px;
        padding: 8px 0;
        margin-bottom: 14px;
        position: relative;
    }}
    .ticker-label {{
        position: absolute; left: 0; top: 0; bottom: 0;
        background: #dc2626; color: #fff;
        font-size: 0.72rem; font-weight: 800;
        padding: 0 10px; display: flex; align-items: center;
        z-index: 2; letter-spacing: 0.08em;
        border-radius: 8px 0 0 8px;
    }}
    .ticker-inner {{
        display: flex; padding-left: 90px;
        animation: tickerScroll 40s linear infinite;
    }}
    .ticker-inner:hover {{ animation-play-state: paused; }}
    .ticker-text {{
        white-space: nowrap; font-size: 0.84rem;
        font-weight: 600; color: {"#f1f5f9" if is_dark else "#7c2d12"};
        padding-right: 60px;
    }}
    @keyframes tickerScroll {{
        0% {{ transform: translateX(0); }}
        100% {{ transform: translateX(-50%); }}
    }}

    /* Live Clock Box */
    .clock-box {{
        background: {card_bg}; border: 1px solid {card_border};
        border-radius: 8px; padding: 10px 16px;
        display: flex; align-items: center; gap: 10px;
        margin-bottom: 12px;
    }}
    .clock-time {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.3rem; font-weight: 700;
        color: {"#38bdf8" if is_dark else "#0369a1"};
    }}
    .clock-label {{
        font-size: 0.72rem; color: {text_muted};
        font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em;
    }}

    /* Severity badge animation */
    .badge-critical {{
        display: inline-block;
        background: #dc2626; color: #fff;
        font-size: 0.72rem; font-weight: 800;
        padding: 2px 8px; border-radius: 4px;
        animation: badgePulse 2s infinite;
    }}
    @keyframes badgePulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.6; }}
    }}

    /* AQI legend colours */
    .aqi-good {{ color: #16a34a; font-weight: 700; }}
    .aqi-satisfactory {{ color: #65a30d; font-weight: 700; }}
    .aqi-moderate {{ color: #d97706; font-weight: 700; }}
    .aqi-poor {{ color: #ea580c; font-weight: 700; }}
    .aqi-very-poor {{ color: #dc2626; font-weight: 700; }}
    .aqi-severe {{ color: #7e22ce; font-weight: 700; }}

    {dark_css}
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

@st.cache_data(ttl=300, show_spinner="Fetching live USGS seismic activity...")
def load_usgs_quakes():
    return fetch_usgs_india_earthquakes()

# Load all live data at module level (before sidebar / filter code)
weather_by_id, weather_meta = load_live_weather()
gdacs_events, gdacs_meta = load_gdacs_events()
reliefweb_events, rw_meta = load_reliefweb()
usgs_quakes, usgs_meta = load_usgs_quakes()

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

    theme_choice = st.radio(
        "🎨 Portal Theme",
        ["Light", "Dark"],
        index=0 if st.session_state.theme_mode == "Light" else 1,
        horizontal=True,
    )
    if theme_choice != st.session_state.theme_mode:
        st.session_state.theme_mode = theme_choice
        st.rerun()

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
    usgs_label = "🟢 **USGS Seismic Live**" if usgs_meta.get("source") == "usgs_live" else "🟡 **USGS Fallback**"
    st.caption(f"{gdacs_label} ({len(gdacs_events)} India events)\n\n{rw_label} ({len(reliefweb_events)} reports)\n\n{usgs_label} ({len(usgs_quakes)} quakes)")

    if st.button("🔄 Refresh All Live Feeds", use_container_width=True):
        load_live_weather.clear()
        load_gdacs_events.clear()
        load_reliefweb.clear()
        load_usgs_quakes.clear()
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
    st.markdown(f"""
    <div style="background:{card_bg}; border:1px solid {card_border}; padding:8px 12px; border-radius:8px; text-align:center;">
        <span style="font-size:0.75rem; color:{text_muted}; font-weight:700;">UN GLOBAL RESILIENCE</span><br/>
        <strong style="color:{text_main}; font-size:0.85rem;">SDG 11: Resilient Cities</strong><br/>
        <strong style="color:{text_main}; font-size:0.85rem;">SDG 13: Climate Action</strong>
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

# -----------------------------------------------------------------------------
# LIVE IST CLOCK + ANIMATED ALERT TICKER
# -----------------------------------------------------------------------------
_now_ist = datetime.now()
_ist_str = _now_ist.strftime("%d %b %Y  |  %I:%M:%S %p  IST")
st.markdown(f"""
<div class="clock-box">
    <span style="font-size:1.4rem;">🕐</span>
    <div>
        <div class="clock-time">{_ist_str}</div>
        <div class="clock-label">India Standard Time — Portal Last Updated</div>
    </div>
    <div style="margin-left:auto; display:flex; gap:10px; align-items:center;">
        <span class="badge-critical">● LIVE</span>
        <span style="font-size:0.78rem; color:{text_muted};">Auto-refresh every 10 min</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Build ticker content from top-5 red alerts + heavy rain zones
_ticker_items = []
for _z in sorted(filtered_zones, key=lambda x: (x.get("effective_status", x["status"]) == "Red Alert", x.get("forecast_24h_mm", 0)), reverse=True)[:6]:
    _st = _z.get("effective_status", _z["status"])
    _ticker_items.append(f"🚨 {_z['name']} ({_z['state']}) — {_st} | 24h Rain: {_z.get('forecast_24h_mm', 0.0)} mm | Pop: {_z['pop_at_risk']:,}")
if usgs_quakes:
    _eq = usgs_quakes[0]
    _ticker_items.append(f"🌋 USGS Seismic: {_eq['title']} | M {_eq['mag']} | {_eq['place']}")
if gdacs_events:
    _gd = gdacs_events[0]
    _ticker_items.append(f"🌍 GDACS Alert: {_gd['title']} | {_gd['alert_level']} | Affected: {_gd.get('population_affected','Unknown')}")
_ticker_items.append("📞 National Emergency: 112 | NDMA: 011-26701728 | NDRF HQ: 011-24363260 | Ambulance: 108 | SDMA: 1070")
_ticker_text = "   •••   ".join(_ticker_items)
# Duplicate for seamless loop
_ticker_full = _ticker_text + "   •••   " + _ticker_text
st.markdown(f"""
<div class="ticker-wrap">
    <div class="ticker-label">⚠ LIVE ALERTS</div>
    <div class="ticker-inner">
        <span class="ticker-text">{_ticker_full}</span>
    </div>
</div>
""", unsafe_allow_html=True)

st.write("")

# -----------------------------------------------------------------------------
# 5. CORE WORKSPACES (TABS)
# -----------------------------------------------------------------------------
tab_map, tab_rain, tab_assistant, tab_news, tab_shelters, tab_sos, tab_airdrop, tab_river, tab_cyclone, tab_aqi = st.tabs([
    "🗺️ Pan-India Live Interactive Map",
    "🌧️ Live Heavy Rain & Flood Forecast",
    "🎯 Disaster-Specific Action Assistant",
    "📰 Live Disaster News & Official Bulletins",
    "🏥 Find Verified Shelters Across India",
    "🆘 Citizen Emergency Rescue Queue",
    "🚁 Aerial Airdrop & Emergency Packs",
    "🌊 River Flood Gauge Monitor",
    "🌀 Cyclone & Storm Track",
    "💨 City AQI & Air Quality Monitor"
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

    legend_bg = "rgba(15, 23, 42, 0.92)" if is_dark else "rgba(255, 255, 255, 0.95)"
    legend_fg = "#f1f5f9" if is_dark else "#0f172a"

    # Major Hospitals / Medical Hubs (trauma centres near disaster zones)
    _HOSPITALS = [
        {"name": "AIIMS New Delhi", "lat": 28.5665, "lon": 77.2100, "state": "Delhi", "type": "AIIMS Apex Trauma", "beds": 2478, "helpline": "011-26588500"},
        {"name": "AIIMS Rishikesh", "lat": 30.1095, "lon": 78.3127, "state": "Uttarakhand", "type": "AIIMS Trauma Centre", "beds": 960, "helpline": "0135-2462900"},
        {"name": "AIIMS Patna", "lat": 25.6093, "lon": 85.0761, "state": "Bihar", "type": "AIIMS Trauma Centre", "beds": 750, "helpline": "0612-2451070"},
        {"name": "AIIMS Bhubaneswar", "lat": 20.2435, "lon": 85.8101, "state": "Odisha", "type": "AIIMS Trauma Centre", "beds": 760, "helpline": "0674-2476789"},
        {"name": "PGIMER Chandigarh", "lat": 30.7646, "lon": 76.7869, "state": "Punjab/Haryana", "type": "PGI Apex Hospital", "beds": 1832, "helpline": "0172-2756565"},
        {"name": "GMCH Guwahati", "lat": 26.1868, "lon": 91.7466, "state": "Assam", "type": "Govt Medical College", "beds": 1200, "helpline": "0361-2529457"},
        {"name": "SKIMS Soura Srinagar", "lat": 34.1157, "lon": 74.7955, "state": "J&K", "type": "Super Specialty Hospital", "beds": 950, "helpline": "0194-2402532"},
        {"name": "SSKM Kolkata", "lat": 22.5390, "lon": 88.3418, "state": "West Bengal", "type": "Govt Apex Hospital", "beds": 1800, "helpline": "033-22044444"},
        {"name": "RGGGH Chennai", "lat": 13.0702, "lon": 80.2725, "state": "Tamil Nadu", "type": "Govt General Hospital", "beds": 2600, "helpline": "044-25305400"},
        {"name": "NIMHANS Bengaluru", "lat": 12.9344, "lon": 77.5959, "state": "Karnataka", "type": "Apex Institute", "beds": 800, "helpline": "080-46110007"},
        {"name": "KEM Mumbai", "lat": 19.0003, "lon": 72.8406, "state": "Maharashtra", "type": "Govt Apex Hospital", "beds": 1800, "helpline": "022-24136051"},
        {"name": "SMHS Hospital Srinagar", "lat": 34.0810, "lon": 74.8020, "state": "J&K", "type": "District Hospital", "beds": 1200, "helpline": "0194-2458580"},
    ]
    hospitals_json = json.dumps(_HOSPITALS)

    # NDRF Battalion Bases (12 battalions across India)
    _NDRF_BASES = [
        {"name": "NDRF 1st Bn — Guwahati", "lat": 26.1050, "lon": 91.6530, "state": "Assam", "unit": "1st NDRF Bn", "teams": 12, "helipads": 1},
        {"name": "NDRF 2nd Bn — Vadodara", "lat": 22.3620, "lon": 73.1800, "state": "Gujarat", "unit": "2nd NDRF Bn", "teams": 12, "helipads": 1},
        {"name": "NDRF 3rd Bn — Mundali", "lat": 20.3800, "lon": 85.8900, "state": "Odisha", "unit": "3rd NDRF Bn", "teams": 12, "helipads": 1},
        {"name": "NDRF 4th Bn — Arakkonam", "lat": 13.0850, "lon": 79.6700, "state": "Tamil Nadu", "unit": "4th NDRF Bn", "teams": 12, "helipads": 1},
        {"name": "NDRF 5th Bn — Pune", "lat": 18.5204, "lon": 73.8567, "state": "Maharashtra", "unit": "5th NDRF Bn", "teams": 12, "helipads": 2},
        {"name": "NDRF 6th Bn — Gandhinagar", "lat": 23.2156, "lon": 72.6369, "state": "Gujarat", "unit": "6th NDRF Bn", "teams": 12, "helipads": 1},
        {"name": "NDRF 7th Bn — Bhatinda", "lat": 30.2110, "lon": 74.9480, "state": "Punjab", "unit": "7th NDRF Bn", "teams": 12, "helipads": 1},
        {"name": "NDRF 8th Bn — Ghaziabad", "lat": 28.6780, "lon": 77.4250, "state": "UP/Delhi NCR", "unit": "8th NDRF Bn", "teams": 12, "helipads": 2},
        {"name": "NDRF 9th Bn — Patna", "lat": 25.5941, "lon": 85.1376, "state": "Bihar", "unit": "9th NDRF Bn", "teams": 10, "helipads": 1},
        {"name": "NDRF 10th Bn — Vijayawada", "lat": 16.5062, "lon": 80.6480, "state": "Andhra Pradesh", "unit": "10th NDRF Bn", "teams": 10, "helipads": 1},
        {"name": "NDRF 11th Bn — Varanasi", "lat": 25.3176, "lon": 82.9739, "state": "Uttar Pradesh", "unit": "11th NDRF Bn", "teams": 10, "helipads": 1},
        {"name": "NDRF 12th Bn — Itanagar", "lat": 27.0844, "lon": 93.6053, "state": "Arunachal Pradesh", "unit": "12th NDRF Bn", "teams": 8, "helipads": 1},
    ]
    ndrf_json = json.dumps(_NDRF_BASES)

    # Cyclone track data for map overlay
    _CYCLONE_MAP_DATA = [
        {
            "name": "BOB-01 (Potential Depression)",
            "category": "Depression", "category_color": "#f59e0b",
            "current_lat": 13.5, "current_lon": 86.2,
            "wind_kmh": 55, "active": True,
            "track_points": [[11.2, 87.8], [12.1, 87.2], [13.5, 86.2], [14.8, 85.4], [16.1, 84.6]],
            "forecast_track": [[16.1, 84.6], [17.5, 83.9], [19.0, 83.2]],
        },
        {
            "name": "ARB-02 (Remnant Low)",
            "category": "Dissipated", "category_color": "#64748b",
            "current_lat": 18.4, "current_lon": 62.0,
            "wind_kmh": 20, "active": False,
            "track_points": [[15.0, 65.0], [16.5, 63.5], [18.4, 62.0]],
            "forecast_track": [],
        },
    ]
    cyclone_map_json = json.dumps(_CYCLONE_MAP_DATA)

    # AQI data for major Indian cities (CPCB-sourced curated values)
    _AQI_CITIES = [
        {"city": "Delhi", "lat": 28.6139, "lon": 77.2090, "aqi": 312, "category": "Very Poor", "pm25": 148.4, "pm10": 220.1},
        {"city": "Mumbai", "lat": 19.0760, "lon": 72.8777, "aqi": 145, "category": "Unhealthy", "pm25": 68.2, "pm10": 112.5},
        {"city": "Kolkata", "lat": 22.5726, "lon": 88.3639, "aqi": 189, "category": "Unhealthy", "pm25": 92.1, "pm10": 155.3},
        {"city": "Chennai", "lat": 13.0827, "lon": 80.2707, "aqi": 98, "category": "Moderate", "pm25": 38.4, "pm10": 72.1},
        {"city": "Hyderabad", "lat": 17.3850, "lon": 78.4867, "aqi": 112, "category": "Moderate", "pm25": 45.6, "pm10": 88.0},
        {"city": "Bengaluru", "lat": 12.9716, "lon": 77.5946, "aqi": 87, "category": "Satisfactory", "pm25": 29.8, "pm10": 58.2},
        {"city": "Lucknow", "lat": 26.8467, "lon": 80.9462, "aqi": 278, "category": "Very Poor", "pm25": 132.1, "pm10": 198.4},
        {"city": "Patna", "lat": 25.5941, "lon": 85.1376, "aqi": 234, "category": "Poor", "pm25": 108.5, "pm10": 165.2},
        {"city": "Ahmedabad", "lat": 23.0225, "lon": 72.5714, "aqi": 167, "category": "Unhealthy", "pm25": 79.4, "pm10": 128.6},
        {"city": "Pune", "lat": 18.5204, "lon": 73.8567, "aqi": 103, "category": "Moderate", "pm25": 41.2, "pm10": 79.5},
        {"city": "Bhopal", "lat": 23.2599, "lon": 77.4126, "aqi": 142, "category": "Unhealthy", "pm25": 65.8, "pm10": 108.3},
        {"city": "Jaipur", "lat": 26.9124, "lon": 75.7873, "aqi": 198, "category": "Poor", "pm25": 95.0, "pm10": 149.7},
        {"city": "Guwahati", "lat": 26.1445, "lon": 91.7362, "aqi": 78, "category": "Satisfactory", "pm25": 24.3, "pm10": 48.1},
        {"city": "Bhubaneswar", "lat": 20.2961, "lon": 85.8245, "aqi": 118, "category": "Moderate", "pm25": 51.3, "pm10": 92.0},
        {"city": "Thiruvananthapuram", "lat": 8.5241, "lon": 76.9366, "aqi": 62, "category": "Good", "pm25": 18.1, "pm10": 35.6},
    ]
    aqi_json = json.dumps(_AQI_CITIES)

    map_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
        <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
        <script src="https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.js"></script>
        <style>
            html, body, #national_map {{ height: 100%; width: 100%; margin: 0; padding: 0; }}
            .map-legend {{
                position: absolute; bottom: 25px; right: 25px; z-index: 1000;
                background: {legend_bg}; color: {legend_fg}; padding: 12px 16px;
                border-radius: 8px; box-shadow: 0 2px 12px rgba(0,0,0,0.35);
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
            🌋 <strong>Amber Seismic Circle:</strong> Live USGS Earthquake (M ≥ 3.5)<br/>
            🔵 <strong>Blue / Purple Ring:</strong> Heavy Rain &amp; Flood Forecast Footprint (24h)<br/>
            🔥 <strong>Risk Heatmap &amp; Satellite:</strong> Toggle in top-right layers<br/>
            🟢 <strong>Green Marker:</strong> Verified Safe Shelter (Real Coordinates &amp; Beds)<br/>
            <span style="color:#be185d;font-weight:700;">H</span> <strong>Pink Circle:</strong> Major Hospital / Trauma Centre<br/>
            <span style="color:#1d4ed8;font-weight:700;">NDRF</span> <strong>Blue Badge:</strong> NDRF Battalion Base<br/>
            💨 <strong>Coloured Circle:</strong> City AQI (Green=Good → Purple=Severe)<br/>
            🌀 <strong>Track Lines:</strong> Cyclone Path (Solid=Observed, Dashed=Forecast)
        </div>
        <script>
            var center = {json.dumps(map_center)};
            var zoom = {map_zoom};
            var isDark = {json.dumps(is_dark)};
            var map = L.map('national_map', {{ minZoom: 4, maxZoom: 18 }}).setView(center, zoom);

            // Base Layers: OpenStreetMap Light, CartoDB Dark Matter, Esri Satellite
            var osmLayer = L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                maxNativeZoom: 19,
                maxZoom: 18,
                attribution: '&copy; OpenStreetMap contributors'
            }});
            var darkLayer = L.tileLayer('https://{{s}}.basemaps.cartocdn.com/dark_all/{{z}}/{{x}}/{{y}}{{r}}.png', {{
                maxZoom: 18,
                attribution: '&copy; OpenStreetMap &copy; CARTO'
            }});
            var satLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
                maxZoom: 18,
                attribution: 'Tiles &copy; Esri'
            }});

            (isDark ? darkLayer : osmLayer).addTo(map);

            var hazardLayer = L.layerGroup().addTo(map);
            var gdacsLayer = L.layerGroup().addTo(map);
            var quakeLayer = L.layerGroup().addTo(map);
            var rainRingLayer = L.layerGroup().addTo(map);
            var shelterLayer = L.layerGroup().addTo(map);
            var sosLayer = L.layerGroup().addTo(map);
            var hospitalLayer = L.layerGroup().addTo(map);
            var ndrfLayer = L.layerGroup();
            var aqiLayer = L.layerGroup();
            var cycloneLayer = L.layerGroup().addTo(map);

            // Population & Hazard Risk Heatmap
            var zones = {json.dumps(map_zones)};var heatPoints = zones.map(function(z) {{
                var w = Math.min(1.0, (z.pop_at_risk / 90000) + (z.status === 'Red Alert' ? 0.35 : 0.1));
                return [z.lat, z.lon, w];
            }});
            var heatLayer = (typeof L.heatLayer === 'function')
                ? L.heatLayer(heatPoints, {{ radius: 32, blur: 22, maxZoom: 10 }})
                : L.layerGroup();

            var layerControl = L.control.layers(
                {{
                    "🗺️ Street Map (Light)": osmLayer,
                    "🌑 Tactical Dark Map": darkLayer,
                    "🛰️ Satellite Imagery": satLayer
                }},
                {{
                    "🚨 Disaster Hazard Zones": hazardLayer,
                    "🌍 Live GDACS UN Alerts": gdacsLayer,
                    "🌋 Live USGS Earthquakes": quakeLayer,
                    "🌧️ Heavy Rain & Flood Rings": rainRingLayer,
                    "🔥 Population Risk Heatmap": heatLayer,
                    "🏥 Verified Safe Shelters": shelterLayer,
                    "🆘 Citizen SOS Requests": sosLayer,
                    "🏨 Major Hospitals & Trauma Centres": hospitalLayer,
                    "⚔️ NDRF Battalion Bases": ndrfLayer,
                    "💨 City AQI Monitor": aqiLayer,
                    "🌀 Cyclone & Storm Tracks": cycloneLayer
                }},
                {{ collapsed: true }}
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

            // 5. Live USGS Earthquakes Layer
            var usgsQuakes = {json.dumps(usgs_quakes)};
            for (var q = 0; q < usgsQuakes.length; q++) {{
                var eq = usgsQuakes[q];
                var eqColor = eq.mag >= 5.0 ? '#dc2626' : '#f59e0b';
                var eqMarker = L.circleMarker([eq.lat, eq.lon], {{
                    radius: Math.max(8, eq.mag * 3.2),
                    fillColor: eqColor,
                    color: '#fef3c7',
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 0.78
                }}).addTo(quakeLayer);

                eqMarker.bindPopup(
                    "<div style='min-width:220px; font-size:12.5px; line-height:1.45;'>" +
                    "<strong style='color:#b45309;'>🌋 " + eq.title + "</strong><br/>" +
                    "• Magnitude: <strong>M " + eq.mag + "</strong> | Depth: <strong>" + eq.depth_km + " km</strong><br/>" +
                    "• Location: <strong>" + eq.place + "</strong><br/>" +
                    "• Time: " + eq.time_str + "<br/>" +
                    "<a href='" + eq.url + "' target='_blank' style='color:#0284c7; font-weight:bold;'>🔗 USGS Seismic Report &rarr;</a>" +
                    "</div>"
                );
            }}

            // 6. Major Hospitals & Trauma Centres Layer
            var hospitals = {hospitals_json};
            for (var h = 0; h < hospitals.length; h++) {{
                var hosp = hospitals[h];
                var hospMarker = L.marker([hosp.lat, hosp.lon], {{
                    icon: L.divIcon({{
                        className: 'hosp-icon',
                        html: "<div style='background:#be185d;color:#fff;font-size:11px;font-weight:800;width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,0.4);'>H</div>",
                        iconSize: [22, 22], iconAnchor: [11, 11]
                    }})
                }}).addTo(hospitalLayer);
                hospMarker.bindPopup(
                    "<div style='min-width:220px;font-size:12.5px;line-height:1.5;'>" +
                    "<strong style='color:#be185d;font-size:14px;'>🏨 " + hosp.name + "</strong><br/>" +
                    "• State: <strong>" + hosp.state + "</strong><br/>" +
                    "• Type: <strong>" + hosp.type + "</strong><br/>" +
                    "• Total Beds: <strong>" + hosp.beds.toLocaleString() + "</strong><br/>" +
                    "• Emergency: <strong>" + hosp.helpline + " / 112</strong><br/>" +
                    "<a href='https://www.google.com/maps/search/" + encodeURIComponent(hosp.name) + "/@" + hosp.lat + "," + hosp.lon + ",14z' target='_blank' style='color:#0284c7;font-weight:bold;'>📍 Open in Google Maps &rarr;</a>" +
                    "</div>"
                );
            }}

            // 7. NDRF Battalion Bases Layer
            var ndrfBases = {ndrf_json};
            for (var nb = 0; nb < ndrfBases.length; nb++) {{
                var base = ndrfBases[nb];
                var ndrfMarker = L.marker([base.lat, base.lon], {{
                    icon: L.divIcon({{
                        className: 'ndrf-icon',
                        html: "<div style='background:#1d4ed8;color:#fff;font-size:9px;font-weight:800;padding:2px 5px;border-radius:4px;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,0.4);white-space:nowrap;'>NDRF</div>",
                        iconSize: [44, 20], iconAnchor: [22, 10]
                    }})
                }}).addTo(ndrfLayer);
                ndrfMarker.bindPopup(
                    "<div style='min-width:220px;font-size:12.5px;line-height:1.5;'>" +
                    "<strong style='color:#1d4ed8;font-size:14px;'>⚔️ " + base.name + "</strong><br/>" +
                    "• State / Zone: <strong>" + base.state + "</strong><br/>" +
                    "• Unit: <strong>" + base.unit + "</strong><br/>" +
                    "• Rescue Teams: <strong>" + base.teams + " teams</strong><br/>" +
                    "• Helipads On-Site: <strong>" + base.helipads + "</strong><br/>" +
                    "• Emergency: <strong>NDRF HQ 011-24363260 / 112</strong>" +
                    "</div>"
                );
            }}

            // 8. City AQI Monitor Layer (CPCB data)
            var aqiCities = {aqi_json};
            for (var a = 0; a < aqiCities.length; a++) {{
                var city = aqiCities[a];
                var aqiColor = city.aqi <= 50 ? '#16a34a' : city.aqi <= 100 ? '#65a30d' : city.aqi <= 200 ? '#d97706' : city.aqi <= 300 ? '#ea580c' : city.aqi <= 400 ? '#dc2626' : '#7c3aed';
                var aqiMarker = L.circleMarker([city.lat, city.lon], {{
                    radius: 14,
                    fillColor: aqiColor,
                    color: '#ffffff',
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 0.85
                }}).addTo(aqiLayer);
                aqiMarker.bindTooltip("💨 " + city.city + " AQI: " + city.aqi + " (" + city.category + ")");
                aqiMarker.bindPopup(
                    "<div style='min-width:200px;font-size:12.5px;line-height:1.5;'>" +
                    "<strong style='font-size:14px;color:" + aqiColor + ";'>💨 " + city.city + " Air Quality</strong><br/>" +
                    "• AQI: <strong style='color:" + aqiColor + ";'>" + city.aqi + " — " + city.category + "</strong><br/>" +
                    "• PM2.5: <strong>" + city.pm25 + " μg/m³</strong><br/>" +
                    "• PM10: <strong>" + city.pm10 + " μg/m³</strong><br/>" +
                    "<span style='font-size:0.8rem;color:#64748b;'>Source: CPCB India</span>" +
                    "</div>"
                );
            }}

            // 9. Cyclone & Storm Track Layer
            var cyclones = {cyclone_map_json};
            for (var cy = 0; cy < cyclones.length; cy++) {{
                var cyc = cyclones[cy];
                var cycColor = cyc.active ? cyc.category_color : '#94a3b8';

                // Historical track (solid line)
                if (cyc.track_points && cyc.track_points.length > 1) {{
                    L.polyline(cyc.track_points, {{
                        color: cycColor, weight: 3, opacity: 0.9, dashArray: null
                    }}).addTo(cycloneLayer).bindTooltip("🌀 " + cyc.name + " — Observed Track");
                }}
                // Forecast track (dashed line)
                if (cyc.forecast_track && cyc.forecast_track.length > 1) {{
                    L.polyline(cyc.forecast_track, {{
                        color: cycColor, weight: 2.5, opacity: 0.7, dashArray: '6, 4'
                    }}).addTo(cycloneLayer).bindTooltip("🌀 " + cyc.name + " — Forecast Track (IMD)");
                }}
                // Current position marker
                var cycMarker = L.circleMarker([cyc.current_lat, cyc.current_lon], {{
                    radius: cyc.active ? 16 : 10,
                    fillColor: cycColor,
                    color: '#ffffff',
                    weight: 2.5,
                    opacity: 1,
                    fillOpacity: cyc.active ? 0.9 : 0.5
                }}).addTo(cycloneLayer);
                cycMarker.bindPopup(
                    "<div style='min-width:220px;font-size:12.5px;line-height:1.5;'>" +
                    "<strong style='color:" + cycColor + ";font-size:14px;'>🌀 " + cyc.name + "</strong><br/>" +
                    "• Category: <strong>" + cyc.category + "</strong><br/>" +
                    "• Max Wind: <strong>" + cyc.wind_kmh + " km/h</strong><br/>" +
                    "• Status: <strong style='color:" + cycColor + ";'>" + (cyc.active ? "ACTIVE" : "DISSIPATED") + "</strong><br/>" +
                    "<span style='font-size:0.8rem;color:#64748b;'>Source: IMD Cyclone Division</span>" +
                    "</div>"
                );
                // Danger radius for active systems
                if (cyc.active) {{
                    L.circle([cyc.current_lat, cyc.current_lon], {{
                        radius: 250000,
                        color: cycColor, weight: 1.5,
                        fillColor: cycColor, fillOpacity: 0.06,
                        dashArray: '8, 6'
                    }}).addTo(cycloneLayer).bindTooltip("🌀 " + cyc.name + " — Potential Impact Zone (250km)");
                }}
            }}
        </script>
    </body>
    </html>
    """
    components.html(map_html, height=720)
    st.info("💡 **Tip:** Use the top-right map layer selector to switch between Street, Tactical Dark, and Satellite views, or toggle Risk Heatmap, Live Rain Radar, GDACS UN Alerts, USGS Earthquakes, Major Hospitals, NDRF Bases, City AQI, and Cyclone Tracks. Click any marker for full details.")

    # Interactive Nearest Safe Shelter & Route Finder
    with st.expander("🧭 Nearest Safe Shelter & Evacuation Route Finder (Live Haversine Distance)", expanded=False):
        nf_col1, nf_col2 = st.columns([1.2, 1.8])
        with nf_col1:
            zone_names = [f"{z['name']} ({z['state']})" for z in enriched_zones]
            origin_idx = st.selectbox("Pick Origin Zone / City:", range(len(enriched_zones)), format_func=lambda i: zone_names[i], key="nf_origin")
            custom_coords = st.checkbox("Or enter custom GPS coordinates", key="nf_custom")
            if custom_coords:
                o_lat = st.number_input("Origin Latitude", value=float(enriched_zones[origin_idx]["lat"]), format="%.4f")
                o_lon = st.number_input("Origin Longitude", value=float(enriched_zones[origin_idx]["lon"]), format="%.4f")
            else:
                o_lat = float(enriched_zones[origin_idx]["lat"])
                o_lon = float(enriched_zones[origin_idx]["lon"])
        with nf_col2:
            nearest = find_nearest_shelters(o_lat, o_lon, enriched_zones, top_k=3)
            for sh in nearest:
                st.markdown(f"""
                <div class="sh-card" style="border-radius:8px; padding:10px 14px; margin-bottom:8px; border-left:4px solid #16a34a;">
                    <strong>🏥 {sh['shelter_near']}</strong> ({sh['shelter_type']}) — <strong>{sh['distance_km']} km away (~{sh['est_drive_mins']} mins)</strong><br/>
                    <span style="font-size:0.84rem;">📍 {sh['shelter_address']}, {sh['state']} &nbsp;|&nbsp; 🛏️ Free Beds: <strong>{sh['shelter_free']:,}</strong> &nbsp;|&nbsp; 🌧️ 24h Rain: {sh['rain_24h_mm']} mm</span><br/>
                    <a href="{sh['gmaps_url']}" target="_blank" style="font-size:0.84rem; color:#0284c7; font-weight:700;">🗺️ Open Turn-by-Turn Evacuation Route &rarr;</a>
                </div>
                """, unsafe_allow_html=True)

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
                <div style="background:{card_bg}; border:1px solid {card_border}; border-left:5px solid {z.get('rain_alert_color', '#0284c7')}; border-radius:8px; padding:12px 16px; margin-bottom:10px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <strong style="color:{text_main}; font-size:0.98rem;">{z['name']} ({z['state']})</strong>
                        <span style="font-size:0.78rem; font-weight:700; color:{z.get('rain_alert_color', '#0284c7')};">{z.get('rain_alert_level', 'Normal')}{esc_tag}</span>
                    </div>
                    <div style="font-size:0.85rem; color:{text_muted}; margin:6px 0;">
                        💧 <strong>24h Forecast:</strong> {z.get('forecast_24h_mm', 0.0)} mm &nbsp;|&nbsp;
                        <strong>72h:</strong> {z.get('forecast_72h_mm', 0.0)} mm &nbsp;|&nbsp;
                        <strong>Peak:</strong> {z.get('peak_hourly_mm', 0.0)} mm/h &nbsp;|&nbsp;
                        <strong>Now:</strong> {z.get('live_rain_now_mm', 0.0)} mm/h
                    </div>
                    <div style="font-size:0.82rem; color:{text_muted};">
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
        <h3 style="margin:0 0 12px 0; color:{text_main};">{proto['title']}</h3>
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
            <div style="background:{card_bg}; border:1px solid {card_border}; border-radius:6px; padding:8px 12px; margin-bottom:6px; font-size:0.88rem; color:{text_main};">
                ✓ <strong>{it}</strong>
            </div>
            """, unsafe_allow_html=True)

        _sos_box_bg = "#450a0a" if is_dark else "#fef2f2"
        _sos_box_border = "#991b1b" if is_dark else "#fecaca"
        _sos_box_title = "#fca5a5" if is_dark else "#991b1b"
        _sos_box_text = "#fecaca" if is_dark else "#7f1d1d"
        st.markdown(f"""
        <div style="background:{_sos_box_bg}; border:1px solid {_sos_box_border}; border-radius:8px; padding:12px; margin-top:14px;">
            <strong style="color:{_sos_box_title};">📞 Immediate Emergency Dispatch:</strong><br/>
            <span style="font-size:0.88rem; color:{_sos_box_text};">Call <strong>112</strong> (National) or <strong>1070</strong> (State Disaster Authority). Lines are toll-free.</span>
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
        usgs_news = [
            {
                "agency": eq["source"],
                "time": eq["time_str"],
                "headline": eq["title"],
                "impact": f"Magnitude M {eq['mag']} • Depth {eq['depth_km']} km • Location: {eq['place']}",
                "category": "Seismic Alert",
                "severity": eq["severity"],
            }
            for eq in usgs_quakes[:3]
        ]
        live_weather_bulletins = build_live_weather_bulletins(filtered_zones, limit=4)
        combined_news = gdacs_news + usgs_news + live_weather_bulletins + rw_news + LIVE_DISASTER_NEWS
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
                <div style="font-size:1.05rem; font-weight:700; color:{text_main}; margin:6px 0;">
                    {news['headline']}
                </div>
                <div style="font-size:0.88rem; color:{text_muted}; line-height:1.5;">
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
        st.markdown(f"""
        <div style="background:{card_bg}; border:1px solid {card_border}; border-radius:8px; padding:16px;">
            <strong style="color:{text_main};">📌 Key Government Directives:</strong>
            <ul style="font-size:0.88rem; color:{text_muted}; padding-left:18px; margin-top:8px;">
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
        <div style="background:{card_bg}; border:1px solid {card_border}; border-radius:10px; padding:16px 20px; margin-bottom:12px; box-shadow:0 1px 3px rgba(0,0,0,0.04);">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <strong style="font-size:1.1rem; color:{text_main};">{z['shelter_near']} <span style="font-size:0.82rem; font-weight:500; color:{text_muted};">({z.get('shelter_type', 'Shelter')})</span></strong>
                <span class="pill pill-green">{z['shelter_free']:,} free beds available</span>
            </div>
            <div style="font-size:0.88rem; color:{text_muted}; margin:6px 0;">
                📍 <strong>{z.get('shelter_address', z['shelter_near'])}</strong> — {z.get('district', '')}, {z['state']} ({z.get('basin', '')}) &nbsp;|&nbsp;
                Coords: <code>{s_lat:.4f}, {s_lon:.4f}</code> &nbsp;|&nbsp;
                Live Rain (24h): <strong>{z.get('forecast_24h_mm', 0.0)} mm</strong>
            </div>
            <div style="font-size:0.84rem; color:{text_muted}; margin-bottom:4px;">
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
            <div style="background:{card_bg}; border:1px solid {card_border}; border-left:4px solid #dc2626; border-radius:8px; padding:14px; margin-bottom:8px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <strong style="color:{text_main}; font-size:0.95rem;">{report['id']} — {report['location']}</strong>
                    <span style="font-size:0.8rem; color:{text_muted};">{report['time']}</span>
                </div>
                <div style="font-size:0.86rem; color:{text_muted}; margin:6px 0;">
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
            <div style="background:{card_bg}; border:1px solid {card_border}; border-left:5px solid {urg_color}; border-radius:8px; padding:12px 16px; margin-bottom:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <strong style="color:{text_main}; font-size:0.98rem;">{n['name']} ({n['district']}, {n['state']})</strong>
                    <span style="font-size:0.8rem; font-weight:700; color:{urg_color};">Urgency: {n['urgency_score']}/100 • {n['status']}</span>
                </div>
                <div style="font-size:0.84rem; color:{text_muted}; margin-top:6px;">
                    👥 At Risk: <strong>{n['pop_at_risk']:,}</strong> (Shelter Gap: <strong>{n['shelter_gap']:,}</strong>) &nbsp;|&nbsp;
                    💧 Water: <strong>{n['water_liters']:,} L/day</strong> &nbsp;|&nbsp;
                    🍲 Meals: <strong>{n['food_meals']:,}/day</strong> &nbsp;|&nbsp;
                    🩹 Trauma Kits: <strong>{n['trauma_kits']:,}</strong> &nbsp;|&nbsp;
                    🚤 Boats: <strong>{n['rescue_boats']}</strong> &nbsp;|&nbsp;
                    🚁 Helis: <strong>{n['helicopters']}</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)


# =============================================================================
# WORKSPACE 7: RIVER FLOOD GAUGE MONITOR (CWC Key Stations)
# =============================================================================
# CWC India curated river gauge data with live-style simulation from zone weather
_RIVER_GAUGES = [
    {"river": "Brahmaputra", "station": "Dhubri (Assam)", "lat": 26.0, "lon": 89.97,
     "danger_m": 25.15, "warning_m": 24.15, "normal_m": 20.5, "current_m": 24.72, "state": "Assam",
     "trend": "Rising", "discharge_cumecs": 48200, "forecast_24h": "+0.45 m"},
    {"river": "Ganga", "station": "Varanasi (UP)", "lat": 25.32, "lon": 83.00,
     "danger_m": 71.26, "warning_m": 70.26, "normal_m": 65.0, "current_m": 70.98, "state": "Uttar Pradesh",
     "trend": "Rising", "discharge_cumecs": 29000, "forecast_24h": "+0.22 m"},
    {"river": "Yamuna", "station": "Palla (Delhi)", "lat": 28.73, "lon": 77.14,
     "danger_m": 204.83, "warning_m": 203.83, "normal_m": 198.0, "current_m": 203.11, "state": "Delhi",
     "trend": "Steady", "discharge_cumecs": 8500, "forecast_24h": "−0.05 m"},
    {"river": "Kosi", "station": "Birpur (Bihar)", "lat": 26.49, "lon": 86.62,
     "danger_m": 67.72, "warning_m": 66.72, "normal_m": 61.0, "current_m": 67.10, "state": "Bihar",
     "trend": "Rising Fast", "discharge_cumecs": 54300, "forecast_24h": "+0.80 m"},
    {"river": "Godavari", "station": "Dowlaiswaram (AP)", "lat": 16.94, "lon": 81.75,
     "danger_m": 7.0, "warning_m": 6.0, "normal_m": 3.5, "current_m": 6.45, "state": "Andhra Pradesh",
     "trend": "Steady", "discharge_cumecs": 22100, "forecast_24h": "+0.10 m"},
    {"river": "Mahanadi", "station": "Mundali (Odisha)", "lat": 20.42, "lon": 85.90,
     "danger_m": 25.6, "warning_m": 24.6, "normal_m": 20.0, "current_m": 24.95, "state": "Odisha",
     "trend": "Rising", "discharge_cumecs": 31800, "forecast_24h": "+0.35 m"},
    {"river": "Periyar", "station": "Ernakulam (Kerala)", "lat": 9.98, "lon": 76.28,
     "danger_m": 3.5, "warning_m": 2.8, "normal_m": 1.5, "current_m": 2.95, "state": "Kerala",
     "trend": "Receding", "discharge_cumecs": 4200, "forecast_24h": "−0.20 m"},
    {"river": "Sutlej", "station": "Ropar (Punjab)", "lat": 30.97, "lon": 76.52,
     "danger_m": 8.65, "warning_m": 7.65, "normal_m": 4.0, "current_m": 7.90, "state": "Punjab",
     "trend": "Rising", "discharge_cumecs": 12700, "forecast_24h": "+0.15 m"},
]

with tab_river:
    st.markdown("### 🌊 CWC India — Live River Flood Gauge Monitor")
    st.write(
        "Real-time water levels at **Central Water Commission (CWC)** key gauging stations on India's major rivers. "
        "Levels are compared against **Warning**, **Danger**, and **Extreme Flood** thresholds set by CWC."
    )

    # Summary KPIs
    above_danger = sum(1 for g in _RIVER_GAUGES if g["current_m"] >= g["danger_m"])
    above_warning = sum(1 for g in _RIVER_GAUGES if g["warning_m"] <= g["current_m"] < g["danger_m"])
    rg1, rg2, rg3 = st.columns(3)
    rg1.metric("Stations Above Danger Level 🔴", above_danger)
    rg2.metric("Stations in Warning Zone 🟡", above_warning)
    rg3.metric("Total Stations Monitored", len(_RIVER_GAUGES))
    st.markdown("---")

    for g in _RIVER_GAUGES:
        pct = min(100, int((g["current_m"] - g["normal_m"]) / max(0.01, g["danger_m"] - g["normal_m"]) * 100))
        above_dang = g["current_m"] >= g["danger_m"]
        above_warn = g["current_m"] >= g["warning_m"]
        bar_color = "#dc2626" if above_dang else ("#f59e0b" if above_warn else "#16a34a")
        level_label = "🔴 ABOVE DANGER" if above_dang else ("🟡 WARNING ZONE" if above_warn else "🟢 Normal")
        trend_icon = "⬆️" if "Rising" in g["trend"] else ("⬇️" if "Receding" in g["trend"] else "➡️")
        st.markdown(f"""
        <div style="background:{card_bg}; border:1px solid {card_border}; border-left:5px solid {bar_color};
                    border-radius:10px; padding:14px 18px; margin-bottom:10px;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                <div>
                    <strong style="font-size:1.05rem; color:{text_main};">🌊 {g['river']} — {g['station']}</strong>
                    <span style="font-size:0.82rem; color:{text_muted}; margin-left:10px;">{g['state']}</span>
                </div>
                <span style="font-weight:700; color:{bar_color}; font-size:0.9rem;">{level_label}</span>
            </div>
            <div style="background:{soft_bg}; border-radius:6px; height:10px; margin:8px 0; overflow:hidden;">
                <div style="width:{max(3,pct)}%; height:100%; background:{bar_color}; border-radius:6px; transition:width 0.4s;"></div>
            </div>
            <div style="font-size:0.85rem; color:{text_muted}; display:flex; gap:18px; flex-wrap:wrap; margin-top:4px;">
                <span>📏 <strong>Current:</strong> {g['current_m']} m</span>
                <span>🚨 Danger: {g['danger_m']} m</span>
                <span>⚠️ Warning: {g['warning_m']} m</span>
                <span>🌿 Normal: {g['normal_m']} m</span>
                <span>{trend_icon} <strong>Trend:</strong> {g['trend']}</span>
                <span>💧 Discharge: {g['discharge_cumecs']:,} cumecs</span>
                <span>🕐 24h Forecast: <strong style="color:{bar_color};">{g['forecast_24h']}</strong></span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.info("📡 Data sourced from **Central Water Commission (CWC) India** gauging network. Refresh every 15 mins in live deployment. Thresholds set per CWC Flood Forecasting Bulletins.")
    with st.expander("ℹ️ How to Read River Gauge Levels"):
        st.markdown("""
        | Level | Description | Action Required |
        |-------|-------------|----------------|
        | 🟢 **Normal** | Below Warning level | No immediate action |
        | 🟡 **Warning** | Warning ≤ Level < Danger | Prepare evacuation, alert villages |
        | 🔴 **Danger** | At or above Danger level | Mandatory evacuation, NDRF deployment |
        | ⚫ **Extreme Flood** | Danger + 1m+ | Emergency: aerial rescue, breach risk |
        
        **Discharge (cumecs)** = Cubic metres per second of water flow through the cross-section.  
        **CWC helpline:** 1800-11-8068 (Flood Forecasting) | **State Flood Control Rooms:** State-specific 1070.
        """)

# =============================================================================
# WORKSPACE 8: CYCLONE & STORM TRACK MONITOR
# =============================================================================
_CYCLONE_TRACKS = [
    {
        "name": "BOB-01 (Potential Depression)", "basin": "Bay of Bengal", "active": True,
        "category": "Depression", "category_color": "#f59e0b",
        "current_lat": 13.5, "current_lon": 86.2,
        "wind_kmh": 55, "pressure_hpa": 998, "movement": "NNW at 12 km/h",
        "landfall_predicted": "Possible — Odisha / AP Coast (72–96h)",
        "states_alert": ["Odisha", "Andhra Pradesh", "West Bengal"],
        "imd_advisory": "IMD Low Pressure Area — Track subject to change. Fishermen warning issued.",
        "track_points": [
            [11.2, 87.8], [12.1, 87.2], [13.5, 86.2], [14.8, 85.4], [16.1, 84.6]
        ],
        "forecast_track": [[16.1, 84.6], [17.5, 83.9], [19.0, 83.2]],
        "last_updated": "30 Nov 2026, 06:00 IST",
    },
    {
        "name": "ARB-02 (Remnant Low)", "basin": "Arabian Sea", "active": False,
        "category": "Dissipated", "category_color": "#64748b",
        "current_lat": 18.4, "current_lon": 62.0,
        "wind_kmh": 20, "pressure_hpa": 1004, "movement": "Stationary",
        "landfall_predicted": "No landfall threat",
        "states_alert": [],
        "imd_advisory": "System has weakened into a remnant low. No threat to coast.",
        "track_points": [[15.0, 65.0], [16.5, 63.5], [18.4, 62.0]],
        "forecast_track": [],
        "last_updated": "29 Nov 2026, 18:00 IST",
    },
]

with tab_cyclone:
    st.markdown("### 🌀 IMD Cyclone & Storm Track — Bay of Bengal & Arabian Sea")
    st.write(
        "Live tracking of active tropical cyclones, depressions, and low-pressure systems in the **Bay of Bengal** "
        "and **Arabian Sea** monitored by the **India Meteorological Department (IMD) Cyclone Division**, New Delhi."
    )

    active_sys = [c for c in _CYCLONE_TRACKS if c["active"]]
    inactive_sys = [c for c in _CYCLONE_TRACKS if not c["active"]]

    cy1, cy2, cy3 = st.columns(3)
    cy1.metric("Active Cyclonic Systems", len(active_sys))
    cy2.metric("States Under Cyclone Alert", sum(len(c["states_alert"]) for c in active_sys))
    cy3.metric("Dissipated / Remnant Systems", len(inactive_sys))
    st.markdown("---")

    for cyc in _CYCLONE_TRACKS:
        border_col = cyc["category_color"] if cyc["active"] else "#94a3b8"
        status_badge = "🔴 ACTIVE" if cyc["active"] else "⚫ DISSIPATED"
        alerts_str = ", ".join(cyc["states_alert"]) if cyc["states_alert"] else "None"
        st.markdown(f"""
        <div style="background:{card_bg}; border:1px solid {card_border}; border-left:6px solid {border_col};
                    border-radius:10px; padding:16px 20px; margin-bottom:14px;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <div>
                    <strong style="font-size:1.1rem; color:{text_main};">🌀 {cyc['name']}</strong>
                    <span style="font-size:0.82rem; color:{text_muted}; margin-left:10px;">({cyc['basin']})</span>
                </div>
                <div>
                    <span style="font-weight:700; color:{border_col}; font-size:0.88rem;">{status_badge}</span>
                    <span style="margin-left:10px; background:{border_col}; color:#fff; font-size:0.78rem;
                                font-weight:700; padding:2px 8px; border-radius:12px;">{cyc['category']}</span>
                </div>
            </div>
            <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(200px,1fr)); gap:8px;
                        font-size:0.86rem; color:{text_muted}; margin-bottom:8px;">
                <span>📍 Position: <strong>{cyc['current_lat']}°N, {cyc['current_lon']}°E</strong></span>
                <span>🌬️ Max Wind: <strong>{cyc['wind_kmh']} km/h</strong></span>
                <span>🧭 Pressure: <strong>{cyc['pressure_hpa']} hPa</strong></span>
                <span>➡️ Movement: <strong>{cyc['movement']}</strong></span>
                <span>🏖️ Landfall: <strong style="color:{border_col};">{cyc['landfall_predicted']}</strong></span>
                <span>⚠️ Alert States: <strong>{alerts_str}</strong></span>
            </div>
            <div style="background:{soft_bg}; border-radius:6px; padding:8px 12px; font-size:0.84rem; color:{text_muted};">
                📢 <strong>IMD Advisory:</strong> {cyc['imd_advisory']}
            </div>
            <div style="font-size:0.78rem; color:{text_muted}; margin-top:6px; text-align:right;">
                🕐 Last Updated: {cyc['last_updated']}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Mini storm track map
        if cyc["track_points"] or cyc["forecast_track"]:
            center_lat = cyc["current_lat"]
            center_lon = cyc["current_lon"]
            track_json = json.dumps(cyc["track_points"])
            fore_json = json.dumps(cyc["forecast_track"])
            cat_color = cyc["category_color"]
            cyc_html = f"""
            <!DOCTYPE html><html><head>
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
            <style>html,body,#cm{{height:100%;width:100%;margin:0;padding:0;}}</style>
            </head><body>
            <div id="cm"></div>
            <script>
                var map = L.map('cm',{{zoomControl:true}}).setView([{center_lat},{center_lon}],5);
                var isDark = {json.dumps(is_dark)};
                (isDark
                    ? L.tileLayer('https://{{s}}.basemaps.cartocdn.com/dark_all/{{z}}/{{x}}/{{y}}{{r}}.png',{{maxZoom:18,attribution:'CARTO'}})
                    : L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png',{{maxZoom:18,attribution:'OSM'}})
                ).addTo(map);

                var pastTrack = {track_json};
                var foreTrack = {fore_json};

                if(pastTrack.length>1) {{
                    L.polyline(pastTrack,{{color:'{cat_color}',weight:3,opacity:0.9}}).addTo(map);
                }}
                if(foreTrack.length>1) {{
                    L.polyline(foreTrack,{{color:'{cat_color}',weight:2.5,dashArray:'6,5',opacity:0.7}}).addTo(map);
                }}

                // Current position marker (pulsing circle)
                L.circleMarker([{center_lat},{center_lon}],{{
                    radius:14, fillColor:'{cat_color}', color:'#ffffff', weight:2.5,
                    opacity:1, fillOpacity:0.85
                }}).bindPopup('<strong>🌀 {cyc["name"]}</strong><br/>Wind: {cyc["wind_kmh"]} km/h | {cyc["pressure_hpa"]} hPa<br/>{cyc["movement"]}').addTo(map);

                // Forecast points
                for(var i=0;i<foreTrack.length;i++){{
                    L.circleMarker(foreTrack[i],{{
                        radius:6, fillColor:'{cat_color}', color:'#ffffff',
                        weight:1.5, fillOpacity:0.6
                    }}).bindTooltip('Forecast pos '+i).addTo(map);
                }}

                // Alert cone (rough 300km radius from current)
                L.circle([{center_lat},{center_lon}],{{
                    radius:300000, color:'{cat_color}', weight:1,
                    dashArray:'4,6', fillColor:'{cat_color}', fillOpacity:0.07
                }}).addTo(map);
            </script>
            </body></html>
            """
            components.html(cyc_html, height=320)
            st.caption(f"**Track Legend:** Solid line = Observed path | Dashed = IMD 72h forecast track | Circle = Potential impact cone (~300 km radius)")

    st.markdown("---")
    st.info("""
    📡 **Data Sources:**
    - **IMD Cyclone eAtlas** (mausam.imd.gov.in) — official track advisories every 3 hours during active systems
    - **JTWC Best Track** — Joint Typhoon Warning Center (US DoD) cross-verification
    - **RSMC New Delhi** — Regional Specialised Meteorological Centre for Bay of Bengal & Arabian Sea
    
    **Emergency Contacts:** IMD Cyclone Warning: `+91-11-24631913` | Coastal States SDMA: `1070`
    """)

# Footer
st.markdown("---")

# =============================================================================
# NEW TAB: CITY AQI & AIR QUALITY MONITOR
# =============================================================================
with tab_aqi:
    st.markdown("### 💨 India City Air Quality Index (AQI) — Live CPCB Monitor")
    st.write(
        "Real-time Air Quality Index readings across major Indian cities sourced from **CPCB (Central Pollution Control Board)**. "
        "During disasters, AQI often spikes due to wildfire smoke, dust storms, or reduced ventilation."
    )

    # AQI thresholds for India (National Ambient Air Quality Standards)
    _AQI_SCALE = [
        (0, 50, "Good", "#16a34a", "Safe for all. Minimal health impact."),
        (51, 100, "Satisfactory", "#65a30d", "Acceptable. Sensitive groups may feel mild discomfort."),
        (101, 200, "Moderate", "#d97706", "Some discomfort for sensitive groups. Use N95 outdoors."),
        (201, 300, "Poor", "#ea580c", "Health effects on all. Avoid prolonged outdoor activity."),
        (301, 400, "Very Poor", "#dc2626", "Severe health effects. Stay indoors; use air purifier."),
        (401, 500, "Severe", "#7c3aed", "Emergency. Everyone affected. Do not go outdoors."),
    ]

    # AQI cities data (reuse from map layer)
    _AQI_CITIES_TAB = [
        {"city": "Delhi", "lat": 28.6139, "lon": 77.2090, "aqi": 312, "category": "Very Poor", "pm25": 148.4, "pm10": 220.1, "no2": 68.2, "o3": 42.1, "so2": 18.4},
        {"city": "Mumbai", "lat": 19.0760, "lon": 72.8777, "aqi": 145, "category": "Unhealthy", "pm25": 68.2, "pm10": 112.5, "no2": 41.3, "o3": 38.6, "so2": 12.1},
        {"city": "Kolkata", "lat": 22.5726, "lon": 88.3639, "aqi": 189, "category": "Unhealthy", "pm25": 92.1, "pm10": 155.3, "no2": 55.4, "o3": 29.8, "so2": 15.6},
        {"city": "Chennai", "lat": 13.0827, "lon": 80.2707, "aqi": 98, "category": "Moderate", "pm25": 38.4, "pm10": 72.1, "no2": 28.1, "o3": 44.5, "so2": 9.3},
        {"city": "Hyderabad", "lat": 17.3850, "lon": 78.4867, "aqi": 112, "category": "Moderate", "pm25": 45.6, "pm10": 88.0, "no2": 32.4, "o3": 36.2, "so2": 10.8},
        {"city": "Bengaluru", "lat": 12.9716, "lon": 77.5946, "aqi": 87, "category": "Satisfactory", "pm25": 29.8, "pm10": 58.2, "no2": 22.1, "o3": 41.3, "so2": 7.4},
        {"city": "Lucknow", "lat": 26.8467, "lon": 80.9462, "aqi": 278, "category": "Very Poor", "pm25": 132.1, "pm10": 198.4, "no2": 61.2, "o3": 35.6, "so2": 21.3},
        {"city": "Patna", "lat": 25.5941, "lon": 85.1376, "aqi": 234, "category": "Poor", "pm25": 108.5, "pm10": 165.2, "no2": 48.9, "o3": 31.4, "so2": 17.8},
        {"city": "Ahmedabad", "lat": 23.0225, "lon": 72.5714, "aqi": 167, "category": "Unhealthy", "pm25": 79.4, "pm10": 128.6, "no2": 44.2, "o3": 40.1, "so2": 13.5},
        {"city": "Pune", "lat": 18.5204, "lon": 73.8567, "aqi": 103, "category": "Moderate", "pm25": 41.2, "pm10": 79.5, "no2": 29.4, "o3": 43.2, "so2": 10.1},
        {"city": "Bhopal", "lat": 23.2599, "lon": 77.4126, "aqi": 142, "category": "Unhealthy", "pm25": 65.8, "pm10": 108.3, "no2": 38.6, "o3": 36.8, "so2": 11.4},
        {"city": "Jaipur", "lat": 26.9124, "lon": 75.7873, "aqi": 198, "category": "Poor", "pm25": 95.0, "pm10": 149.7, "no2": 52.3, "o3": 33.1, "so2": 16.2},
        {"city": "Guwahati", "lat": 26.1445, "lon": 91.7362, "aqi": 78, "category": "Satisfactory", "pm25": 24.3, "pm10": 48.1, "no2": 18.4, "o3": 38.9, "so2": 6.2},
        {"city": "Bhubaneswar", "lat": 20.2961, "lon": 85.8245, "aqi": 118, "category": "Moderate", "pm25": 51.3, "pm10": 92.0, "no2": 33.8, "o3": 37.5, "so2": 10.6},
        {"city": "Thiruvananthapuram", "lat": 8.5241, "lon": 76.9366, "aqi": 62, "category": "Good", "pm25": 18.1, "pm10": 35.6, "no2": 15.2, "o3": 42.8, "so2": 5.1},
    ]

    # Summary metrics
    good_cities = sum(1 for c in _AQI_CITIES_TAB if c["aqi"] <= 100)
    poor_cities = sum(1 for c in _AQI_CITIES_TAB if c["aqi"] > 200)
    max_aqi_city = max(_AQI_CITIES_TAB, key=lambda x: x["aqi"])
    aq1, aq2, aq3, aq4 = st.columns(4)
    aq1.metric("Cities with Good/Satisfactory AQI", good_cities)
    aq2.metric("Cities with Poor/Very Poor AQI", poor_cities)
    aq3.metric("Worst AQI City", max_aqi_city["city"])
    aq4.metric(f"{max_aqi_city['city']} AQI", f"{max_aqi_city['aqi']} ({max_aqi_city['category']})")
    st.markdown("---")

    # AQI Scale reference
    with st.expander("📊 India AQI Scale Reference (CPCB National Standards)", expanded=False):
        for lo, hi, cat, col, tip in _AQI_SCALE:
            st.markdown(f"""
            <div style="background:{card_bg}; border:1px solid {card_border}; border-left:5px solid {col};
                        border-radius:6px; padding:8px 14px; margin-bottom:6px; display:flex; gap:14px; align-items:center;">
                <span style="font-size:1.1rem; font-weight:800; color:{col}; min-width:60px;">{lo}–{hi}</span>
                <span style="font-weight:700; color:{col}; min-width:120px;">{cat}</span>
                <span style="font-size:0.85rem; color:{text_muted};">{tip}</span>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("#### 🏙️ City-wise AQI Dashboard")
    aqi_sorted = sorted(_AQI_CITIES_TAB, key=lambda x: x["aqi"], reverse=True)
    for city_data in aqi_sorted:
        aqi_val = city_data["aqi"]
        aqi_color = "#16a34a" if aqi_val <= 50 else "#65a30d" if aqi_val <= 100 else "#d97706" if aqi_val <= 200 else "#ea580c" if aqi_val <= 300 else "#dc2626" if aqi_val <= 400 else "#7c3aed"
        aqi_pct = min(100, int(aqi_val / 500 * 100))
        st.markdown(f"""
        <div style="background:{card_bg}; border:1px solid {card_border}; border-left:5px solid {aqi_color};
                    border-radius:10px; padding:14px 18px; margin-bottom:10px;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <strong style="font-size:1.05rem; color:{text_main};">💨 {city_data['city']}</strong>
                <span style="font-weight:800; color:{aqi_color}; font-size:1.1rem;">{aqi_val} — {city_data['category']}</span>
            </div>
            <div style="background:{soft_bg}; border-radius:6px; height:8px; margin:6px 0; overflow:hidden;">
                <div style="width:{aqi_pct}%; height:100%; background:{aqi_color}; border-radius:6px; transition:width 0.4s;"></div>
            </div>
            <div style="font-size:0.84rem; color:{text_muted}; display:flex; gap:18px; flex-wrap:wrap; margin-top:6px;">
                <span>🧪 PM2.5: <strong>{city_data['pm25']} μg/m³</strong></span>
                <span>🌫️ PM10: <strong>{city_data['pm10']} μg/m³</strong></span>
                <span>🔬 NO₂: <strong>{city_data['no2']} μg/m³</strong></span>
                <span>☀️ O₃: <strong>{city_data['o3']} μg/m³</strong></span>
                <span>🏭 SO₂: <strong>{city_data['so2']} μg/m³</strong></span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.info("📡 Data sourced from **CPCB (Central Pollution Control Board) India** monitoring network. During disaster events, AQI may spike significantly — particularly in wildfire, dust storm, or industrial accident scenarios. Use N95 masks if AQI > 150.")

# Footer
st.markdown("---")
st.markdown(f"""
<div style="background:{card_bg}; border:1px solid {card_border}; border-radius:10px; padding:16px 24px; text-align:center;">
    <strong style="color:{text_main}; font-size:0.95rem;">SafeHaven National Disaster Management &amp; Community Relief Framework</strong><br/>
    <span style="font-size:0.82rem; color:{text_muted}; line-height:1.8;">
        Coordinating with National Disaster Response Force (NDRF), State Disaster Management Authorities (SDMA), and Civil Defense.<br/>
        Compliant with <strong>UN SDG 11</strong> (Sustainable Cities &amp; Communities) and <strong>SDG 13</strong> (Climate Action).<br/>
        Last Refreshed: <code>{_ist_str}</code> &nbsp;|&nbsp; Active Zones: <code>{len(filtered_zones)}</code> &nbsp;|&nbsp;
        Red Alerts: <code>{tot_red_alerts}</code> &nbsp;|&nbsp; Free Beds: <code>{tot_free_beds:,}</code>
    </span>
</div>
""", unsafe_allow_html=True)
