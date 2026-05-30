"""
India Traffic Accident Dashboard — Glassmorphism Edition
=========================================================
• Glassmorphism UI with animated gradient background
• FY 2025-26 India-specific data (2000 rows)
• Fully interactive sidebar filters (Quarter, State, Severity, Weather, Road, Hour)
• 15 visualisations across 4 tabs + bonus Vehicle-type donut
• India map with map-style switcher
Run:  streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import random
from datetime import datetime, timedelta

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="🇮🇳 India Accident Dashboard",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# COLOUR PALETTE  (glassmorphism: vivid accents over dark transparent surfaces)
# ─────────────────────────────────────────────────────────────────────────────
G = {
    "glass":        "rgba(255,255,255,0.10)",
    "glass_border": "rgba(255,255,255,0.22)",
    "plot_bg":      "rgba(255,255,255,0.04)",
    "saffron":      "#FF9933",
    "white":        "#FFFFFF",
    "green":        "#00C853",
    "a1": "#FF6B6B",
    "a2": "#FFA94D",
    "a3": "#74C0FC",
    "a4": "#63E6BE",
    "a5": "#B197FC",
    "a6": "#F783AC",
    "a7": "#FFE066",
    "text":    "#F0F4FF",
    "subtext": "rgba(220,230,255,0.65)",
    "muted":   "rgba(180,200,240,0.45)",
    "grid":    "rgba(255,255,255,0.08)",
}

SEVERITY_COLORS = {"Mild": G["a4"], "Severe": G["a2"], "Fatal": G["a1"]}
WEATHER_COLORS  = {
    "Clear": G["a3"], "Rain": G["a5"], "Fog": G["muted"],
    "Heatwave": G["a2"], "Dust Storm": G["a7"],
}

# ─────────────────────────────────────────────────────────────────────────────
# PLOTLY GLASS THEME
# ─────────────────────────────────────────────────────────────────────────────
def apply_glass_theme(fig, title="", height=420):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.04)",
        font=dict(color=G["text"], family="Inter, Segoe UI, sans-serif", size=12),
        title=dict(
            text=f"<b>{title}</b>",
            font=dict(color=G["white"], size=14),
            x=0.01,
        ),
        height=height,
        xaxis=dict(
            gridcolor=G["grid"], linecolor=G["grid"],
            zerolinecolor=G["grid"],
            tickfont=dict(color=G["subtext"]),
            title_font=dict(color=G["subtext"]),
        ),
        yaxis=dict(
            gridcolor=G["grid"], linecolor=G["grid"],
            zerolinecolor=G["grid"],
            tickfont=dict(color=G["subtext"]),
            title_font=dict(color=G["subtext"]),
        ),
        legend=dict(
            bgcolor="rgba(255,255,255,0.08)",
            bordercolor=G["glass_border"],
            borderwidth=1,
            font=dict(color=G["text"]),
        ),
        margin=dict(t=55, l=55, r=25, b=55),
        hoverlabel=dict(
            bgcolor="rgba(20,30,80,0.92)",
            font_color=G["white"],
            bordercolor=G["glass_border"],
            font_size=12,
        ),
    )
    return fig

def show(fig):
    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": False})

# ─────────────────────────────────────────────────────────────────────────────
# DATA — FY 2025-26 India (2000 rows)
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_data
def generate_india_data(n: int = 2000, seed: int = 2025) -> pd.DataFrame:
    """
    2000-row India accident dataset for FY April 2025 – March 2026.
    25 real Indian highways/roads with actual lat/lon coordinates.
    """
    rng = np.random.default_rng(seed)
    random.seed(seed)

    start      = datetime(2025, 4, 1)
    end        = datetime(2026, 3, 31)
    total_days = (end - start).days + 1
    dates = sorted([start + timedelta(days=int(d))
                    for d in rng.integers(0, total_days, n)])

    # Indian peak hours: heavy evening traffic
    hour_weights = np.array([
        0.4, 0.2, 0.2, 0.2, 0.3, 0.6,
        1.2, 2.8, 5.5, 5.8, 3.5, 3.8,
        4.5, 4.0, 3.5, 3.8, 4.5, 6.8,
        8.0, 7.5, 5.5, 4.0, 3.0, 1.5,
    ], dtype=float)
    hour_weights /= hour_weights.sum()
    hours = rng.choice(np.arange(24), size=n, p=hour_weights)

    weathers      = ["Clear", "Rain", "Fog", "Heatwave", "Dust Storm"]
    weather_w     = [0.38, 0.32, 0.14, 0.11, 0.05]
    severities    = ["Mild", "Severe", "Fatal"]
    severity_w    = [0.52, 0.34, 0.14]
    road_surfaces = ["Dry", "Wet", "Potholed", "Under Construction", "Waterlogged"]
    road_surf_w   = [0.40, 0.30, 0.18, 0.08, 0.04]
    road_types    = ["National Highway", "State Highway", "Urban Road",
                     "Rural Road", "Expressway"]
    road_type_w   = [0.32, 0.26, 0.20, 0.14, 0.08]
    age_groups    = ["18-25", "26-35", "36-45", "46-55", "56-65", "65+"]
    age_w         = [0.23, 0.31, 0.23, 0.13, 0.07, 0.03]
    genders       = ["Male", "Female", "Other"]
    gender_w      = [0.76, 0.22, 0.02]
    vehicles      = ["Two-Wheeler", "Car/SUV", "Truck/Bus",
                     "Auto-Rickshaw", "Cycle", "Pedestrian"]
    vehicle_w     = [0.38, 0.28, 0.16, 0.10, 0.05, 0.03]

    india_locations = [
        ("NH-48 Delhi-Gurugram Expressway",   "Delhi",         28.48, 77.06),
        ("Outer Ring Road, Bengaluru",         "Karnataka",     12.97, 77.64),
        ("Eastern Express Highway, Mumbai",    "Maharashtra",   19.08, 72.88),
        ("Anna Salai, Chennai",                "Tamil Nadu",    13.05, 80.25),
        ("VIP Road, Kolkata",                  "West Bengal",   22.57, 88.43),
        ("Sardar Patel Ring Road, Ahmedabad",  "Gujarat",       23.03, 72.58),
        ("NH-44 Hyderabad Bypass",             "Telangana",     17.38, 78.49),
        ("Chandigarh-Ambala Highway",          "Punjab",        30.73, 76.78),
        ("Pune-Mumbai Expressway",             "Maharashtra",   18.51, 73.87),
        ("AIIMS Flyover, New Delhi",           "Delhi",         28.56, 77.20),
        ("Rajpath Marg, Jaipur",               "Rajasthan",     26.91, 75.79),
        ("Gomti Nagar Flyover, Lucknow",       "Uttar Pradesh", 26.85, 80.99),
        ("Bhubaneswar-Cuttack Road",           "Odisha",        20.29, 85.82),
        ("Aundh Road, Pune",                   "Maharashtra",   18.56, 73.81),
        ("SH-1 Guwahati Bypass",              "Assam",         26.14, 91.74),
        ("Necklace Road, Hyderabad",           "Telangana",     17.41, 78.47),
        ("MG Road, Gurugram",                  "Haryana",       28.47, 77.03),
        ("NH-19 Patna-Gaya Highway",           "Bihar",         25.59, 85.13),
        ("Kochi Bypass NH-66",                 "Kerala",         9.93, 76.27),
        ("Indore-Bhopal Highway NH-46",        "MP",            22.71, 75.85),
        ("Varanasi Ring Road",                 "Uttar Pradesh", 25.32, 82.97),
        ("NH-27 Nagpur-Hyderabad",             "Maharashtra",   21.15, 79.08),
        ("Mysuru-Bengaluru Expressway",        "Karnataka",     12.30, 76.65),
        ("Surat-Bharuch National Highway",     "Gujarat",       21.17, 72.83),
        ("Dehradun-Haridwar Highway",          "Uttarakhand",   29.95, 78.16),
    ]

    loc_names  = [l[0] for l in india_locations]
    loc_states = {l[0]: l[1] for l in india_locations}
    loc_lats   = {l[0]: l[2] for l in india_locations}
    loc_lons   = {l[0]: l[3] for l in india_locations}
    chosen_locs = rng.choice(loc_names, n)

    lats = np.array([loc_lats[l] for l in chosen_locs]) + rng.normal(0, 0.06, n)
    lons = np.array([loc_lons[l] for l in chosen_locs]) + rng.normal(0, 0.06, n)

    df = pd.DataFrame({
        "Date":         dates,
        "Hour":         hours,
        "Weather":      rng.choice(weathers, n, p=weather_w),
        "Severity":     rng.choice(severities, n, p=severity_w),
        "Road_Surface": rng.choice(road_surfaces, n, p=road_surf_w),
        "Location":     chosen_locs,
        "State":        [loc_states[l] for l in chosen_locs],
        "Area_Type":    rng.choice(["Urban","Rural"], n, p=[0.63, 0.37]),
        "Road_Type":    rng.choice(road_types, n, p=road_type_w),
        "Latitude":     lats,
        "Longitude":    lons,
        "Age_Group":    rng.choice(age_groups, n, p=age_w),
        "Gender":       rng.choice(genders, n, p=gender_w),
        "Vehicle_Type": rng.choice(vehicles, n, p=vehicle_w),
    })

    df["Day_of_Week"] = df["Date"].dt.day_name()
    df["Month"]       = df["Date"].dt.strftime("%b")
    df["Month_Num"]   = df["Date"].dt.month
    df["Quarter"]     = df["Date"].dt.to_period("Q").astype(str)
    df["Is_Weekend"]  = df["Day_of_Week"].isin(["Saturday", "Sunday"])
    df["Year"]        = df["Date"].dt.year
    return df

# ─────────────────────────────────────────────────────────────────────────────
# GLASSMORPHISM CSS
# ─────────────────────────────────────────────────────────────────────────────
def inject_glass_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    /* Animated dark mesh background */
    html, body,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: linear-gradient(135deg,
            #080818 0%, #0c1b3a 25%,
            #18092c 50%, #071a0b 75%,
            #191908 100%) !important;
        background-attachment: fixed !important;
        font-family: 'Inter', sans-serif;
        color: #F0F4FF;
    }
    /* Soft glow orbs */
    [data-testid="stAppViewContainer"]::before {
        content: '';
        position: fixed;
        inset: 0;
        background:
            radial-gradient(ellipse at 15% 15%, rgba(255,153,51,0.13) 0%, transparent 50%),
            radial-gradient(ellipse at 85% 80%, rgba(30,80,200,0.16) 0%, transparent 50%),
            radial-gradient(ellipse at 55% 5%,  rgba(0,200,80,0.09)  0%, transparent 40%),
            radial-gradient(ellipse at 90% 20%, rgba(180,80,220,0.07) 0%, transparent 35%);
        pointer-events: none;
        z-index: 0;
    }
    .block-container { padding-top: 1.2rem !important; position: relative; z-index: 1; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: rgba(8,12,35,0.80) !important;
        backdrop-filter: blur(24px) !important;
        border-right: 1px solid rgba(255,255,255,0.10) !important;
    }
    [data-testid="stSidebar"] * { color: #DDE8FF !important; }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 { color: #FF9933 !important; }

    /* Hero */
    .hero-glass {
        background: rgba(255,255,255,0.07);
        backdrop-filter: blur(28px);
        -webkit-backdrop-filter: blur(28px);
        border: 1px solid rgba(255,255,255,0.16);
        border-radius: 24px;
        padding: 30px 40px;
        margin-bottom: 22px;
        box-shadow: 0 8px 48px rgba(0,0,0,0.45),
                    inset 0 1px 0 rgba(255,255,255,0.14);
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .hero-glass h1 {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2rem;
        font-weight: 700;
        color: #fff;
        margin: 0 0 7px 0;
        text-shadow: 0 2px 16px rgba(0,0,0,0.5);
    }
    .hero-glass p { color: rgba(215,230,255,0.65); font-size: 0.9rem; margin: 0; }
    .flag-strip { display:flex; height:5px; border-radius:3px; overflow:hidden;
                  margin-top:14px; width:150px; }
    .flag-strip div { flex:1; }

    /* KPI cards */
    .kpi-glass {
        background: rgba(255,255,255,0.07);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.14);
        border-radius: 18px;
        padding: 18px 20px;
        box-shadow: 0 4px 24px rgba(0,0,0,0.35),
                    inset 0 1px 0 rgba(255,255,255,0.10);
        transition: transform 0.25s, box-shadow 0.25s;
    }
    .kpi-glass:hover { transform: translateY(-3px); box-shadow: 0 10px 36px rgba(0,0,0,0.5); }
    .kpi-label {
        font-size: 0.65rem; font-weight: 600;
        color: rgba(190,210,255,0.55);
        letter-spacing: 1.4px; text-transform: uppercase; margin-bottom: 8px;
    }
    .kpi-value {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.85rem; font-weight: 700; line-height: 1; margin-bottom: 5px;
    }
    .kpi-delta { font-size: 0.72rem; color: rgba(170,195,240,0.50); }

    /* Section headings */
    .glass-head {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.0rem; font-weight: 600;
        color: rgba(225,235,255,0.88);
        margin: 10px 0 14px 0;
        display: flex; align-items: center; gap: 10px;
    }
    .glass-head::after {
        content: ''; flex: 1; height: 1px;
        background: linear-gradient(90deg, rgba(255,255,255,0.16), transparent);
    }

    /* Chart glass wrapper */
    .chart-glass {
        background: rgba(255,255,255,0.05);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255,255,255,0.10);
        border-radius: 18px;
        padding: 6px 6px 2px 6px;
        box-shadow: 0 4px 24px rgba(0,0,0,0.28),
                    inset 0 1px 0 rgba(255,255,255,0.08);
        margin-bottom: 14px;
    }

    /* Tabs */
    .stTabs [role="tablist"] {
        gap: 6px; border-bottom: 1px solid rgba(255,255,255,0.10);
    }
    .stTabs [role="tab"] {
        background: rgba(255,255,255,0.05);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.10);
        border-bottom: none; border-radius: 10px 10px 0 0;
        color: rgba(195,215,255,0.60);
        padding: 9px 22px; font-size: 0.82rem; font-weight: 500;
        transition: all 0.2s;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(255,153,51,0.22) !important;
        border-color: rgba(255,153,51,0.42) !important;
        color: #FF9933 !important; font-weight: 700 !important;
    }

    /* Divider */
    .glass-divider {
        height: 1px; border: none;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.14), transparent);
        margin: 20px 0;
    }

    /* Plotly radius */
    [data-testid="stPlotlyChart"] > div { border-radius: 12px; overflow: hidden; }

    /* Footer */
    .glass-footer {
        text-align: center; color: rgba(170,195,240,0.40);
        font-size: 0.72rem; padding: 20px 0 10px;
        margin-top: 30px;
        border-top: 1px solid rgba(255,255,255,0.08);
    }

    #MainMenu, footer { visibility: hidden; }
    </style>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR FILTERS
# ─────────────────────────────────────────────────────────────────────────────
def render_sidebar(df: pd.DataFrame):
    st.sidebar.markdown("""
    <div style="text-align:center; padding:10px 0 18px;">
      <div style="font-size:2rem">🚦</div>
      <div style="font-family:'Space Grotesk',sans-serif; font-size:1.05rem;
                  font-weight:700; color:#FF9933; margin-top:4px;">
        Dashboard Filters
      </div>
      <div style="font-size:0.70rem; color:rgba(180,200,240,0.45); margin-top:2px;">
        FY 2025–26 · India · 2,000 records
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.sidebar.markdown("---")

    quarters  = sorted(df["Quarter"].unique())
    states    = sorted(df["State"].unique())
    weathers  = sorted(df["Weather"].unique())
    roads     = sorted(df["Road_Type"].unique())

    sel_q   = st.sidebar.multiselect("📅 Quarter",   quarters, default=quarters)
    sel_st  = st.sidebar.multiselect("📍 State",     states,   default=states)
    sel_sev = st.sidebar.multiselect("⚠️ Severity",  ["Mild","Severe","Fatal"],
                                      default=["Mild","Severe","Fatal"])
    sel_wx  = st.sidebar.multiselect("🌦 Weather",   weathers, default=weathers)
    sel_rd  = st.sidebar.multiselect("🛣 Road Type", roads,    default=roads)
    sel_hr  = st.sidebar.slider("🕐 Hour Range", 0, 23, (0, 23))

    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    <div style="font-size:0.68rem; color:rgba(170,195,240,0.38); text-align:center;">
      All 15 charts update live with every filter change
    </div>""", unsafe_allow_html=True)

    mask = (
        df["Quarter"].isin(sel_q) &
        df["State"].isin(sel_st) &
        df["Severity"].isin(sel_sev) &
        df["Weather"].isin(sel_wx) &
        df["Road_Type"].isin(sel_rd) &
        df["Hour"].between(sel_hr[0], sel_hr[1])
    )
    return df[mask].copy()

# ─────────────────────────────────────────────────────────────────────────────
# HERO
# ─────────────────────────────────────────────────────────────────────────────
def render_hero(total_raw, total_filtered):
    pct = total_filtered / max(total_raw, 1) * 100
    st.markdown(f"""
    <div class="hero-glass">
      <div>
        <h1>🚦 India Road Accident Dashboard</h1>
        <p>Comprehensive traffic accident analysis · Financial Year 2025–26 · 25 Indian states &amp; UTs</p>
        <div class="flag-strip">
          <div style="background:#FF9933;"></div>
          <div style="background:#FFFFFF;"></div>
          <div style="background:#138808;"></div>
        </div>
      </div>
      <div style="text-align:right;">
        <div style="font-size:3.8rem; filter:drop-shadow(0 4px 12px rgba(0,0,0,0.4));">🇮🇳</div>
        <div style="font-size:0.77rem; color:rgba(210,230,255,0.50); margin-top:6px;">
          Showing <b style="color:#FF9933">{total_filtered:,}</b> of {total_raw:,} records ({pct:.0f}%)
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# KPI STRIP (6 cards, all live)
# ─────────────────────────────────────────────────────────────────────────────
def render_kpis(df):
    if len(df) == 0:
        st.warning("⚠️ No records match current filters — please broaden your selection.")
        return
    total    = len(df)
    fatal    = (df["Severity"] == "Fatal").sum()
    fpct     = fatal / total * 100
    peak_hr  = int(df["Hour"].mode()[0])
    top_st   = df["State"].value_counts().idxmax()
    nh_pct   = (df["Road_Type"] == "National Highway").sum() / total * 100
    two_wh   = (df["Vehicle_Type"] == "Two-Wheeler").sum() / total * 100

    cards = [
        ("Total Accidents",  f"{total:,}",       "Filtered records",          G["a3"],  G["a3"]),
        ("Fatal Accidents",  f"{fatal:,}",        f"{fpct:.1f}% of total",     G["a1"],  G["a1"]),
        ("Peak Hour",        f"{peak_hr:02d}:00", "Highest risk hour",         G["saffron"], G["saffron"]),
        ("Worst State",      top_st,              "Most accidents",             G["a5"],  G["a5"]),
        ("NH Share",         f"{nh_pct:.0f}%",    "National Highways",          G["a4"],  G["a4"]),
        ("2-Wheeler %",      f"{two_wh:.0f}%",    "Most vulnerable vehicle",    G["a6"],  G["a6"]),
    ]
    cols = st.columns(6)
    for col, (label, value, delta, color, bar) in zip(cols, cards):
        with col:
            st.markdown(f"""
            <div class="kpi-glass" style="border-top:3px solid {bar};">
              <div class="kpi-label">{label}</div>
              <div class="kpi-value" style="color:{color}">{value}</div>
              <div class="kpi-delta">{delta}</div>
            </div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# TAB 1 — TEMPORAL
# ─────────────────────────────────────────────────────────────────────────────
def tab_temporal(df):
    if len(df) == 0:
        st.info("No data for current filters.")
        return
    st.markdown('<div class="glass-head">⏱ Temporal Patterns</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1.3, 1, 0.9])

    with c1:
        hourly = df.groupby("Hour").size().reset_index(name="Accidents")
        fig = px.line(hourly, x="Hour", y="Accidents", markers=True,
                      color_discrete_sequence=[G["a3"]])
        fig.update_traces(line_width=3,
                          marker=dict(size=8, color=G["saffron"],
                                      line=dict(width=2, color="rgba(0,0,0,0.4)")),
                          fill="tozeroy", fillcolor="rgba(116,192,252,0.10)")
        fig.update_xaxes(tickmode="linear", tick0=0, dtick=2, title="Hour")
        apply_glass_theme(fig, "① Accidents by Hour of Day")
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        day_order = ["Monday","Tuesday","Wednesday","Thursday",
                     "Friday","Saturday","Sunday"]
        dow = df.groupby("Day_of_Week").size().reindex(day_order).reset_index(name="Acc")
        bar_colors = [G["a6"] if d in ["Saturday","Sunday"] else G["a3"]
                      for d in dow["Day_of_Week"]]
        fig = go.Figure(go.Bar(
            x=dow["Day_of_Week"], y=dow["Acc"],
            marker_color=bar_colors, marker_line_width=0,
            text=dow["Acc"], textposition="outside",
            textfont=dict(color=G["subtext"], size=10),
        ))
        fig.update_xaxes(tickangle=-35, title="")
        fig.update_yaxes(title="Accidents")
        apply_glass_theme(fig, "② Accidents by Day of Week")
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    with c3:
        wk = df["Is_Weekend"].value_counts().reset_index()
        wk.columns = ["Type","Count"]
        wk["Type"] = wk["Type"].map({True:"Weekend", False:"Weekday"})
        fig = px.pie(wk, names="Type", values="Count", hole=0.62,
                     color="Type",
                     color_discrete_map={"Weekend": G["a6"], "Weekday": G["a3"]})
        fig.update_traces(textposition="outside", textinfo="percent+label",
                          pull=[0.05, 0],
                          marker=dict(line=dict(color="rgba(0,0,0,0.3)", width=2)),
                          textfont=dict(color=G["text"]))
        apply_glass_theme(fig, "⑤ Weekend vs Weekday")
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<hr class="glass-divider">', unsafe_allow_html=True)
    c4, c5 = st.columns([1.6, 1])

    with c4:
        pivot = (df.groupby(["Day_of_Week","Hour"]).size()
                   .unstack(fill_value=0)
                   .reindex(["Monday","Tuesday","Wednesday","Thursday",
                              "Friday","Saturday","Sunday"]))
        fig = go.Figure(go.Heatmap(
            z=pivot.values,
            x=[f"{h:02d}:00" for h in pivot.columns],
            y=pivot.index.tolist(),
            colorscale=[
                [0.0, "rgba(10,20,60,0.8)"],
                [0.35,"rgba(50,80,180,0.85)"],
                [0.65,"rgba(116,192,252,0.90)"],
                [1.0, "rgba(255,153,51,1.0)"],
            ],
            showscale=True,
            hovertemplate="<b>%{y}  %{x}</b><br>Accidents: %{z}<extra></extra>",
            colorbar=dict(tickfont=dict(color=G["subtext"]),
                          title=dict(text="Count", font=dict(color=G["subtext"])),
                          bgcolor="rgba(255,255,255,0.05)",
                          bordercolor=G["glass_border"]),
        ))
        fig.update_xaxes(tickangle=-45, title="Hour of Day")
        apply_glass_theme(fig, "③ Accident Heatmap: Day × Hour", height=360)
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    with c5:
        # FY month order: Apr → Mar
        month_order = ["Apr","May","Jun","Jul","Aug","Sep",
                       "Oct","Nov","Dec","Jan","Feb","Mar"]
        monthly = (df.groupby(["Month_Num","Month"]).size()
                     .reset_index(name="Accidents").sort_values("Month_Num"))
        fig = px.area(monthly, x="Month", y="Accidents",
                      color_discrete_sequence=[G["saffron"]])
        fig.update_traces(line_color=G["saffron"], line_width=2.8,
                          fillcolor="rgba(255,153,51,0.12)")
        fig.update_xaxes(categoryorder="array", categoryarray=month_order, title="Month")
        apply_glass_theme(fig, "④ Monthly Trend — FY 2025-26", height=360)
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# TAB 2 — ENVIRONMENTAL
# ─────────────────────────────────────────────────────────────────────────────
def tab_environmental(df):
    if len(df) == 0:
        st.info("No data for current filters.")
        return
    st.markdown('<div class="glass-head">🌦 Environmental Conditions</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)

    with c1:
        wdf = df["Weather"].value_counts().reset_index()
        wdf.columns = ["Weather","Count"]
        fig = px.bar(wdf, x="Weather", y="Count", color="Weather",
                     color_discrete_map=WEATHER_COLORS, text="Count")
        fig.update_traces(textposition="outside", marker_line_width=0,
                          textfont=dict(color=G["subtext"]))
        apply_glass_theme(fig, "⑥ Accidents by Weather Condition")
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        ws = df.groupby(["Weather","Severity"]).size().reset_index(name="Count")
        tot = ws.groupby("Weather")["Count"].transform("sum")
        ws["Pct"] = ws["Count"] / tot * 100
        fig = px.bar(ws, x="Weather", y="Pct", color="Severity",
                     color_discrete_map=SEVERITY_COLORS,
                     text=ws["Pct"].map(lambda v: f"{v:.0f}%"), barmode="stack")
        fig.update_traces(textposition="inside", textfont_size=10, marker_line_width=0)
        fig.update_xaxes(title="Weather Condition")
        fig.update_yaxes(title="%", range=[0,105])
        apply_glass_theme(fig, "⑦ Weather vs Severity (100% Stacked)")
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<hr class="glass-divider">', unsafe_allow_html=True)
    c3, c4 = st.columns([1, 1.5])

    with c3:
        rs = df["Road_Surface"].value_counts().reset_index()
        rs.columns = ["Road_Surface","Count"]
        fig = px.treemap(rs, path=["Road_Surface"], values="Count",
                         color="Count",
                         color_continuous_scale=[
                             "rgba(10,20,60,0.9)",
                             "rgba(116,192,252,0.9)",
                             "rgba(255,153,51,0.95)",
                         ])
        fig.update_traces(textfont=dict(color="white", size=13),
                          hovertemplate="<b>%{label}</b><br>Accidents: %{value}<extra></extra>")
        fig.update_coloraxes(showscale=False)
        apply_glass_theme(fig, "⑧ Accidents by Road Surface")
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    with c4:
        month_order = ["Apr","May","Jun","Jul","Aug","Sep",
                       "Oct","Nov","Dec","Jan","Feb","Mar"]
        wm = (df.groupby(["Month_Num","Month","Weather"]).size()
                .reset_index(name="Count").sort_values("Month_Num"))
        fig = px.line(wm, x="Month", y="Count", color="Weather", markers=True,
                      color_discrete_map=WEATHER_COLORS, line_shape="spline")
        fig.update_traces(line_width=2.2, marker_size=6)
        fig.update_xaxes(categoryorder="array", categoryarray=month_order, title="Month")
        apply_glass_theme(fig, "⑨ Weather Accidents by Month")
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# TAB 3 — SPATIAL / INDIA MAP
# ─────────────────────────────────────────────────────────────────────────────
def tab_spatial(df):
    if len(df) == 0:
        st.info("No data for current filters.")
        return
    st.markdown('<div class="glass-head">🗺 Spatial Distribution — India</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([1.7, 1])

    with c1:
        top10 = df["Location"].value_counts().head(10).reset_index()
        top10.columns = ["Location","Count"]
        top10 = top10.sort_values("Count")
        fig = px.bar(top10, y="Location", x="Count", orientation="h",
                     color="Count",
                     color_continuous_scale=[
                         "rgba(30,50,120,0.85)",
                         "rgba(255,153,51,0.95)",
                         "rgba(255,80,80,1.0)",
                     ],
                     text="Count")
        fig.update_traces(textposition="outside", marker_line_width=0,
                          textfont=dict(color=G["subtext"]))
        fig.update_coloraxes(showscale=False)
        apply_glass_theme(fig, "⑩ Top 10 Most Dangerous Roads", height=420)
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    c_right = c2.container()
    with c_right:
        at = df["Area_Type"].value_counts().reset_index()
        at.columns = ["Type","Count"]
        fig = px.pie(at, names="Type", values="Count", color="Type",
                     color_discrete_map={"Urban": G["a3"], "Rural": G["a4"]})
        fig.update_traces(textinfo="percent+label", pull=[0.04,0],
                          marker=dict(line=dict(color="rgba(0,0,0,0.3)", width=2)),
                          textfont=dict(color=G["text"]))
        apply_glass_theme(fig, "⑪ Urban vs Rural", height=220)
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    with c_right:
        rt_order = ["National Highway","State Highway","Urban Road",
                    "Rural Road","Expressway"]
        rt = df["Road_Type"].value_counts().reindex(rt_order).reset_index()
        rt.columns = ["Road_Type","Count"]
        fig = go.Figure(go.Funnel(
            y=rt["Road_Type"], x=rt["Count"],
            textinfo="value+percent initial",
            textfont=dict(color=G["text"]),
            marker=dict(color=[G["a1"],G["a2"],G["a3"],G["a4"],G["a5"]],
                        line=dict(width=1, color="rgba(0,0,0,0.3)")),
        ))
        apply_glass_theme(fig, "⑬ Road Type Funnel", height=280)
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<hr class="glass-divider">', unsafe_allow_html=True)
    st.markdown('<div class="glass-head">⑫ Interactive India Accident Map</div>', unsafe_allow_html=True)

    map_opt = st.radio("Map Style", ["🌙 Dark", "🗺 Light", "🛰 Street"],
                       horizontal=True, key="map_style_radio")
    style_map = {"🌙 Dark":"carto-darkmatter",
                 "🗺 Light":"carto-positron",
                 "🛰 Street":"open-street-map"}

    sev_size = {"Mild":7,"Severe":12,"Fatal":18}
    df_map = df.copy()
    df_map["Bubble"] = df_map["Severity"].map(sev_size)

    fig = px.scatter_mapbox(
        df_map, lat="Latitude", lon="Longitude",
        color="Severity", size="Bubble", size_max=18,
        color_discrete_map=SEVERITY_COLORS,
        hover_name="Location",
        hover_data={"State":True,"Weather":True,"Road_Type":True,
                    "Vehicle_Type":True,"Hour":True,"Bubble":False},
        opacity=0.82,
        mapbox_style=style_map[map_opt],
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=G["text"], family="Inter, sans-serif"),
        title=dict(
            text="<b>India Traffic Accident Locations</b>"
                 "  <span style='font-size:11px;color:rgba(200,220,255,0.45)'>"
                 "bubble size = severity · hover for details</span>",
            font=dict(color=G["white"], size=14), x=0.01,
        ),
        height=560,
        mapbox=dict(center=dict(lat=20.5, lon=78.9), zoom=4),
        legend=dict(bgcolor="rgba(10,20,50,0.75)",
                    bordercolor=G["glass_border"], borderwidth=1,
                    font=dict(color=G["text"])),
        margin=dict(t=50, l=8, r=8, b=8),
        hoverlabel=dict(bgcolor="rgba(10,20,60,0.92)",
                        font_color=G["white"], bordercolor=G["glass_border"]),
    )
    st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
    show(fig)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="glass-head">Accidents by Indian State</div>', unsafe_allow_html=True)
    state_df = df["State"].value_counts().reset_index()
    state_df.columns = ["State","Count"]
    fig = px.bar(state_df, x="State", y="Count",
                 color="Count",
                 color_continuous_scale=[
                     "rgba(20,40,100,0.85)",
                     "rgba(116,192,252,0.90)",
                     "rgba(255,153,51,1.0)",
                 ],
                 text="Count")
    fig.update_traces(textposition="outside", marker_line_width=0,
                      textfont=dict(color=G["subtext"]))
    fig.update_coloraxes(showscale=False)
    fig.update_xaxes(title="", tickangle=-30)
    apply_glass_theme(fig, "Accidents by Indian State / UT", height=380)
    st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
    show(fig)
    st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# TAB 4 — DEMOGRAPHICS
# ─────────────────────────────────────────────────────────────────────────────
def tab_demographics(df):
    if len(df) == 0:
        st.info("No data for current filters.")
        return
    st.markdown('<div class="glass-head">👥 Driver Demographics</div>', unsafe_allow_html=True)
    age_order = ["18-25","26-35","36-45","46-55","56-65","65+"]
    c1, c2 = st.columns(2)

    with c1:
        ag = df["Age_Group"].value_counts().reindex(age_order).reset_index()
        ag.columns = ["Age_Group","Count"]
        fig = px.bar(ag, x="Age_Group", y="Count",
                     color="Count",
                     color_continuous_scale=[
                         "rgba(20,40,120,0.85)",
                         "rgba(116,192,252,0.90)",
                         "rgba(255,153,51,1.0)",
                     ],
                     text="Count")
        fig.update_traces(textposition="outside", marker_line_width=0,
                          textfont=dict(color=G["subtext"]))
        fig.update_coloraxes(showscale=False)
        fig.update_xaxes(title="Driver Age Group",
                         categoryorder="array", categoryarray=age_order)
        apply_glass_theme(fig, "⑭ Accidents by Driver Age Group")
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        agd = df.groupby(["Age_Group","Gender"]).size().reset_index(name="Count")
        fig = px.bar(agd, x="Age_Group", y="Count", color="Gender",
                     barmode="group",
                     color_discrete_map={"Male":G["a3"],"Female":G["a6"],"Other":G["a4"]},
                     text="Count")
        fig.update_traces(textposition="outside", textfont_size=9,
                          marker_line_width=0, textfont=dict(color=G["subtext"]))
        fig.update_xaxes(title="Age Group",
                         categoryorder="array", categoryarray=age_order)
        apply_glass_theme(fig, "⑮ Age Group × Gender (Clustered Bar)")
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<hr class="glass-divider">', unsafe_allow_html=True)
    st.markdown('<div class="glass-head">Severity &amp; Vehicle Breakdown</div>', unsafe_allow_html=True)
    c3, c4, c5 = st.columns(3)

    with c3:
        sev_age = df.groupby(["Age_Group","Severity"]).size().reset_index(name="Count")
        tot = sev_age.groupby("Age_Group")["Count"].transform("sum")
        sev_age["Pct"] = sev_age["Count"] / tot * 100
        fig = px.bar(sev_age, x="Age_Group", y="Pct", color="Severity",
                     barmode="stack", color_discrete_map=SEVERITY_COLORS,
                     text=sev_age["Pct"].map(lambda v: f"{v:.0f}%"))
        fig.update_traces(textposition="inside", textfont_size=9, marker_line_width=0)
        fig.update_xaxes(categoryorder="array", categoryarray=age_order,
                         title="Age Group", tickangle=-30)
        fig.update_yaxes(title="%", range=[0,105])
        apply_glass_theme(fig, "Severity by Age (100% Stacked)")
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    with c4:
        gend_sev = df.groupby(["Gender","Severity"]).size().reset_index(name="Count")
        fig = px.bar(gend_sev, x="Gender", y="Count", color="Severity",
                     barmode="group", color_discrete_map=SEVERITY_COLORS, text="Count")
        fig.update_traces(textposition="outside", textfont_size=9,
                          marker_line_width=0, textfont=dict(color=G["subtext"]))
        apply_glass_theme(fig, "Severity by Gender")
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    with c5:
        vt = df["Vehicle_Type"].value_counts().reset_index()
        vt.columns = ["Vehicle","Count"]
        fig = px.pie(vt, names="Vehicle", values="Count", hole=0.55,
                     color_discrete_sequence=[G["a1"],G["a2"],G["a3"],
                                              G["a4"],G["a5"],G["a7"]])
        fig.update_traces(textposition="outside", textinfo="percent+label",
                          pull=[0.05]+[0]*5,
                          marker=dict(line=dict(color="rgba(0,0,0,0.3)", width=1.5)),
                          textfont=dict(color=G["text"], size=10))
        apply_glass_theme(fig, "Vehicle Type Distribution")
        st.markdown('<div class="chart-glass">', unsafe_allow_html=True)
        show(fig)
        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    inject_glass_css()
    df_raw = generate_india_data(n=2000)
    df     = render_sidebar(df_raw)
    render_hero(len(df_raw), len(df))
    render_kpis(df)

    tab1, tab2, tab3, tab4 = st.tabs([
        "⏱  Temporal Analysis",
        "🌦  Environmental Factors",
        "🗺  Spatial / India Map",
        "👥  Demographics",
    ])
    with tab1: tab_temporal(df)
    with tab2: tab_environmental(df)
    with tab3: tab_spatial(df)
    with tab4: tab_demographics(df)

    st.markdown("""
    <div class="glass-footer">
      🇮🇳 &nbsp; India Road Accident Dashboard &nbsp;·&nbsp;
      FY 2025–26 &nbsp;·&nbsp; 2,000 synthetic records &nbsp;·&nbsp;
      Glassmorphism UI · Built with Streamlit + Plotly
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
