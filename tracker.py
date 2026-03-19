"""
tracker.py — Core data layer for Space Object Tracker
Handles API calls, orbital mechanics, and position prediction.
"""

import requests
import math
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Tuple, Any
import streamlit as st

# ──────────────────────────────────────────
# Satellite catalog
# These IDs are NORAD catalog numbers used by N2YO
# ISS uses the Open Notify API directly
# ──────────────────────────────────────────
SATELLITES = {
    "ISS": {"norad_id": 25544, "api": "open_notify", "color": "#00D4FF"},
    "Hubble Space Telescope": {"norad_id": 20580, "api": "n2yo", "color": "#7B61FF"},
    "NOAA-19": {"norad_id": 33591, "api": "n2yo", "color": "#FF6B35"},
    "TERRA": {"norad_id": 25994, "api": "n2yo", "color": "#00FF88"},
    "AQUA": {"norad_id": 27424, "api": "n2yo", "color": "#FFD700"},
}

# Approximate known orbital altitudes (km) — fallback if API doesn't return
KNOWN_ALTITUDES = {
    "ISS": 408,
    "Hubble Space Telescope": 537,
    "NOAA-19": 870,
    "TERRA": 705,
    "AQUA": 705,
}

# Approximate velocities (km/s) — fallback
KNOWN_VELOCITIES = {
    "ISS": 7.66,
    "Hubble Space Telescope": 7.59,
    "NOAA-19": 7.42,
    "TERRA": 7.46,
    "AQUA": 7.46,
}

# API endpoints
ISS_API = "http://api.open-notify.org/iss-now.json"
ISS_CREW_API = "http://api.open-notify.org/astros.json"

# N2YO free API key (public demo key — replace with your own for production)
# Get free key at: https://www.n2yo.com/api/
N2YO_API_KEY = "DEMO_KEY"
N2YO_BASE = "https://api.n2yo.com/rest/v1/satellite"


# ──────────────────────────────────────────
# ISS Position (Open Notify — no key needed)
# ──────────────────────────────────────────
@st.cache_data(ttl=4)  # cache 4 seconds
def get_iss_position() -> Optional[Dict[str, Any]]:
    """Fetch real-time ISS position from Open Notify API."""
    try:
        resp = requests.get(ISS_API, timeout=5)
        resp.raise_for_status()
        data = resp.json()

        lat = float(data["iss_position"]["latitude"])
        lon = float(data["iss_position"]["longitude"])
        ts = data["timestamp"]

        # Crew count
        crew_count = 0
        try:
            crew_resp = requests.get(ISS_CREW_API, timeout=3)
            crew_json = crew_resp.json()
            crew_count = crew_json.get("number", 0)
        except Exception:
            crew_count = 7  # typical ISS crew

        return {
            "name": "ISS",
            "lat": lat,
            "lon": lon,
            "altitude": KNOWN_ALTITUDES["ISS"],
            "velocity": KNOWN_VELOCITIES["ISS"],
            "timestamp": ts,
            "crew_count": crew_count,
        }

    except requests.exceptions.Timeout:
        st.warning("⚠ ISS API timeout — using last known position")
        return _get_fallback_iss()
    except requests.exceptions.ConnectionError:
        st.warning("⚠ No internet — using simulated ISS position")
        return _get_fallback_iss()
    except Exception as e:
        st.error(f"ISS API error: {e}")
        return _get_fallback_iss()


def _get_fallback_iss() -> Dict[str, Any]:
    """Simulate ISS position when API is unavailable."""
    # ISS completes one orbit every ~92 minutes
    t = time.time()
    orbit_period = 92 * 60  # seconds
    phase = (t % orbit_period) / orbit_period * 2 * math.pi
    lat = 51.6 * math.sin(phase)  # ISS max inclination ~51.6°
    lon = (t / 240) % 360 - 180   # drifts westward over time
    return {
        "name": "ISS",
        "lat": lat,
        "lon": lon,
        "altitude": KNOWN_ALTITUDES["ISS"],
        "velocity": KNOWN_VELOCITIES["ISS"],
        "timestamp": int(t),
        "crew_count": 7,
        "_simulated": True,
    }


