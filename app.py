"""
╔══════════════════════════════════════════╗
║   SPACE OBJECT TRACKER  🛰️              ║
║   Real-time ISS + Asteroid Tracker      ║
╚══════════════════════════════════════════╝
"""

import streamlit as st
import folium
from streamlit_folium import st_folium
import time
import math
from datetime import datetime
import requests

from tracker import (
    get_iss_position,
    get_satellite_positions,
    predict_orbit_path,
    calculate_next_pass,
    get_iss_crew,
    SATELLITES,
)
from asteroid_tracker import show_asteroid_page

# ──────────────────────────────────────────
# Page config
# ──────────────────────────────────────────
st.set_page_config(
    page_title="Space Object Tracker",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────
# Global CSS
# ──────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;600&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: #050A14 !important;
    color: #E0EAFF;
}
[data-testid="stSidebar"] {
    background: #080F1F !important;
    border-right: 1px solid #1A2540;
}
[data-testid="stSidebar"] * { color: #C0D0F0 !important; }

.space-header {
    font-family: 'Orbitron', monospace;
    font-size: 2.2rem;
    font-weight: 900;
    background: linear-gradient(135deg, #00D4FF, #7B61FF, #FF6B35);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-bottom: 0;
    line-height: 1.1;
}
.space-subheader {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.85rem;
    color: #4A6080;
    letter-spacing: 4px;
    text-transform: uppercase;
    margin-bottom: 1.5rem;
}
.stat-card {
    background: linear-gradient(135deg, #0A1628, #0D1F3C);
    border: 1px solid #1A3060;
    border-radius: 12px;
    padding: 1rem 1.25rem;
    position: relative;
    overflow: hidden;
}
.stat-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #00D4FF, #7B61FF);
}
.stat-label {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.7rem;
    color: #4A7090;
    letter-spacing: 2px;
    text-transform: uppercase;
}
.stat-value {
    font-family: 'Orbitron', monospace;
    font-size: 1.3rem;
    font-weight: 700;
    color: #00D4FF;
    margin-top: 4px;
}
.stat-unit { font-size: 0.65rem; color: #4A6080; margin-left: 4px; }
.sat-panel {
    background: #0A1628;
    border: 1px solid #1A3060;
    border-radius: 10px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.6rem;
}
.sat-panel:hover { border-color: #00D4FF; background: #0D1E38; }
.sat-name {
    font-family: 'Orbitron', monospace;
    font-size: 0.75rem;
    font-weight: 700;
    color: #00D4FF;
    letter-spacing: 1px;
}
.sat-coords {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.8rem;
    color: #6080A0;
    margin-top: 2px;
}
@keyframes pulse {
    0% { opacity: 1; box-shadow: 0 0 0 0 rgba(0,212,255,0.4); }
    70% { opacity: 0.8; box-shadow: 0 0 0 8px rgba(0,212,255,0); }
    100% { opacity: 1; }
}
.live-badge {
    display: inline-block;
    background: #001830;
    border: 1px solid #00D4FF;
    color: #00D4FF;
    font-family: 'Orbitron', monospace;
    font-size: 0.6rem;
    letter-spacing: 2px;
    padding: 3px 10px;
    border-radius: 20px;
    animation: pulse 2s infinite;
}
.section-title {
    font-family: 'Orbitron', monospace;
    font-size: 0.75rem;
    color: #4A7090;
    letter-spacing: 3px;
    text-transform: uppercase;
    border-bottom: 1px solid #1A3060;
    padding-bottom: 6px;
    margin: 1rem 0 0.75rem 0;
}
.crew-badge {
    background: #0A1628;
    border: 1px solid #2A4060;
    border-radius: 8px;
    padding: 6px 12px;
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.8rem;
    color: #90B0D0;
    margin: 3px 0;
}
.stButton > button {
    background: linear-gradient(135deg, #001830, #002848) !important;
    border: 1px solid #00D4FF !important;
    color: #00D4FF !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 0.7rem !important;
    letter-spacing: 2px !important;
    border-radius: 6px !important;
    width: 100% !important;
}
.stButton > button:hover {
    background: #003050 !important;
    box-shadow: 0 0 15px rgba(0,212,255,0.3) !important;
}
.stSlider > div > div > div { background: #00D4FF !important; }
.footer {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.7rem;
    color: #2A4060;
    text-align: center;
    margin-top: 2rem;
    letter-spacing: 1px;
}
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────
# Session state
# ──────────────────────────────────────────
if "page" not in st.session_state:
    st.session_state.page = "iss"
if "auto_refresh" not in st.session_state:
    st.session_state.auto_refresh = True
if "refresh_interval" not in st.session_state:
    st.session_state.refresh_interval = 5
if "show_orbit" not in st.session_state:
    st.session_state.show_orbit = True
if "selected_satellites" not in st.session_state:
    st.session_state.selected_satellites = ["ISS", "Hubble Space Telescope"]
if "track_count" not in st.session_state:
    st.session_state.track_count = 0


# ──────────────────────────────────────────
# SIDEBAR
# ──────────────────────────────────────────
with st.sidebar:
    st.markdown('<div style="font-family:\'Orbitron\',monospace; font-size:1rem; font-weight:900; color:#00D4FF; letter-spacing:3px; margin-bottom:0.75rem;">🛰 NAVIGATION</div>', unsafe_allow_html=True)

    if st.button("🌍  ISS & SATELLITE TRACKER"):
        st.session_state.page = "iss"
        st.rerun()

    if st.button("☄  ASTEROID TRACKER"):
        st.session_state.page = "asteroid"
        st.rerun()

    st.markdown("---")

    if st.session_state.page == "iss":
        st.markdown('<div style="font-family:\'Orbitron\',monospace; font-size:0.75rem; color:#4A7090; letter-spacing:2px;">⚙ ISS CONTROLS</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-title">⊕ Object Selection</div>', unsafe_allow_html=True)
        selected = st.multiselect(
            "Track objects",
            options=list(SATELLITES.keys()),
            default=["ISS", "Hubble Space Telescope"],
            label_visibility="collapsed",
        )
        if selected:
            st.session_state.selected_satellites = selected

        st.markdown('<div class="section-title">◎ Display</div>', unsafe_allow_html=True)
        st.session_state.show_orbit = st.toggle("Show Orbit Paths", value=True)
        show_predictions = st.toggle("Show Next-Pass", value=True)
        map_style = st.selectbox("Map Style", ["Dark (CartoDB)", "Satellite (ESRI)", "Terrain (Stamen)"])

        st.markdown('<div class="section-title">⟳ Refresh</div>', unsafe_allow_html=True)
        st.session_state.refresh_interval = st.slider("Update every (sec)", 3, 30, 5)
        st.session_state.auto_refresh = st.toggle("Auto-Refresh", value=True)
    else:
        show_predictions = True
        map_style = "Dark (CartoDB)"

    st.markdown("---")
    st.markdown("""
    <div style="font-family:'Rajdhani',sans-serif; font-size:0.72rem; color:#2A4060; line-height:1.8;">
    📡 Open Notify API — ISS Live<br>
    🚀 NASA NeoWs — Asteroids<br>
    🔭 Keplerian Orbit Engine<br>
    ⚡ Real-time · Auto-updating
    </div>
    """, unsafe_allow_html=True)

    st.session_state.track_count += 1
    st.markdown(f'<div style="font-family:\'Orbitron\',monospace; font-size:0.55rem; color:#1A3050; margin-top:1rem; letter-spacing:2px;">SESSION PINGS: {st.session_state.track_count}</div>', unsafe_allow_html=True)


# ──────────────────────────────────────────
# PAGE ROUTER
# ──────────────────────────────────────────
if st.session_state.page == "asteroid":
    show_asteroid_page()

else:
    # ────────────────────────────────────────
    # ISS PAGE
    # ────────────────────────────────────────

    col_title, col_badge, col_time = st.columns([3, 1, 1])
    with col_title:
        st.markdown('<div class="space-header">🛰 SPACE OBJECT TRACKER</div>', unsafe_allow_html=True)
        st.markdown('<div class="space-subheader">Real-Time Orbital Surveillance System</div>', unsafe_allow_html=True)
    with col_badge:
        st.markdown('<br><div class="live-badge">● LIVE</div>', unsafe_allow_html=True)
    with col_time:
        st.markdown(f'<br><div style="font-family:\'Rajdhani\',sans-serif; font-size:0.75rem; color:#4A6080; text-align:right;">UTC<br><b style="color:#7090A0">{datetime.utcnow().strftime("%H:%M:%S")}</b></div>', unsafe_allow_html=True)

    # Fetch
    with st.spinner(""):
        iss_data = get_iss_position()
        satellite_data = get_satellite_positions(
            [s for s in st.session_state.selected_satellites if s != "ISS"]
        )
        crew_data = get_iss_crew()

        all_objects = {}
        if "ISS" in st.session_state.selected_satellites and iss_data:
            all_objects["ISS"] = iss_data
        for sat_name, sat_info in satellite_data.items():
            all_objects[sat_name] = sat_info

        orbit_paths = {}
        if st.session_state.show_orbit and iss_data:
            orbit_paths["ISS"] = predict_orbit_path(
                iss_data["lat"], iss_data["lon"], iss_data["velocity"]
            )

    # Stat cards
    if iss_data:
        st.markdown('<div class="section-title">◈ ISS LIVE TELEMETRY</div>', unsafe_allow_html=True)
        c1, c2, c3, c4, c5 = st.columns(5)
        cards = [
            (c1, "LATITUDE", f"{iss_data['lat']:.4f}", "°"),
            (c2, "LONGITUDE", f"{iss_data['lon']:.4f}", "°"),
            (c3, "ALTITUDE", f"{iss_data['altitude']:.1f}", "km"),
            (c4, "VELOCITY", f"{iss_data['velocity']:.2f}", "km/s"),
            (c5, "CREW ABOARD", str(iss_data.get("crew_count", "N/A")), "people"),
        ]
        for col, label, value, unit in cards:
            with col:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-label">{label}</div>
                    <div class="stat-value">{value}<span class="stat-unit">{unit}</span></div>
                </div>
                """, unsafe_allow_html=True)

    # Map + info
    map_col, info_col = st.columns([2.3, 1])

    with map_col:
        st.markdown('<div class="section-title">◉ LIVE ORBITAL MAP</div>', unsafe_allow_html=True)
        tile_map = {
            "Dark (CartoDB)": ("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", "© OpenStreetMap © CartoDB"),
            "Satellite (ESRI)": ("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", "© Esri"),
            "Terrain (Stamen)": ("https://stamen-tiles.a.ssl.fastly.net/terrain/{z}/{x}/{y}.jpg", "Map tiles by Stamen Design"),
        }
        tile_url, tile_attr = tile_map[map_style]
        center_lat = iss_data["lat"] if iss_data else 0
        center_lon = iss_data["lon"] if iss_data else 0

        m = folium.Map(location=[center_lat, center_lon], zoom_start=3, tiles=tile_url, attr=tile_attr, prefer_canvas=True)

        COLORS = {
            "ISS": "#00D4FF",
            "Hubble Space Telescope": "#7B61FF",
            "NOAA-19": "#FF6B35",
            "TERRA": "#00FF88",
            "AQUA": "#FFD700",
        }

        if st.session_state.show_orbit:
            for obj_name, path in orbit_paths.items():
                color = COLORS.get(obj_name, "#FF6B35")
                if path:
                    folium.PolyLine(locations=path, color=color, weight=1.5, opacity=0.5, dash_array="6 4").add_to(m)

        for obj_name, obj_info in all_objects.items():
            color = COLORS.get(obj_name, "#FF6B35")
            lat, lon = obj_info["lat"], obj_info["lon"]
            icon_html = f'<div style="position:relative;width:40px;height:40px;display:flex;align-items:center;justify-content:center;"><div style="position:absolute;width:40px;height:40px;border-radius:50%;border:2px solid {color};opacity:0.3;"></div><div style="width:14px;height:14px;border-radius:50%;background:{color};box-shadow:0 0 12px {color};z-index:2;"></div></div>'
            popup_html = f'<div style="font-family:monospace;background:#050A14;border:1px solid {color};border-radius:8px;padding:12px;min-width:200px;color:#E0EAFF;"><div style="color:{color};font-weight:700;font-size:0.9rem;margin-bottom:8px;">🛰 {obj_name}</div><div style="font-size:0.75rem;line-height:1.8;color:#90B0D0;"><b>Latitude:</b> {lat:.4f}°<br><b>Longitude:</b> {lon:.4f}°<br><b>Altitude:</b> {obj_info.get("altitude","N/A")} km<br><b>Velocity:</b> {obj_info.get("velocity","N/A")} km/s<br><b>Updated:</b> {datetime.utcnow().strftime("%H:%M:%S")} UTC</div></div>'

            folium.Marker(location=[lat, lon], popup=folium.Popup(popup_html, max_width=250), tooltip=f"🛰 {obj_name}",
                         icon=folium.DivIcon(html=icon_html, icon_size=(40,40), icon_anchor=(20,20))).add_to(m)
            folium.Marker(location=[lat+3, lon],
                         icon=folium.DivIcon(html=f'<div style="font-family:monospace;font-size:10px;color:{color};white-space:nowrap;font-weight:700;">{obj_name}</div>',
                                            icon_size=(200,20), icon_anchor=(0,0))).add_to(m)

        st_folium(m, width="100%", height=480, returned_objects=[])

    with info_col:
        st.markdown('<div class="section-title">◈ TRACKED OBJECTS</div>', unsafe_allow_html=True)
        for obj_name, obj_info in all_objects.items():
            color = COLORS.get(obj_name, "#FF6B35")
            lat, lon = obj_info["lat"], obj_info["lon"]
            ns = "N" if lat >= 0 else "S"
            ew = "E" if lon >= 0 else "W"
            st.markdown(f"""
            <div class="sat-panel" style="border-left:3px solid {color};">
                <div class="sat-name">🛰 {obj_name}</div>
                <div class="sat-coords">{abs(lat):.3f}°{ns} | {abs(lon):.3f}°{ew}</div>
                <div style="font-family:'Rajdhani',sans-serif;font-size:0.72rem;color:#4A7090;margin-top:4px;">
                    ↑ {obj_info.get('altitude','—')} km &nbsp; ⚡ {obj_info.get('velocity','—')} km/s
                </div>
            </div>
            """, unsafe_allow_html=True)

        if crew_data:
            st.markdown('<div class="section-title">👨‍🚀 ISS CREW</div>', unsafe_allow_html=True)
            for member in crew_data:
                st.markdown(f'<div class="crew-badge">👤 <b style="color:#C0D8F0">{member["name"]}</b> <span style="color:#4A6080;font-size:0.7rem;">— {member["craft"]}</span></div>', unsafe_allow_html=True)

        if show_predictions and iss_data:
            st.markdown('<div class="section-title">🔭 NEXT PASS</div>', unsafe_allow_html=True)
            next_pass = calculate_next_pass(iss_data["lat"], iss_data["lon"], iss_data["velocity"])
            st.markdown(f"""
            <div class="stat-card" style="margin-top:0;">
                <div class="stat-label">OVERHEAD IN ~</div>
                <div class="stat-value" style="font-size:1rem;">{next_pass['minutes']} min</div>
                <div style="font-family:'Rajdhani',sans-serif;font-size:0.72rem;color:#4A6080;margin-top:6px;">Est. {next_pass['time']} UTC</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<div class="section-title">⚠ PROXIMITY ALERT</div>', unsafe_allow_html=True)
        if len(all_objects) >= 2:
            obj_list = list(all_objects.values())
            separation = math.sqrt((obj_list[0]["lat"]-obj_list[1]["lat"])**2 + (obj_list[0]["lon"]-obj_list[1]["lon"])**2)
            status = "🟢 NOMINAL" if separation > 5 else ("🟡 MONITOR" if separation > 2 else "🔴 ALERT")
            st.markdown(f"""
            <div class="stat-card" style="margin-top:0;">
                <div class="stat-label">OBJECT SEPARATION</div>
                <div class="stat-value" style="font-size:1rem;">{separation*111:,.0f} km</div>
                <div style="font-family:'Rajdhani',sans-serif;font-size:0.8rem;margin-top:6px;">Status: <b>{status}</b></div>
            </div>
            """, unsafe_allow_html=True)

    # Orbital parameters
    st.markdown('<div class="section-title">◎ ORBITAL PARAMETERS</div>', unsafe_allow_html=True)
    if iss_data:
        b1, b2, b3, b4 = st.columns(4)
        alt = iss_data["altitude"]
        vel = iss_data["velocity"]
        a = 6371 + alt
        period = 2 * math.pi * math.sqrt(a**3 / 398600) / 60
        for col, label, value, unit in [
            (b1, "ORBITAL PERIOD", f"{period:.1f}", "min"),
            (b2, "ANGULAR VELOCITY", f"{360/period:.3f}", "°/min"),
            (b3, "ORBITS TODAY", f"{int(1440/period)}", "rev"),
            (b4, "DISTANCE TRAVELED", f"{int(vel*60*24):,}", "km/day"),
        ]:
            with col:
                st.markdown(f'<div class="stat-card"><div class="stat-label">{label}</div><div class="stat-value" style="font-size:1.1rem;">{value}<span class="stat-unit">{unit}</span></div></div>', unsafe_allow_html=True)

    # Auto refresh
    if st.session_state.auto_refresh:
        st.markdown(f'<div style="text-align:center;margin-top:1rem;font-family:\'Orbitron\',monospace;font-size:0.6rem;color:#2A5070;letter-spacing:2px;">AUTO-REFRESH · NEXT UPDATE IN {st.session_state.refresh_interval}s</div>', unsafe_allow_html=True)
        time.sleep(st.session_state.refresh_interval)
        st.rerun()

    st.markdown('<div class="footer">SPACE OBJECT TRACKER v2.0 · ISS: Open Notify API · Asteroids: NASA NeoWs · Built with Python + Streamlit + Folium</div>', unsafe_allow_html=True)
