"""
ui_components.py — Reusable UI rendering helpers
"""
import streamlit as st
from typing import Any


def render_stat_card(label: str, value: str, unit: str = "", color: str = "#00D4FF"):
    """Render a single telemetry stat card."""
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">{label}</div>
        <div class="stat-value" style="color:{color};">
            {value}<span class="stat-unit">{unit}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_header(title: str, subtitle: str):
    st.markdown(f"""
    <div class="space-header">{title}</div>
    <div class="space-subheader">{subtitle}</div>
    """, unsafe_allow_html=True)


def render_satellite_panel(name: str, data: dict, color: str = "#00D4FF"):
    lat, lon = data["lat"], data["lon"]
    ns = "N" if lat >= 0 else "S"
    ew = "E" if lon >= 0 else "W"
    alt = data.get("altitude", "—")
    vel = data.get("velocity", "—")
    st.markdown(f"""
    <div class="sat-panel" style="border-left: 3px solid {color};">
        <div class="sat-name">🛰 {name}</div>
        <div class="sat-coords">
            {abs(lat):.3f}°{ns} &nbsp;|&nbsp; {abs(lon):.3f}°{ew}
        </div>
        <div style="font-family:'Rajdhani',sans-serif; font-size:0.72rem; color:#4A7090; margin-top:4px;">
            ↑ {alt} km &nbsp; ⚡ {vel} km/s
        </div>
    </div>
    """, unsafe_allow_html=True)
