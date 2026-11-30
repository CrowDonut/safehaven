"""
Live Disaster Intelligence Engine
==================================
Integrates real-time disaster data from:
  1. GDACS (Global Disaster Alert & Coordination System) — UN-backed RSS feed
  2. ReliefWeb API (UN OCHA) — official India disaster reports & alerts
  3. Open-Meteo Severe Weather Events (via existing live_weather.py)

All feeds are free, no API key required.
Falls back gracefully when offline.
"""

import json
import math
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

GDACS_RSS_URL = "https://www.gdacs.org/xml/rss.xml"
RELIEFWEB_API = "https://api.reliefweb.int/v1/disasters"

# GDACS alert colour → severity mapping
GDACS_ALERT_SEVERITY = {
    "Red": "CRITICAL",
    "Orange": "HIGH",
    "Green": "ADVISORY",
}

# Map GDACS event type codes to readable names
GDACS_EVENT_NAMES = {
    "FL": "Flood",
    "TC": "Cyclone",
    "EQ": "Earthquake",
    "VO": "Volcanic Eruption",
    "DR": "Drought",
    "WF": "Wildfire",
    "LS": "Landslide",
    "TS": "Tsunami",
}


def _safe_text(element: Optional[ET.Element], default: str = "") -> str:
    if element is None:
        return default
    return (element.text or "").strip()


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance between two lat/lon points in km."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _india_bbox(lat: float, lon: float, margin_deg: float = 2.0) -> bool:
    """Returns True if the point is within or near India's bounding box."""
    return (6.0 - margin_deg) <= lat <= (37.1 + margin_deg) and (68.0 - margin_deg) <= lon <= (97.5 + margin_deg)


