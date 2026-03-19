# 🛰 Space Object Tracker

> Real-time ISS & satellite tracking on an interactive world map — built for hackathons.

---

## 🚀 Quick Start (3 Steps)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

### 3. Open in browser
Streamlit will auto-open: **http://localhost:8501**

---

## 📁 Project Structure

```
space-tracker/
├── app.py              # Main Streamlit UI & layout
├── tracker.py          # API calls, orbital math, predictions
├── ui_components.py    # Reusable HTML/CSS components
├── requirements.txt    # Dependencies
└── README.md           # This file
```

---

## ✨ Features

| Feature | Description |
|---|---|
| 🌍 Live ISS Position | Real-time lat/lon from Open Notify API, updates every 5s |
| 🗺 Interactive Map | Dark-themed Folium map with clickable markers |
| 🌐 Orbit Path | Predicted 2-hour ground track using Keplerian mechanics |
| 👨‍🚀 ISS Crew | Live crew manifest from Open Notify |
| 🔭 Next Pass | Estimated time until ISS passes overhead |
| ⚠️ Proximity Alert | Object separation distance & status |
| 🛰 Multi-Satellite | Track Hubble, NOAA-19, TERRA, AQUA |
| 📡 Orbital Parameters | Period, angular velocity, orbits/day, km traveled |

---

## 🔧 Advanced Options

### Auto-Refresh
Use the sidebar toggle to enable/disable auto-refresh. Default: every 5 seconds.

### Map Styles
- **Dark (CartoDB)** — best for hackathon demo, clean space aesthetic
- **Satellite (ESRI)** — real satellite imagery underneath
- **Terrain (Stamen)** — topographic view

### N2YO API (Optional)
For real satellite positions (not simulated), get a free API key at https://www.n2yo.com/api/
Then replace `N2YO_API_KEY = "DEMO_KEY"` in `tracker.py` with your key.

---

## 🧠 How It Works

### Data Flow
```
Open Notify API  →  get_iss_position()  →  Streamlit UI
                                       →  Folium Map
                 →  get_iss_crew()     →  Crew Panel

Orbital Math     →  predict_orbit_path()  →  Dashed orbit line
                 →  calculate_next_pass() →  Next Pass widget
```

### Orbit Prediction Algorithm
Uses simplified Keplerian orbital mechanics:
1. Calculates orbital period from altitude: `T = 2π × √((R+h)³/μ)`
2. Propagates position forward using mean motion
3. Accounts for Earth's rotation (15°/hr westward drift)
4. Returns ground track as lat/lon pairs

---

## 🎤 Hackathon Pitch (6 lines)

> "Space Object Tracker gives you a real-time window into Earth orbit.
> We pull live ISS position data every 5 seconds and render it on an interactive world map.
> Using Keplerian orbital mechanics, we predict the next 2 hours of ground track.
> We also estimate when the ISS will next fly over your location.
> The system monitors proximity between tracked objects and flags potential alerts.
> Built entirely in Python — Streamlit, Folium, and orbital math — in under 48 hours."

---

## 🏆 Demo Highlights (tell the judges these 3 things)

1. **Live Data** — "This is the actual ISS position right now, updating every 5 seconds from NASA's Open Notify API."

2. **Orbital Prediction** — "This dashed line is our prediction of where ISS will be for the next 2 hours, calculated using Keplerian mechanics — the same math NASA uses."

3. **Multi-Object Intelligence** — "We're simultaneously tracking 5 space objects, computing object separation for proximity alerts, and showing you when ISS will next fly overhead."

---

## 📡 APIs Used

| API | URL | Auth | Data |
|---|---|---|---|
| Open Notify | `api.open-notify.org/iss-now.json` | None (free) | ISS position |
| Open Notify | `api.open-notify.org/astros.json` | None (free) | ISS crew |
| N2YO (optional) | `api.n2yo.com` | Free key | Other satellites |

---

## ⚙️ Troubleshooting

**App won't start?**
```bash
pip install --upgrade streamlit streamlit-folium folium requests
```

**Map not loading?**
- Check internet connection (map tiles need CDN access)
- Try switching map style in sidebar

**ISS position not updating?**
- Open Notify API is free and occasionally slow
- App automatically falls back to orbital simulation if API times out

**Port already in use?**
```bash
streamlit run app.py --server.port 8502
```

---

## 🌌 Tech Stack

- **Python 3.9+** — core language
- **Streamlit** — web UI framework
- **Folium** — interactive Leaflet.js maps
- **Requests** — HTTP API calls
- **Math** — orbital mechanics (no ML needed!)

---

*Made for hackathons. Demo-ready in 5 minutes. 🚀*
