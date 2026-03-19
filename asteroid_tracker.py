"""
asteroid_tracker.py — Near Earth Object Tracker
Uses NASA NeoWs API to fetch real asteroid data
API Docs: https://api.nasa.gov/neo/rest/v1/feed
"""

import requests
import streamlit as st
from datetime import datetime, timedelta
import math

# ──────────────────────────────────────────
# NASA API Key
# ──────────────────────────────────────────
NASA_API_KEY = "g4MFgGwda22tVN118ZiV1VImuftQmhMz8uSCkhV7"
NEO_API_URL = "https://api.nasa.gov/neo/rest/v1/feed"


# ──────────────────────────────────────────
# Fetch asteroid data from NASA
# ──────────────────────────────────────────
@st.cache_data(ttl=300)  # cache 5 minutes
def get_asteroids(start_date: str, end_date: str):
    """Fetch Near Earth Objects from NASA NeoWs API."""
    try:
        params = {
            "start_date": start_date,
            "end_date": end_date,
            "api_key": NASA_API_KEY,
        }
        resp = requests.get(NEO_API_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        asteroids = []
        for date, objects in data["near_earth_objects"].items():
            for obj in objects:
                cd = obj["close_approach_data"][0] if obj["close_approach_data"] else {}
                size_min = obj["estimated_diameter"]["kilometers"]["estimated_diameter_min"]
                size_max = obj["estimated_diameter"]["kilometers"]["estimated_diameter_max"]
                size_avg = (size_min + size_max) / 2

                asteroids.append({
                    "name": obj["name"].replace("(", "").replace(")", "").strip(),
                    "id": obj["id"],
                    "date": date,
                    "hazardous": obj["is_potentially_hazardous_asteroid"],
                    "size_min_km": round(size_min, 4),
                    "size_max_km": round(size_max, 4),
                    "size_avg_km": round(size_avg, 4),
                    "size_avg_m": round(size_avg * 1000, 1),
                    "velocity_kmh": round(float(cd.get("relative_velocity", {}).get("kilometers_per_hour", 0))),
                    "velocity_kms": round(float(cd.get("relative_velocity", {}).get("kilometers_per_second", 0)), 2),
                    "miss_distance_km": round(float(cd.get("miss_distance", {}).get("kilometers", 0))),
                    "miss_distance_lunar": round(float(cd.get("miss_distance", {}).get("lunar", 0)), 2),
                    "nasa_url": obj.get("nasa_jpl_url", ""),
                })

        # Sort: hazardous first, then by miss distance
        asteroids.sort(key=lambda x: (not x["hazardous"], x["miss_distance_km"]))
        return asteroids, data.get("element_count", len(asteroids))

    except requests.exceptions.Timeout:
        st.error("⚠ NASA API timeout. Please try again.")
        return [], 0
    except requests.exceptions.ConnectionError:
        st.error("⚠ No internet connection.")
        return [], 0
    except Exception as e:
        st.error(f"NASA API error: {e}")
        return [], 0


# ──────────────────────────────────────────
# Main page render function
# ──────────────────────────────────────────
def show_asteroid_page():
    """Render the full asteroid tracker page."""

    # ── Header ──
    st.markdown("""
    <div class="space-header">☄ NEAR EARTH OBJECT TRACKER</div>
    <div class="space-subheader">NASA NeoWs API · Real Asteroid Data · Live Threat Assessment</div>
    """, unsafe_allow_html=True)

    # ── Date selector ──
    col_d1, col_d2, col_btn = st.columns([1.5, 1.5, 1])
    with col_d1:
        today = datetime.utcnow().date()
        start_date = st.date_input("Start Date", value=today, label_visibility="visible")
    with col_d2:
        end_date = st.date_input("End Date", value=today + timedelta(days=2), label_visibility="visible")
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        fetch = st.button("🔭 SCAN FOR ASTEROIDS")

    # ── Validate date range (NASA allows max 7 days) ──
    if (end_date - start_date).days > 7:
        st.warning("⚠ NASA API allows maximum 7 days range. Adjusting to 7 days.")
        end_date = start_date + timedelta(days=7)

    # ── Fetch data ──
    with st.spinner("Contacting NASA NeoWs API..."):
        asteroids, total_count = get_asteroids(
            start_date.strftime("%Y-%m-%d"),
            end_date.strftime("%Y-%m-%d")
        )

    if not asteroids:
        st.info("No asteroid data available. Check your internet connection.")
        return

    # ── Summary cards ──
    hazardous = [a for a in asteroids if a["hazardous"]]
    safe = [a for a in asteroids if not a["hazardous"]]
    closest = min(asteroids, key=lambda x: x["miss_distance_km"])
    fastest = max(asteroids, key=lambda x: x["velocity_kmh"])

    st.markdown('<div class="section-title">◈ THREAT SUMMARY</div>', unsafe_allow_html=True)
    c1, c2, c3, c4, c5 = st.columns(5)

    summary_cards = [
        (c1, "TOTAL OBJECTS", str(total_count), "", "#00D4FF"),
        (c2, "⚠ HAZARDOUS", str(len(hazardous)), "", "#FF4444"),
        (c3, "✓ SAFE", str(len(safe)), "", "#00FF88"),
        (c4, "CLOSEST APPROACH", f"{closest['miss_distance_km']:,}", "km", "#FFD700"),
        (c5, "FASTEST OBJECT", f"{fastest['velocity_kms']}", "km/s", "#FF6B35"),
    ]
    for col, label, value, unit, color in summary_cards:
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">{label}</div>
                <div class="stat-value" style="color:{color}; font-size:1.2rem;">
                    {value}<span class="stat-unit">{unit}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ── Two columns: table + size chart ──
    st.markdown('<div class="section-title">◉ ASTEROID MANIFEST</div>', unsafe_allow_html=True)
    left_col, right_col = st.columns([1.6, 1])

    with left_col:
        # Filter controls
        show_hazardous_only = st.toggle("Show hazardous only", value=False)
        filtered = hazardous if show_hazardous_only else asteroids

        for asteroid in filtered:
            color = "#FF4444" if asteroid["hazardous"] else "#00D4FF"
            badge = "⚠ HAZARDOUS" if asteroid["hazardous"] else "✓ SAFE"
            badge_color = "#FF4444" if asteroid["hazardous"] else "#00AA44"
            badge_bg = "#2A0000" if asteroid["hazardous"] else "#002A00"

            # Threat level bar (based on miss distance — closer = more red)
            max_dist = 10_000_000  # 10M km reference
            threat_pct = max(5, min(95, 100 - (asteroid["miss_distance_km"] / max_dist * 100)))
            bar_color = "#FF4444" if threat_pct > 70 else ("#FFD700" if threat_pct > 40 else "#00FF88")

            st.markdown(f"""
            <div class="sat-panel" style="border-left: 3px solid {color}; margin-bottom: 8px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div class="sat-name" style="color:{color}; font-size:0.8rem;">
                        ☄ {asteroid['name']}
                    </div>
                    <span style="
                        background:{badge_bg}; color:{badge_color};
                        border:1px solid {badge_color};
                        font-family:'Orbitron',monospace; font-size:0.55rem;
                        padding:2px 8px; border-radius:10px; letter-spacing:1px;
                    ">{badge}</span>
                </div>
                <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:8px; margin-top:8px;">
                    <div>
                        <div style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; color:#4A7090;">MISS DISTANCE</div>
                        <div style="font-family:'Orbitron',monospace; font-size:0.75rem; color:#E0EAFF;">
                            {asteroid['miss_distance_km']:,} km
                        </div>
                        <div style="font-family:'Rajdhani',sans-serif; font-size:0.62rem; color:#4A6080;">
                            {asteroid['miss_distance_lunar']} lunar dist.
                        </div>
                    </div>
                    <div>
                        <div style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; color:#4A7090;">VELOCITY</div>
                        <div style="font-family:'Orbitron',monospace; font-size:0.75rem; color:#E0EAFF;">
                            {asteroid['velocity_kms']} km/s
                        </div>
                        <div style="font-family:'Rajdhani',sans-serif; font-size:0.62rem; color:#4A6080;">
                            {asteroid['velocity_kmh']:,} km/h
                        </div>
                    </div>
                    <div>
                        <div style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; color:#4A7090;">EST. SIZE</div>
                        <div style="font-family:'Orbitron',monospace; font-size:0.75rem; color:#E0EAFF;">
                            {asteroid['size_avg_m']} m
                        </div>
                        <div style="font-family:'Rajdhani',sans-serif; font-size:0.62rem; color:#4A6080;">
                            {asteroid['size_avg_km']} km dia.
                        </div>
                    </div>
                </div>
                <div style="margin-top:8px;">
                    <div style="font-family:'Rajdhani',sans-serif; font-size:0.62rem; color:#4A7090; margin-bottom:3px;">
                        PROXIMITY THREAT LEVEL
                    </div>
                    <div style="background:#0A1628; border-radius:4px; height:4px; width:100%;">
                        <div style="background:{bar_color}; height:4px; border-radius:4px; width:{threat_pct}%;"></div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with right_col:
        st.markdown('<div class="section-title">◎ SIZE COMPARISON</div>', unsafe_allow_html=True)

        # Show top 8 by size
        top8 = sorted(asteroids, key=lambda x: x["size_avg_m"], reverse=True)[:8]

        # Reference objects for scale
        references = [
            ("🏟 Stadium", 200),
            ("🗼 Eiffel Tower", 0.33),
            ("✈ Boeing 747", 0.07),
        ]

        max_size = max(a["size_avg_m"] for a in top8) if top8 else 1

        for asteroid in top8:
            bar_w = max(3, int((asteroid["size_avg_m"] / max_size) * 100))
            color = "#FF4444" if asteroid["hazardous"] else "#378ADD"
            name_short = asteroid["name"][:20] + "…" if len(asteroid["name"]) > 20 else asteroid["name"]

            st.markdown(f"""
            <div style="margin-bottom:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:3px;">
                    <span style="font-family:'Rajdhani',sans-serif; font-size:0.72rem; color:#90B0D0;">
                        {name_short}
                    </span>
                    <span style="font-family:'Orbitron',monospace; font-size:0.65rem; color:{color};">
                        {asteroid['size_avg_m']}m
                    </span>
                </div>
                <div style="background:#0A1628; border-radius:3px; height:8px;">
                    <div style="background:{color}; height:8px; border-radius:3px; width:{bar_w}%;
                                box-shadow: 0 0 6px {color}40;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Scale reference
        st.markdown("""
        <div style="margin-top:1rem; padding:0.75rem; background:#080F1F;
                    border:1px solid #1A3060; border-radius:8px;">
            <div style="font-family:'Rajdhani',sans-serif; font-size:0.65rem;
                        color:#4A7090; letter-spacing:2px; margin-bottom:8px;">
                SCALE REFERENCE
            </div>
            <div style="font-family:'Rajdhani',sans-serif; font-size:0.72rem; color:#6080A0; line-height:2;">
                🏟 Stadium = ~200m<br>
                🗼 Eiffel Tower = ~330m<br>
                🌆 Chrysler Bldg = ~319m<br>
                ☄ Chelyabinsk meteor = ~20m
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Closest approach visual
        st.markdown('<div class="section-title">🌍 CLOSEST APPROACH</div>', unsafe_allow_html=True)
        lunar_dist = closest["miss_distance_lunar"]
        earth_moon = 384400  # km

        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">NEAREST ASTEROID TODAY</div>
            <div class="stat-value" style="font-size:0.9rem; color:#FFD700; margin:6px 0;">
                ☄ {closest['name'][:25]}
            </div>
            <div style="font-family:'Rajdhani',sans-serif; font-size:0.8rem; color:#90B0D0; line-height:1.8;">
                Distance: <b style="color:#FFD700">{closest['miss_distance_km']:,} km</b><br>
                = {closest['miss_distance_lunar']} × Moon distance<br>
                Speed: <b style="color:#FF6B35">{closest['velocity_kms']} km/s</b><br>
                Size: <b style="color:#00D4FF">{closest['size_avg_m']} meters</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── Fun fact at the bottom ──
    st.markdown('<div class="section-title">◈ DID YOU KNOW</div>', unsafe_allow_html=True)
    facts_col1, facts_col2, facts_col3 = st.columns(3)

    avg_velocity = sum(a["velocity_kms"] for a in asteroids) / len(asteroids) if asteroids else 0
    avg_size = sum(a["size_avg_m"] for a in asteroids) / len(asteroids) if asteroids else 0
    closest_lunar = min(a["miss_distance_lunar"] for a in asteroids) if asteroids else 0

    fact_cards = [
        (facts_col1, "AVG ASTEROID SPEED", f"{avg_velocity:.1f}", "km/s",
         "Faster than any human-made object ever launched"),
        (facts_col2, "AVG ASTEROID SIZE", f"{avg_size:.0f}", "meters",
         "Most are smaller than a city block"),
        (facts_col3, "CLOSEST PASS", f"{closest_lunar:.2f}", "lunar dist.",
         "The Moon is 384,400 km from Earth"),
    ]
    for col, label, value, unit, note in fact_cards:
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">{label}</div>
                <div class="stat-value" style="font-size:1.1rem;">{value}<span class="stat-unit"> {unit}</span></div>
                <div style="font-family:'Rajdhani',sans-serif; font-size:0.7rem; color:#4A6080; margin-top:6px;">
                    {note}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("""
    <div class="footer">
        Data Source: NASA NeoWs (Near Earth Object Web Service) · api.nasa.gov ·
        Refreshes every 5 minutes · All distances are close approach estimates
    </div>
    """, unsafe_allow_html=True)
