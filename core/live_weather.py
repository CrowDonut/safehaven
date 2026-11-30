"""
Live Heavy Rain Forecasting & Compound Disaster Alerting Engine
================================================================
Integrates with Open-Meteo Live Weather API (no API key required) to fetch
real-time precipitation, wind, and 72-hour hourly rainfall forecasts for all
monitored Pan-India disaster zones, classifies rainfall using IMD thresholds,
and escalates flood/landslide/cyclone alerts dynamically.
"""

from datetime import datetime
import json
import math
from typing import Any, Dict, List, Optional, Tuple
import urllib.error
import urllib.parse
import urllib.request

# IMD-aligned 24-hour & hourly rainfall thresholds (mm)
RAIN_THRESHOLD_HEAVY_24H = 64.5
RAIN_THRESHOLD_VERY_HEAVY_24H = 115.6
RAIN_THRESHOLD_EXTREME_24H = 204.5

RAIN_THRESHOLD_HEAVY_1H = 15.0
RAIN_THRESHOLD_VERY_HEAVY_1H = 30.0
RAIN_THRESHOLD_EXTREME_1H = 50.0

ALERT_RANK = {
    "Normal": 0,
    "Yellow Alert": 1,
    "Orange Alert": 2,
    "Red Alert": 3,
}

OPEN_METEO_BASE_URL = "https://api.open-meteo.com/v1/forecast"

WMO_WEATHER_SUMMARY = {
    0: "Clear Sky",
    1: "Mainly Clear",
    2: "Partly Cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing Rime Fog",
    51: "Light Drizzle",
    53: "Moderate Drizzle",
    55: "Dense Drizzle",
    61: "Slight Rain",
    63: "Moderate Rain",
    65: "Heavy Rain",
    71: "Slight Snow",
    73: "Moderate Snow",
    75: "Heavy Snow",
    80: "Rain Showers",
    81: "Heavy Rain Showers",
    82: "Violent Rain Showers",
    95: "Thunderstorm",
    96: "Thunderstorm + Slight Hail",
    99: "Thunderstorm + Heavy Hail",
}


def classify_rainfall_alert(forecast_24h_mm: float, peak_hourly_mm: float = 0.0) -> Dict[str, str]:
    """
    Classifies rainfall intensity using India Meteorological Department (IMD)
    24-hour cumulative and hourly cloudburst/flash-flood thresholds.
    """
    if forecast_24h_mm >= RAIN_THRESHOLD_EXTREME_24H or peak_hourly_mm >= RAIN_THRESHOLD_EXTREME_1H:
        return {
            "level": "Extremely Heavy Rain",
            "color": "#9333ea",
            "severity": "CRITICAL",
            "alert_status": "Red Alert",
        }
    if forecast_24h_mm >= RAIN_THRESHOLD_VERY_HEAVY_24H or peak_hourly_mm >= RAIN_THRESHOLD_VERY_HEAVY_1H:
        return {
            "level": "Very Heavy Rain",
            "color": "#dc2626",
            "severity": "HIGH",
            "alert_status": "Red Alert",
        }
    if forecast_24h_mm >= RAIN_THRESHOLD_HEAVY_24H or peak_hourly_mm >= RAIN_THRESHOLD_HEAVY_1H:
        return {
            "level": "Heavy Rain",
            "color": "#ea580c",
            "severity": "HIGH",
            "alert_status": "Orange Alert",
        }
    if forecast_24h_mm >= 15.6 or peak_hourly_mm >= 5.0:
        return {
            "level": "Moderate Rain",
            "color": "#0284c7",
            "severity": "ADVISORY",
            "alert_status": "Yellow Alert",
        }
    return {
        "level": "Normal / Light",
        "color": "#16a34a",
        "severity": "INFO",
        "alert_status": "Normal",
    }