def fetch_gdacs_live_events(timeout: int = 8) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Fetches the latest global disaster events from GDACS RSS and filters those
    affecting India (by country name or bounding-box proximity).
    Returns (events_list, meta_dict).
    """
    fetched_at = datetime.now().strftime("%d %b %Y, %I:%M %p IST")
    try:
        req = urllib.request.Request(
            GDACS_RSS_URL,
            headers={"User-Agent": "SafeHaven-India/1.0 (disaster-management-platform)"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw_xml = resp.read().decode("utf-8", errors="replace")

        root = ET.fromstring(raw_xml)
        channel = root.find("channel")
        if channel is None:
            raise ValueError("No <channel> in GDACS RSS")

        ns = {
            "gdacs": "http://www.gdacs.org",
            "geo": "http://www.w3.org/2003/01/geo/wgs84_pos#",
            "dc": "http://purl.org/dc/elements/1.1/",
        }

        events: List[Dict[str, Any]] = []
        for item in channel.findall("item"):
            title = _safe_text(item.find("title"), "Unknown Event")
            description = _safe_text(item.find("description"), "")
            link = _safe_text(item.find("link"), "#")
            pub_date = _safe_text(item.find("pubDate"), "")

            # GDACS namespace fields
            alert_level = _safe_text(item.find("gdacs:alertlevel", ns), "Green")
            alert_score = _safe_text(item.find("gdacs:alertscore", ns), "0")
            event_type = _safe_text(item.find("gdacs:eventtype", ns), "")
            country = _safe_text(item.find("gdacs:country", ns), "")
            population_affected = _safe_text(item.find("gdacs:population", ns), "Unknown")
            severity_text = _safe_text(item.find("gdacs:severity", ns), "")
            vulnerability = _safe_text(item.find("gdacs:vulnerability", ns), "")

            lat_el = item.find("geo:lat", ns)
            lon_el = item.find("geo:long", ns)
            try:
                lat = float(_safe_text(lat_el, "0"))
                lon = float(_safe_text(lon_el, "0"))
            except ValueError:
                lat, lon = 0.0, 0.0

            # Filter: India by country name or bounding box
            is_india = (
                "india" in country.lower()
                or "india" in title.lower()
                or (lat != 0.0 and lon != 0.0 and _india_bbox(lat, lon))
            )
            if not is_india:
                continue

            events.append({
                "source": "GDACS",
                "title": title,
                "event_type": GDACS_EVENT_NAMES.get(event_type, event_type or "Disaster"),
                "alert_level": alert_level,
                "severity": GDACS_ALERT_SEVERITY.get(alert_level, "ADVISORY"),
                "country": country,
                "lat": lat,
                "lon": lon,
                "description": description[:300] if description else severity_text[:300],
                "population_affected": population_affected,
                "vulnerability": vulnerability,
                "link": link,
                "pub_date": pub_date,
                "alert_score": alert_score,
            })

        return events, {
            "source": "gdacs_live",
            "fetched_at": fetched_at,
            "total_fetched": len(events),
            "error": None,
        }

    except (urllib.error.URLError, ET.ParseError, TimeoutError, OSError) as exc:
        return _gdacs_fallback_events(), {
            "source": "gdacs_fallback",
            "fetched_at": fetched_at,
            "total_fetched": 0,
            "error": str(exc),
        }


def _gdacs_fallback_events() -> List[Dict[str, Any]]:
    """Representative static GDACS-style events for offline / demo mode."""
    return [
        {
            "source": "GDACS (Demo)",
            "title": "Tropical Cyclone — Bay of Bengal (Near Odisha Coast)",
            "event_type": "Cyclone",
            "alert_level": "Red",
            "severity": "CRITICAL",
            "country": "India",
            "lat": 19.5,
            "lon": 86.3,
            "description": "Severe cyclonic storm tracking northwest. Expected landfall Odisha-Bengal coast with 155 km/h winds and 3.5m storm surge.",
            "population_affected": "2.1 million within 100km radius",
            "vulnerability": "High coastal density, low-lying delta",
            "link": "https://www.gdacs.org",
            "pub_date": datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0000"),
            "alert_score": "2.5",
        },
        {
            "source": "GDACS (Demo)",
            "title": "Major River Flood — Brahmaputra (Assam)",
            "event_type": "Flood",
            "alert_level": "Red",
            "severity": "CRITICAL",
            "country": "India",
            "lat": 26.5,
            "lon": 91.7,
            "description": "Brahmaputra overtopped embankments at Dhubri and Majuli. Significant inundation across 24 districts.",
            "population_affected": "3.8 lakh displaced",
            "vulnerability": "Island chars, low embankments, agricultural land",
            "link": "https://www.gdacs.org",
            "pub_date": datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0000"),
            "alert_score": "2.1",
        },
        {
            "source": "GDACS (Demo)",
            "title": "Flash Flood & Landslide — Wayanad, Kerala",
            "event_type": "Flood",
            "alert_level": "Orange",
            "severity": "HIGH",
            "country": "India",
            "lat": 11.55,
            "lon": 76.1,
            "description": "Meppadi-Mundakkai hillside collapse with debris mudflow blocking NH-766. Multiple villages isolated.",
            "population_affected": "14,000 in affected hamlets",
            "vulnerability": "Steep slopes, remote access, tribal communities",
            "link": "https://www.gdacs.org",
            "pub_date": datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0000"),
            "alert_score": "1.8",
        },
        {
            "source": "GDACS (Demo)",
            "title": "Urban Flash Flood — Mumbai Metropolitan Region",
            "event_type": "Flood",
            "alert_level": "Orange",
            "severity": "HIGH",
            "country": "India",
            "lat": 19.07,
            "lon": 72.87,
            "description": "Mithi river overflow and high tide combine with 180mm cloudburst. Lowlands of Kurla, Sion and Dharavi submerged.",
            "population_affected": "1.2 million in low-lying wards",
            "vulnerability": "Dense informal settlements, low storm-drain capacity",
            "link": "https://www.gdacs.org",
            "pub_date": datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0000"),
            "alert_score": "1.5",
        },
        {
            "source": "GDACS (Demo)",
            "title": "Severe Heatwave — Rajasthan / Vidarbha Plateau",
            "event_type": "Drought",
            "alert_level": "Orange",
            "severity": "HIGH",
            "country": "India",
            "lat": 25.5,
            "lon": 73.0,
            "description": "IMD issued severe heatwave alert. Barmer 49.2°C, Nagpur 46.8°C. Heat-related mortality being tracked.",
            "population_affected": "8.4 million in extreme heat zones",
            "vulnerability": "Outdoor labour, elderly, children, water scarcity",
            "link": "https://www.gdacs.org",
            "pub_date": datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0000"),
            "alert_score": "1.2",
        },
    ]


def fetch_reliefweb_india_disasters(timeout: int = 8) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Fetches the latest India-specific disaster reports from the UN ReliefWeb API.
    """
    fetched_at = datetime.now().strftime("%d %b %Y, %I:%M %p IST")
    try:
        payload = json.dumps({
            "filter": {
                "operator": "AND",
                "conditions": [
                    {"field": "country.name", "value": "India"},
                    {"field": "status", "value": ["alert", "ongoing"], "operator": "OR"},
                ],
            },
            "sort": ["date:desc"],
            "limit": 8,
            "fields": {
                "include": ["name", "status", "date", "type", "url", "description-html"]
            },
        }).encode()

        req = urllib.request.Request(
            f"{RELIEFWEB_API}?appname=safehaven-india&profile=minimal",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "User-Agent": "SafeHaven-India/1.0",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        events = []
        for item in data.get("data", []):
            fields = item.get("fields", {})
            d_type_list = fields.get("type", [{}])
            d_type = d_type_list[0].get("name", "Disaster") if d_type_list else "Disaster"
            date_info = fields.get("date", {})
            date_str = date_info.get("event", date_info.get("created", ""))
            try:
                dt = datetime.fromisoformat(date_str[:10])
                display_date = dt.strftime("%d %b %Y")
            except Exception:
                display_date = date_str[:10] if date_str else "Recent"

            events.append({
                "source": "ReliefWeb / UN OCHA",
                "name": fields.get("name", "India Disaster"),
                "status": fields.get("status", "ongoing").capitalize(),
                "type": d_type,
                "date": display_date,
                "url": fields.get("url", "https://reliefweb.int"),
            })
        return events, {"source": "reliefweb_live", "fetched_at": fetched_at, "error": None}

    except (urllib.error.URLError, TimeoutError, KeyError, ValueError, OSError) as exc:
        return _reliefweb_fallback(), {"source": "reliefweb_fallback", "fetched_at": fetched_at, "error": str(exc)}


def _reliefweb_fallback() -> List[Dict[str, Any]]:
    return [
        {"source": "ReliefWeb (Demo)", "name": "India: Assam Floods 2026 — Brahmaputra Major Inundation", "status": "Ongoing", "type": "Flood", "date": "Nov 2026", "url": "https://reliefweb.int"},
        {"source": "ReliefWeb (Demo)", "name": "India: Cyclone Alert — Bay of Bengal (Odisha Coast)", "status": "Alert", "type": "Tropical Cyclone", "date": "Nov 2026", "url": "https://reliefweb.int"},
        {"source": "ReliefWeb (Demo)", "name": "India: Wayanad Landslide & Rescue Operations", "status": "Ongoing", "type": "Landslide", "date": "Nov 2026", "url": "https://reliefweb.int"},
        {"source": "ReliefWeb (Demo)", "name": "India: Bihar Kosi & Ganga Flood Emergency", "status": "Ongoing", "type": "Flood", "date": "Nov 2026", "url": "https://reliefweb.int"},
        {"source": "ReliefWeb (Demo)", "name": "India: Heatwave Emergency — Rajasthan & Vidarbha", "status": "Ongoing", "type": "Heat Wave", "date": "Nov 2026", "url": "https://reliefweb.int"},
    ]


def compute_zone_resource_needs(zones: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Computes dynamic resource requirements for each zone based on population
    at risk, alert level, disaster type, and live rainfall intensity.
    Returns zones sorted by urgency with resource pack estimates.
    """
    needs = []
    for z in zones:
        pop = z.get("pop_at_risk", 0)
        status = z.get("effective_status", z.get("status", "Yellow Alert"))
        dtype = z.get("disaster_type", "Flood")
        rain24h = z.get("forecast_24h_mm", 0.0)
        wind = z.get("wind_kmh", 0.0)
        shelter_free = z.get("shelter_free", 0)

        # Urgency score (0–100)
        status_score = {"Red Alert": 100, "Orange Alert": 65, "Yellow Alert": 30, "Normal": 5}.get(status, 30)
        rain_score = min(40, rain24h * 0.18)
        wind_score = min(20, wind * 0.14) if dtype == "Cyclone" else 0
        gap_score = min(20, max(0, (pop - shelter_free) / max(pop, 1) * 20))
        urgency = round(min(100, status_score + rain_score + wind_score + gap_score), 1)

        # Resource estimates (persons * daily_rate)
        water_liters = round(pop * 3.0)        # 3 L / person / day
        food_meals = round(pop * 2.5)          # 2.5 meals / person / day
        trauma_kits = round(pop / 150)         # 1 kit per 150 persons
        medicine_packs = round(pop / 80)       # 1 pack per 80 persons
        rescue_boats = round(pop / 2500) if dtype in ("Flood", "Cyclone") else 0
        helicopters = round(pop / 25000) if dtype in ("Flood", "Landslide", "Cyclone") else 0

        # Gap between shelter capacity and population
        shelter_gap = max(0, pop - z.get("shelter_cap", 0))

        needs.append({
            "id": z.get("id"),
            "name": z.get("name"),
            "district": z.get("district", ""),
            "state": z.get("state"),
            "disaster_type": dtype,
            "status": status,
            "pop_at_risk": pop,
            "shelter_free": shelter_free,
            "shelter_gap": shelter_gap,
            "urgency_score": urgency,
            "water_liters": water_liters,
            "food_meals": food_meals,
            "trauma_kits": trauma_kits,
            "medicine_packs": medicine_packs,
            "rescue_boats": rescue_boats,
            "helicopters": helicopters,
            "rain24h": rain24h,
            "wind_kmh": wind,
        })

    needs.sort(key=lambda x: x["urgency_score"], reverse=True)
    return needs


USGS_EARTHQUAKE_API = "https://earthquake.usgs.gov/fdsnws/event/1/query"


def fetch_usgs_india_earthquakes(
    min_mag: float = 3.5,
    limit: int = 15,
    timeout: int = 8,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Fetches recent seismic events (M >= min_mag) in and around India from the
    USGS Earthquake Hazards Program GeoJSON API. Falls back gracefully offline.
    """
    fetched_at = datetime.now().strftime("%d %b %Y, %I:%M %p IST")
    try:
        params = urllib.parse.urlencode({
            "format": "geojson",
            "minmagnitude": min_mag,
            "minlatitude": 5.0,
            "maxlatitude": 38.0,
            "minlongitude": 67.0,
            "maxlongitude": 98.0,
            "limit": limit,
            "orderby": "time",
        })
        req = urllib.request.Request(
            f"{USGS_EARTHQUAKE_API}?{params}",
            headers={"User-Agent": "SafeHaven-India/1.0"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        quakes: List[Dict[str, Any]] = []
        for feat in data.get("features", []):
            props = feat.get("properties", {}) or {}
            geom = feat.get("geometry", {}) or {}
            coords = geom.get("coordinates", [0.0, 0.0, 10.0])
            lon, lat = float(coords[0]), float(coords[1])
            depth_km = round(float(coords[2]), 1) if len(coords) > 2 else 10.0
            mag = round(float(props.get("mag") or 0.0), 1)
            ts_ms = props.get("time") or 0
            time_str = (
                datetime.fromtimestamp(ts_ms / 1000.0, tz=timezone.utc).strftime("%d %b %Y, %H:%M UTC")
                if ts_ms
                else "Recent"
            )
            severity = "CRITICAL" if mag >= 5.5 else ("HIGH" if mag >= 4.5 else "ADVISORY")
            quakes.append({
                "id": feat.get("id", "EQ"),
                "source": "USGS Seismic",
                "title": props.get("title", f"M {mag} Earthquake"),
                "place": props.get("place", "India Region"),
                "mag": mag,
                "depth_km": depth_km,
                "lat": lat,
                "lon": lon,
                "time_str": time_str,
                "url": props.get("url", "https://earthquake.usgs.gov"),
                "severity": severity,
            })

        return quakes, {"source": "usgs_live", "fetched_at": fetched_at, "error": None}
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        fallback = [
            {"id": "EQ-DEMO-1", "source": "USGS (Demo)", "title": "M 4.6 - Chamoli-Joshimath Himalayan Belt", "place": "Uttarakhand, India", "mag": 4.6, "depth_km": 10.0, "lat": 30.52, "lon": 79.55, "time_str": "Recent", "url": "https://earthquake.usgs.gov", "severity": "HIGH"},
            {"id": "EQ-DEMO-2", "source": "USGS (Demo)", "title": "M 4.2 - Andaman & Nicobar Trench", "place": "Port Blair Region, India", "mag": 4.2, "depth_km": 24.0, "lat": 11.75, "lon": 92.85, "time_str": "Recent", "url": "https://earthquake.usgs.gov", "severity": "ADVISORY"},
            {"id": "EQ-DEMO-3", "source": "USGS (Demo)", "title": "M 4.1 - Indo-Burma Manipur Border", "place": "Imphal East, Manipur", "mag": 4.1, "depth_km": 18.0, "lat": 24.85, "lon": 94.15, "time_str": "Recent", "url": "https://earthquake.usgs.gov", "severity": "ADVISORY"},
        ]
        return fallback, {"source": "usgs_fallback", "fetched_at": fetched_at, "error": str(exc)}


def find_nearest_shelters(
    origin_lat: float,
    origin_lon: float,
    zones: List[Dict[str, Any]],
    top_k: int = 3,
) -> List[Dict[str, Any]]:
    """
    Finds the top_k closest verified shelters with available beds from a given
    (origin_lat, origin_lon) coordinate using great-circle Haversine distance.
    """
    results: List[Dict[str, Any]] = []
    for z in zones:
        if z.get("shelter_free", 0) <= 0:
            continue
        s_lat = float(z.get("shelter_lat", z["lat"]))
        s_lon = float(z.get("shelter_lon", z["lon"]))
        dist_km = round(_haversine_km(origin_lat, origin_lon, s_lat, s_lon), 1)
        gmaps_url = f"https://www.google.com/maps/dir/?api=1&origin={origin_lat},{origin_lon}&destination={s_lat},{s_lon}"
        results.append({
            "zone_id": z.get("id"),
            "shelter_near": z.get("shelter_near"),
            "shelter_type": z.get("shelter_type", "Shelter"),
            "shelter_address": z.get("shelter_address", z.get("shelter_near")),
            "state": z.get("state"),
            "district": z.get("district", ""),
            "shelter_lat": s_lat,
            "shelter_lon": s_lon,
            "shelter_free": z.get("shelter_free", 0),
            "shelter_cap": z.get("shelter_cap", 0),
            "distance_km": dist_km,
            "est_drive_mins": max(5, round(dist_km / 35.0 * 60)),
            "helpline": z.get("helpline", "112"),
            "rain_24h_mm": z.get("forecast_24h_mm", 0.0),
            "gmaps_url": gmaps_url,
        })
    results.sort(key=lambda x: x["distance_km"])
    return results[:top_k]