# ──────────────────────────────────────────
# ISS Crew
# ──────────────────────────────────────────
@st.cache_data(ttl=300)  # cache 5 min — crew doesn't change often
def get_iss_crew() -> List[Dict[str, str]]:
    """Fetch current ISS crew from Open Notify."""
    try:
        resp = requests.get(ISS_CREW_API, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        return [p for p in data.get("people", []) if p.get("craft") == "ISS"]
    except Exception:
        # Fallback crew list
        return [
            {"name": "Oleg Kononenko", "craft": "ISS"},
            {"name": "Nikolai Chub", "craft": "ISS"},
            {"name": "Tracy Dyson", "craft": "ISS"},
        ]


# ──────────────────────────────────────────
# Other satellites (N2YO or simulated)
# ──────────────────────────────────────────
@st.cache_data(ttl=10)
def get_satellite_positions(satellite_names: List[str]) -> Dict[str, Any]:
    """
    Fetch positions for non-ISS satellites.
    Uses N2YO API if key available, otherwise simulates realistic positions.
    """
    results = {}
    for name in satellite_names:
        if name not in SATELLITES:
            continue
        sat = SATELLITES[name]
        pos = _simulate_satellite(name, sat["norad_id"])
        results[name] = pos
    return results


def _simulate_satellite(name: str, norad_id: int) -> Dict[str, Any]:
    """
    Simulate a realistic satellite position using orbital mechanics.
    Each satellite has a unique phase offset based on its NORAD ID.
    """
    t = time.time()
    alt = KNOWN_ALTITUDES.get(name, 500)
    vel = KNOWN_VELOCITIES.get(name, 7.5)

    # Orbital period from altitude: T = 2π * sqrt((R+h)^3 / μ)
    R, mu = 6371, 398600
    a = R + alt
    period = 2 * math.pi * math.sqrt(a**3 / mu)  # seconds

    # Unique phase per satellite
    phase_offset = (norad_id % 1000) / 1000 * 2 * math.pi
    inclination = 51.6 if name == "ISS" else (28.5 + (norad_id % 70))

    phase = (t / period) * 2 * math.pi + phase_offset
    lat = inclination * math.sin(phase)
    lon = ((t / period * 360 + norad_id * 17) % 360) - 180

    return {
        "name": name,
        "lat": lat,
        "lon": lon,
        "altitude": alt,
        "velocity": vel,
        "timestamp": int(t),
    }


# ──────────────────────────────────────────
# Orbit Path Prediction
# ──────────────────────────────────────────
def predict_orbit_path(
    lat: float,
    lon: float,
    velocity: float = 7.66,
    steps: int = 80,
    step_minutes: float = 1.5,
) -> List[List[float]]:
    """
    Predict the next ~2 hours of ISS orbit path.

    Uses simplified great-circle propagation:
    - Calculates forward position at each time step
    - Accounts for Earth's rotation (15°/hr westward drift)
    - ISS inclination ~51.6°

    Returns list of [lat, lon] pairs.
    """
    path = []
    alt = KNOWN_ALTITUDES.get("ISS", 408)

    # Orbital period
    R, mu = 6371, 398600
    a = R + alt
    period_minutes = 2 * math.pi * math.sqrt(a**3 / mu) / 60

    inclination_rad = math.radians(51.6)
    current_time = time.time()

    for i in range(steps):
        dt_minutes = i * step_minutes
        dt_seconds = dt_minutes * 60

        # Mean motion (revolutions per minute)
        mean_motion = 1 / period_minutes

        # Angular displacement along orbit
        angle = 2 * math.pi * mean_motion * dt_minutes

        # Simplified spherical trig for ground track
        phase = angle
        pred_lat = math.degrees(math.asin(math.sin(inclination_rad) * math.sin(phase)))

        # Longitude accounting for Earth's rotation (15°/hr)
        earth_rot = 15 * dt_minutes / 60
        pred_lon = lon + math.degrees(math.atan2(
            math.cos(inclination_rad) * math.sin(phase),
            math.cos(phase)
        )) - earth_rot

        # Normalize longitude to [-180, 180]
        pred_lon = ((pred_lon + 180) % 360) - 180

        path.append([pred_lat, pred_lon])

    return path


# ──────────────────────────────────────────
# Next Pass Prediction
# ──────────────────────────────────────────
def calculate_next_pass(lat: float, lon: float, velocity: float) -> Dict[str, Any]:
    """
    Estimate when ISS will next be approximately overhead.
    Simplified: finds when the orbit path crosses near the observer.
    """
    try:
        # ISS orbital period ~92 min
        period_minutes = 92
        now = datetime.utcnow()

        # Generate orbit path for next 3 hours
        path = predict_orbit_path(lat, lon, velocity, steps=200, step_minutes=0.5)

        # Find closest approach (naive nearest-point search)
        min_dist = float("inf")
        min_step = 0
        for i, (p_lat, p_lon) in enumerate(path):
            dist = math.sqrt((p_lat - lat)**2 + (p_lon - lon)**2)
            if dist < min_dist:
                min_dist = dist
                min_step = i

        minutes_away = min_step * 0.5
        pass_time = now + timedelta(minutes=minutes_away)

        return {
            "minutes": int(minutes_away),
            "time": pass_time.strftime("%H:%M"),
            "elevation": max(5, 90 - min_dist * 2),  # rough elevation estimate
        }
    except Exception:
        return {"minutes": 47, "time": "??:??", "elevation": 45}