def evaluate_compound_disaster(zone: Dict[str, Any], weather: Dict[str, Any]) -> Dict[str, Any]:
    """
    Evaluates compound disaster risks (Flash Flood, Landslide, Cyclone Squall,
    Heatwave) by combining static zone vulnerability with live weather telemetry.
    """
    forecast_24h = float(weather.get("forecast_24h_mm", 0.0))
    peak_1h = float(weather.get("peak_hourly_mm", 0.0))
    wind_kmh = float(weather.get("wind_kmh", 0.0))
    temp_c = float(weather.get("temp_c", 28.0))
    disaster_type = zone.get("disaster_type", "Flood")

    rain_alert = classify_rainfall_alert(forecast_24h, peak_1h)
    triggered_hazards: List[str] = []

    if forecast_24h >= RAIN_THRESHOLD_VERY_HEAVY_24H or peak_1h >= RAIN_THRESHOLD_VERY_HEAVY_1H:
        if disaster_type == "Landslide":
            triggered_hazards.append("Landslide & Debris Mudflow Trigger")
        else:
            triggered_hazards.append("Flash Flood & River Overflow Warning")
    elif forecast_24h >= RAIN_THRESHOLD_HEAVY_24H or peak_1h >= RAIN_THRESHOLD_HEAVY_1H:
        if disaster_type == "Landslide":
            triggered_hazards.append("Slope Saturation Watch")
        else:
            triggered_hazards.append("Urban Waterlogging & Flood Watch")

    if wind_kmh >= 60.0 and disaster_type == "Cyclone":
        triggered_hazards.append("Cyclonic Gale & Storm Surge Risk")
    elif wind_kmh >= 50.0:
        triggered_hazards.append("High Wind Advisory")

    if temp_c >= 42.0:
        triggered_hazards.append("Severe Heatwave Stress")

    base_status = zone.get("status", "Yellow Alert")
    weather_status = rain_alert["alert_status"]
    if wind_kmh >= 80.0 or temp_c >= 45.0:
        weather_status = "Red Alert"

    base_rank = ALERT_RANK.get(base_status, 1)
    weather_rank = ALERT_RANK.get(weather_status, 0)

    if weather_rank > base_rank:
        effective_status = weather_status
        escalated = True
    else:
        effective_status = base_status
        escalated = False

    return {
        "rain_alert_level": rain_alert["level"],
        "rain_alert_color": rain_alert["color"],
        "rain_severity": rain_alert["severity"],
        "triggered_hazards": triggered_hazards,
        "effective_status": effective_status,
        "escalated": escalated,
    }


def _parse_open_meteo_item(item: Dict[str, Any]) -> Dict[str, Any]:
    """Parses a single Open-Meteo location payload into normalized telemetry."""
    current = item.get("current", {}) or {}
    hourly = item.get("hourly", {}) or {}

    times = hourly.get("time", []) or []
    precip = [float(x) if x is not None else 0.0 for x in (hourly.get("precipitation", []) or [])]
    probs = [int(x) if x is not None else 0 for x in (hourly.get("precipitation_probability", []) or [])]

    precip_24h = precip[:24]
    precip_72h = precip[:72]
    probs_24h = probs[:24]

    forecast_24h_mm = round(sum(precip_24h), 1)
    forecast_72h_mm = round(sum(precip_72h), 1)
    peak_hourly_mm = round(max(precip_24h), 1) if precip_24h else 0.0
    rain_prob_max = max(probs_24h) if probs_24h else 0

    live_rain_now = float(current.get("rain") or current.get("precipitation") or 0.0)
    wind_kmh = float(current.get("wind_speed_10m") or 0.0)
    wind_gusts_kmh = float(current.get("wind_gusts_10m") or wind_kmh * 1.25)
    temp_c = float(current.get("temperature_2m") or 28.0)
    feels_like_c = float(current.get("apparent_temperature") or temp_c)
    humidity_pct = int(current.get("relative_humidity_2m") or 70)
    pressure_hpa = float(current.get("pressure_msl") or 1010.0)
    cloud_cover_pct = int(current.get("cloud_cover") or 40)
    weather_code = int(current.get("weather_code") or 0)
    weather_summary = WMO_WEATHER_SUMMARY.get(weather_code, "Active Weather")

    return {
        "live_rain_now_mm": round(live_rain_now, 1),
        "forecast_24h_mm": forecast_24h_mm,
        "forecast_72h_mm": forecast_72h_mm,
        "peak_hourly_mm": peak_hourly_mm,
        "rain_prob_max": rain_prob_max,
        "wind_kmh": round(wind_kmh, 1),
        "wind_gusts_kmh": round(wind_gusts_kmh, 1),
        "temp_c": round(temp_c, 1),
        "feels_like_c": round(feels_like_c, 1),
        "humidity_pct": humidity_pct,
        "pressure_hpa": round(pressure_hpa, 1),
        "cloud_cover_pct": cloud_cover_pct,
        "weather_code": weather_code,
        "weather_summary": weather_summary,
        "hourly_times": times[:72],
        "hourly_precip": precip_72h,
        "hourly_prob": probs[:72],
    }


def generate_offline_fallback_weather(zones: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """
    Deterministic fallback telemetry used only when Open-Meteo cannot be reached
    (e.g., offline environment or network timeout).
    """
    fallback: Dict[str, Dict[str, Any]] = {}
    for idx, z in enumerate(zones):
        status = z.get("status", "Yellow Alert")
        dtype = z.get("disaster_type", "Flood")
        if dtype == "Heatwave":
            base_24h, peak_1h, now_mm, wind, temp = 0.0, 0.0, 0.0, 18.0, 46.5
        elif status == "Red Alert":
            base_24h = 135.0 + (idx % 5) * 20.0
            peak_1h = 26.0 + (idx % 4) * 5.0
            now_mm = round(peak_1h * 0.45, 1)
            wind = 68.0 if dtype == "Cyclone" else 32.0
            temp = 26.5
        elif status == "Orange Alert":
            base_24h = 72.0 + (idx % 4) * 10.0
            peak_1h = 14.0 + (idx % 3) * 3.0
            now_mm = round(peak_1h * 0.35, 1)
            wind = 48.0 if dtype == "Cyclone" else 24.0
            temp = 27.5
        else:
            base_24h = 18.0 + (idx % 3) * 6.0
            peak_1h = 4.5
            now_mm = 1.2
            wind = 16.0
            temp = 29.0

        hourly_precip = [
            round(max(0.0, (base_24h / 24.0) * (1.0 + 0.6 * math.sin(h / 3.5))), 1)
            for h in range(72)
        ]
        hourly_prob = [min(95, int(35 + base_24h * 0.4)) for _ in range(72)]
        hourly_times = [f"T+{h:02d}h" for h in range(72)]

        w_code = 65 if base_24h >= 64.5 else (0 if dtype == "Heatwave" else 3)
        fallback[z["id"]] = {
            "live_rain_now_mm": now_mm,
            "forecast_24h_mm": round(base_24h, 1),
            "forecast_72h_mm": round(base_24h * 2.1, 1),
            "peak_hourly_mm": round(peak_1h, 1),
            "rain_prob_max": max(hourly_prob),
            "wind_kmh": wind,
            "wind_gusts_kmh": round(wind * 1.35, 1),
            "temp_c": temp,
            "feels_like_c": round(temp + 2.5, 1),
            "humidity_pct": 88 if base_24h >= 64.5 else (28 if dtype == "Heatwave" else 68),
            "pressure_hpa": 996.0 if dtype == "Cyclone" else 1008.0,
            "cloud_cover_pct": 92 if base_24h >= 64.5 else 35,
            "weather_code": w_code,
            "weather_summary": WMO_WEATHER_SUMMARY.get(w_code, "Active Weather"),
            "hourly_times": hourly_times,
            "hourly_precip": hourly_precip,
            "hourly_prob": hourly_prob,
        }
    return fallback


def fetch_live_weather_batch(
    zones: List[Dict[str, Any]],
    chunk_size: int = 25,
    timeout: int = 8,
) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Any]]:
    """
    Fetches live current weather and 72-hour precipitation forecasts from
    Open-Meteo for all zones in batched requests. Falls back gracefully if
    network access is unavailable.
    """
    fetched_at = datetime.now().strftime("%d %b %Y, %I:%M %p IST")
    if not zones:
        return {}, {"source": "live_open_meteo", "fetched_at": fetched_at, "error": None}

    weather_by_id: Dict[str, Dict[str, Any]] = {}
    try:
        for i in range(0, len(zones), chunk_size):
            batch = zones[i : i + chunk_size]
            lats = ",".join(str(z["lat"]) for z in batch)
            lons = ",".join(str(z["lon"]) for z in batch)
            params = urllib.parse.urlencode(
                {
                    "latitude": lats,
                    "longitude": lons,
                    "current": "temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,rain,weather_code,cloud_cover,pressure_msl,wind_speed_10m,wind_gusts_10m",
                    "hourly": "precipitation,rain,precipitation_probability",
                    "forecast_days": 3,
                    "timezone": "Asia/Kolkata",
                }
            )
            url = f"{OPEN_METEO_BASE_URL}?{params}"
            req = urllib.request.Request(url, headers={"User-Agent": "SafeHaven-India/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                payload = json.loads(resp.read().decode("utf-8"))

            items = payload if isinstance(payload, list) else [payload]
            for zone, item in zip(batch, items):
                weather_by_id[zone["id"]] = _parse_open_meteo_item(item)

        return weather_by_id, {
            "source": "live_open_meteo",
            "fetched_at": fetched_at,
            "error": None,
        }
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        fallback = generate_offline_fallback_weather(zones)
        return fallback, {
            "source": "offline_fallback",
            "fetched_at": fetched_at,
            "error": str(exc),
        }


def enrich_zones_with_weather(
    zones: List[Dict[str, Any]],
    weather_by_id: Dict[str, Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Returns new zone dicts enriched with live weather metrics, IMD rainfall
    alert classification, compound disaster triggers, and effective status.
    """
    enriched: List[Dict[str, Any]] = []
    for z in zones:
        w = weather_by_id.get(z["id"], {})
        compound = evaluate_compound_disaster(z, w)
        merged = dict(z)
        merged.update(
            {
                "live_rain_now_mm": w.get("live_rain_now_mm", 0.0),
                "forecast_24h_mm": w.get("forecast_24h_mm", 0.0),
                "forecast_72h_mm": w.get("forecast_72h_mm", 0.0),
                "peak_hourly_mm": w.get("peak_hourly_mm", 0.0),
                "rain_prob_max": w.get("rain_prob_max", 0),
                "wind_kmh": w.get("wind_kmh", 0.0),
                "wind_gusts_kmh": w.get("wind_gusts_kmh", 0.0),
                "temp_c": w.get("temp_c", 28.0),
                "feels_like_c": w.get("feels_like_c", 28.0),
                "humidity_pct": w.get("humidity_pct", 70),
                "pressure_hpa": w.get("pressure_hpa", 1010.0),
                "cloud_cover_pct": w.get("cloud_cover_pct", 40),
                "weather_summary": w.get("weather_summary", "Active Weather"),
                "hourly_times": w.get("hourly_times", []),
                "hourly_precip": w.get("hourly_precip", []),
                "hourly_prob": w.get("hourly_prob", []),
                **compound,
            }
        )
        enriched.append(merged)
    return enriched


def build_live_weather_bulletins(enriched_zones: List[Dict[str, Any]], limit: int = 5) -> List[Dict[str, str]]:
    """
    Generates automated early-warning bulletins from live rainfall and compound
    disaster triggers for display in the Live News & Alerts feed.
    """
    candidates = [
        z
        for z in enriched_zones
        if z.get("rain_alert_level") in ("Heavy Rain", "Very Heavy Rain", "Extremely Heavy Rain")
        or z.get("escalated")
        or z.get("triggered_hazards")
    ]
    candidates.sort(key=lambda x: (x.get("forecast_24h_mm", 0.0), x.get("peak_hourly_mm", 0.0)), reverse=True)

    bulletins: List[Dict[str, str]] = []
    for idx, z in enumerate(candidates[:limit], start=1):
        triggers = ", ".join(z.get("triggered_hazards") or [z.get("hazard", "Severe Weather")])
        bulletins.append(
            {
                "id": f"LIVE-RAIN-{idx:02d}",
                "time": "Live Forecast",
                "agency": "SafeHaven Live Weather & IMD Threshold Monitor",
                "headline": (
                    f"{z['rain_alert_level']}: {z['name']}, {z['state']} "
                    f"({z['forecast_24h_mm']} mm / 24h forecasted)"
                ),
                "category": z.get("disaster_type", "Heavy Rain"),
                "severity": z.get("rain_severity", "HIGH"),
                "impact": (
                    f"Triggers: {triggers}. Peak intensity {z['peak_hourly_mm']} mm/h, "
                    f"wind {z['wind_kmh']} km/h. Effective status: {z['effective_status']}."
                ),
            }
        )
    return bulletins
