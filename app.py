import datetime
import pandas as pd
import streamlit as st

from modules.argo_data import (
    OCEAN_METADATA,
    get_argo_data,
    get_all_oceans_data,
    get_ocean_comparison_summary,
    load_multi_ocean_archive,
    filter_between,
    estimate_thermocline_depth
)
from modules.preprocessing import clean_argo_data
from modules.visualization import (
    temperature_graph,
    salinity_graph,
    ts_diagram,
    argo_map,
    ocean_comparison_temp_chart,
    ocean_comparison_sal_chart,
    ocean_comparison_ts_chart,
    ocean_comparison_bar_chart,
    thermocline_gradient_chart,
    set_active_theme
)
from modules.ai_chat import get_ai_response
from modules.chatbot import get_chatbot_response

# Page configuration
st.set_page_config(
    page_title="FloatChat - Global ARGO Ocean Discovery",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Theme Presets
THEME_PRESETS = {
    "🌌 Midnight Dark (Abyss)": {
        "app_bg": "linear-gradient(180deg, #01060f 0%, #030d1a 50%, #061426 100%)",
        "sidebar_bg": "linear-gradient(180deg, #01040a 0%, #020814 60%, #040e1f 100%)",
        "card_bg": "linear-gradient(145deg, rgba(3, 14, 28, 0.95), rgba(6, 20, 38, 0.98))",
        "card_border": "rgba(0, 240, 255, 0.28)",
        "hero_bg": "linear-gradient(135deg, #010712 0%, #021324 35%, #04253f 70%, #084c72 100%)",
        "accent": "#00f0ff",
        "accent_secondary": "#38bdf8",
        "button_bg": "linear-gradient(135deg, #0284c7 0%, #00f0ff 100%)",
        "input_bg": "#041122"
    },
    "🌊 Deep Ocean Blue": {
        "app_bg": "linear-gradient(180deg, #031024 0%, #061e3d 45%, #0a2e58 100%)",
        "sidebar_bg": "linear-gradient(180deg, #020b18 0%, #04142b 55%, #071f3f 100%)",
        "card_bg": "linear-gradient(145deg, rgba(8, 27, 54, 0.92), rgba(11, 38, 72, 0.96))",
        "card_border": "rgba(56, 189, 248, 0.3)",
        "hero_bg": "linear-gradient(135deg, #011326 0%, #022b4d 30%, #005f73 70%, #0a9396 100%)",
        "accent": "#38bdf8",
        "accent_secondary": "#7dd3fc",
        "button_bg": "linear-gradient(135deg, #0284c7 0%, #0ea5e9 100%)",
        "input_bg": "#08213e"
    },
    "✨ Bioluminescent Night": {
        "app_bg": "linear-gradient(180deg, #050517 0%, #0a0b2e 45%, #10123d 100%)",
        "sidebar_bg": "linear-gradient(180deg, #03030d 0%, #06071f 60%, #090a2a 100%)",
        "card_bg": "linear-gradient(145deg, rgba(14, 15, 45, 0.92), rgba(20, 22, 60, 0.96))",
        "card_border": "rgba(168, 85, 247, 0.38)",
        "hero_bg": "linear-gradient(135deg, #04051a 0%, #150d3f 35%, #2a0845 70%, #6411ad 100%)",
        "accent": "#00f0ff",
        "accent_secondary": "#c084fc",
        "button_bg": "linear-gradient(135deg, #7c3aed 0%, #00f0ff 100%)",
        "input_bg": "#0e0f33"
    }
}

# Session state initialization
if "current_page" not in st.session_state:
    st.session_state["current_page"] = "🏠 Home"

if "active_theme" not in st.session_state:
    st.session_state["active_theme"] = "🌌 Midnight Dark (Abyss)"

if "selected_ocean_preset" not in st.session_state:
    st.session_state["selected_ocean_preset"] = "Indian Ocean"

if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = [
        {
            "role": "assistant",
            "content": "👋 **Hello! I am FloatChat AI.** Grounded with authentic observations from autonomous ARGO floats across all world oceans (Atlantic, Pacific, Indian, Southern, and Arctic). Ask me about temperature, salinity, thermoclines, depth ranges, or compare any oceans!"
        }
    ]


# Sidebar Controls: Theme Switcher & Navigation
st.sidebar.markdown("## 🧭 FloatChat Navigation")
nav_selection = st.sidebar.radio(
    "Go to page:",
    options=["🏠 Home", "📊 Visualizations", "🤖 FloatChat AI", "ℹ️ About"],
    index=["🏠 Home", "📊 Visualizations", "🤖 FloatChat AI", "ℹ️ About"].index(st.session_state["current_page"]),
    label_visibility="collapsed"
)
st.session_state["current_page"] = nav_selection

st.sidebar.markdown("### 🎨 Night Dark Theme Selector")
theme_choice = st.sidebar.selectbox(
    "Active Theme Mode:",
    options=list(THEME_PRESETS.keys()),
    index=list(THEME_PRESETS.keys()).index(st.session_state["active_theme"])
)
st.session_state["active_theme"] = theme_choice

# Sync theme with visualization module
set_active_theme(theme_choice)

# Dynamic CSS Injection based on selected theme
t_cfg = THEME_PRESETS[theme_choice]

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    /* 1. App Gradient Background */
    .stApp {{
        background: {t_cfg["app_bg"]} !important;
        color: #e2f1ff !important;
        font-family: 'Inter', sans-serif !important;
    }}
    
    /* 2. Text & Headers Overrides */
    h1, h2, h3, h4, h5, h6 {{
        color: #f0f9ff !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: -0.3px !important;
    }}
    p, span, label, div {{
        color: #d1e7f8;
    }}
    .stMarkdown {{
        color: #d1e7f8 !important;
    }}
    
    /* 3. Midnight Oceanic Sidebar */
    [data-testid="stSidebar"] {{
        background: {t_cfg["sidebar_bg"]} !important;
        border-right: 1px solid {t_cfg["card_border"]} !important;
        box-shadow: 4px 0 24px rgba(0, 0, 0, 0.6) !important;
    }}
    [data-testid="stSidebar"] * {{
        color: #d8ecf8 !important;
    }}
    
    /* 4. Ocean Hero Banner */
    .ocean-hero {{
        background: {t_cfg["hero_bg"]} !important;
        border: 1px solid {t_cfg["card_border"]} !important;
        border-radius: 20px !important;
        padding: 44px 38px !important;
        color: #ffffff !important;
        margin-bottom: 24px !important;
        box-shadow: 0 16px 40px rgba(0, 0, 0, 0.5) !important;
        position: relative;
        overflow: hidden;
    }}
    .hero-badge {{
        display: inline-block;
        background: rgba(0, 240, 255, 0.18);
        backdrop-filter: blur(10px);
        padding: 6px 16px;
        border-radius: 20px;
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        color: {t_cfg["accent"]} !important;
        margin-bottom: 14px;
        border: 1px solid {t_cfg["card_border"]};
    }}
    .hero-title {{
        font-size: 2.85rem;
        font-weight: 800;
        line-height: 1.15;
        margin-bottom: 12px;
        color: #ffffff !important;
        text-shadow: 0 2px 16px rgba(0, 240, 255, 0.35);
    }}
    .hero-subtitle {{
        font-size: 1.1rem;
        font-weight: 300;
        max-width: 760px;
        line-height: 1.6;
        color: #e0f2fe !important;
        opacity: 0.95;
        margin-bottom: 24px;
    }}

    /* 5. Ocean Cards (Glassmorphism Dark Cyan/Navy) */
    .ocean-card {{
        background: {t_cfg["card_bg"]} !important;
        border: 1px solid {t_cfg["card_border"]} !important;
        border-radius: 16px !important;
        padding: 24px 22px !important;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45) !important;
        transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease !important;
        height: 100%;
    }}
    .ocean-card:hover {{
        transform: translateY(-5px) !important;
        border-color: {t_cfg["accent"]} !important;
        box-shadow: 0 14px 36px rgba(0, 240, 255, 0.25) !important;
    }}
    .ocean-card-icon {{
        font-size: 2.3rem;
        margin-bottom: 10px;
    }}
    .ocean-card-title {{
        font-size: 1.22rem;
        font-weight: 700;
        color: {t_cfg["accent"]} !important;
        margin-bottom: 8px;
    }}
    .ocean-card-desc {{
        font-size: 0.88rem;
        color: #cbd5e1 !important;
        line-height: 1.5;
        margin-bottom: 14px;
    }}
    .ocean-pill {{
        display: inline-block;
        padding: 5px 12px;
        background: rgba(0, 240, 255, 0.12) !important;
        color: {t_cfg["accent"]} !important;
        border-radius: 10px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 6px;
        margin-top: 6px;
        border: 1px solid {t_cfg["card_border"]};
    }}

    /* 6. Custom Metric Cards */
    .custom-metric {{
        background: {t_cfg["card_bg"]} !important;
        border: 1px solid {t_cfg["card_border"]} !important;
        border-left: 5px solid {t_cfg["accent"]} !important;
        border-radius: 14px !important;
        padding: 18px 20px !important;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.45) !important;
    }}
    .metric-label {{
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        color: {t_cfg["accent_secondary"]} !important;
        letter-spacing: 0.6px;
        margin-bottom: 5px;
    }}
    .metric-value {{
        font-size: 1.65rem;
        font-weight: 800;
        color: {t_cfg["accent"]} !important;
        text-shadow: 0 0 16px rgba(0, 240, 255, 0.4) !important;
    }}

    /* 7. Streamlit Built-in Metric Cards */
    [data-testid="stMetric"] {{
        background: {t_cfg["card_bg"]} !important;
        border: 1px solid {t_cfg["card_border"]} !important;
        border-left: 4px solid {t_cfg["accent"]} !important;
        border-radius: 12px !important;
        padding: 12px 18px !important;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4) !important;
    }}
    [data-testid="stMetricLabel"] {{
        color: {t_cfg["accent_secondary"]} !important;
        font-weight: 600 !important;
    }}
    [data-testid="stMetricValue"] {{
        color: #ffffff !important;
        text-shadow: 0 0 12px rgba(0, 240, 255, 0.35) !important;
    }}

    /* 8. Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {{
        background: rgba(3, 12, 24, 0.85) !important;
        border-radius: 12px !important;
        padding: 6px !important;
        border: 1px solid {t_cfg["card_border"]} !important;
        gap: 8px !important;
    }}
    .stTabs [data-baseweb="tab"] {{
        color: #94a3b8 !important;
        border-radius: 8px !important;
        padding: 10px 18px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
    }}
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%) !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 16px rgba(2, 132, 199, 0.5) !important;
        border: 1px solid {t_cfg["accent"]} !important;
    }}

    /* 9. Vivid Ocean Buttons */
    .stButton > button {{
        background: {t_cfg["button_bg"]} !important;
        color: #ffffff !important;
        border: 1px solid {t_cfg["card_border"]} !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 8px 20px !important;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.45) !important;
        transition: all 0.25s ease !important;
    }}
    .stButton > button:hover {{
        box-shadow: 0 8px 28px rgba(0, 240, 255, 0.4) !important;
        transform: translateY(-2px) !important;
    }}

    /* 10. Form Widget Labels */
    .stSelectbox label, .stDateInput label, .stSlider label, .stRadio label, .stTextInput label, .stNumberInput label, .stMultiSelect label {{
        color: {t_cfg["accent"]} !important;
        font-weight: 700 !important;
        font-size: 0.92rem !important;
        letter-spacing: 0.3px !important;
        margin-bottom: 6px !important;
    }}

    /* 11. Selectboxes */
    div[data-baseweb="select"] {{
        background: {t_cfg["input_bg"]} !important;
        border: 1.5px solid #0284c7 !important;
        border-radius: 10px !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4) !important;
    }}
    div[data-baseweb="select"] > div {{
        background: {t_cfg["input_bg"]} !important;
        border: none !important;
        color: #ffffff !important;
        border-radius: 8px !important;
    }}
    div[data-baseweb="select"] * {{
        color: #ffffff !important;
        background: transparent !important;
    }}
    div[data-baseweb="select"] span {{
        color: #ffffff !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
    }}
    div[data-baseweb="select"] svg {{
        fill: {t_cfg["accent"]} !important;
    }}

    /* 12. Dropdown Menus */
    div[data-baseweb="popover"] {{
        background: #030c1a !important;
        border: 1.5px solid #0284c7 !important;
        border-radius: 12px !important;
        box-shadow: 0 14px 40px rgba(0, 0, 0, 0.9) !important;
        overflow: hidden !important;
        z-index: 99999 !important;
    }}
    div[data-baseweb="popover"] ul, div[data-baseweb="menu"], ul[role="listbox"] {{
        background: #030c1a !important;
        padding: 6px !important;
    }}
    li[role="option"] {{
        background: #030c1a !important;
        color: #e2f1ff !important;
        border-radius: 8px !important;
        padding: 10px 14px !important;
        font-size: 0.92rem !important;
        font-weight: 500 !important;
        margin-bottom: 3px !important;
    }}
    li[role="option"]:hover, li[role="option"][aria-selected="true"] {{
        background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%) !important;
        color: #ffffff !important;
        font-weight: 700 !important;
    }}
    li[role="option"] * {{
        color: #e2f1ff !important;
    }}

    /* 13. Date Inputs */
    .stDateInput div[data-baseweb="input"] {{
        background: {t_cfg["input_bg"]} !important;
        border: 1.5px solid #0284c7 !important;
        border-radius: 10px !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4) !important;
    }}
    .stDateInput div[data-baseweb="input"] input {{
        background: {t_cfg["input_bg"]} !important;
        color: #ffffff !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        padding: 8px 12px !important;
        border: none !important;
    }}
    .stDateInput svg {{
        fill: {t_cfg["accent"]} !important;
    }}

    /* 14. Calendar Popover */
    div[data-baseweb="calendar"] {{
        background: #030c1a !important;
        border: 1.5px solid #0284c7 !important;
        border-radius: 14px !important;
        box-shadow: 0 14px 40px rgba(0, 0, 0, 0.9) !important;
        padding: 12px !important;
    }}
    div[data-baseweb="calendar"] * {{
        color: #e2f1ff !important;
        background: transparent !important;
    }}
    div[data-baseweb="calendar"] button:hover {{
        background: #0284c7 !important;
        color: #ffffff !important;
    }}
    div[data-baseweb="calendar"] button[aria-selected="true"] {{
        background: #0284c7 !important;
        color: #ffffff !important;
        font-weight: 700 !important;
    }}

    /* 15. Chat Bubbles */
    .user-bubble {{
        background: {t_cfg["button_bg"]} !important;
        color: #ffffff !important;
        padding: 14px 20px !important;
        border-radius: 18px 18px 3px 18px !important;
        margin-bottom: 12px !important;
        max-width: 80% !important;
        margin-left: auto !important;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4) !important;
        border: 1px solid {t_cfg["card_border"]} !important;
    }}
    .ai-bubble {{
        background: {t_cfg["card_bg"]} !important;
        border: 1px solid {t_cfg["card_border"]} !important;
        color: #e2f1ff !important;
        padding: 18px 22px !important;
        border-radius: 18px 18px 18px 3px !important;
        margin-bottom: 18px !important;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.4) !important;
        font-size: 0.95rem !important;
        line-height: 1.65 !important;
    }}

    /* Step Timeline Cards */
    .step-card {{
        background: {t_cfg["card_bg"]};
        border: 1px solid {t_cfg["card_border"]};
        border-radius: 14px;
        padding: 20px;
        height: 100%;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
    }}
    .step-num {{
        display: inline-block;
        font-size: 1.1rem;
        font-weight: 800;
        color: {t_cfg["accent"]};
        background: rgba(0, 240, 255, 0.12);
        padding: 4px 12px;
        border-radius: 10px;
        margin-bottom: 10px;
        border: 1px solid {t_cfg["card_border"]};
    }}
    .step-title {{
        font-size: 1.05rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 6px;
    }}
    .step-desc {{
        font-size: 0.85rem;
        color: #cbd5e1;
        line-height: 1.5;
    }}
</style>
""", unsafe_allow_html=True)

st.sidebar.divider()


# ==============================================================================
# PAGE 1: 🏠 HOME PAGE (ENHANCED WITH INTERACTIVE FEATURES & DIVE SHORTCUTS)
# ==============================================================================
def render_home_page():
    # Ocean Hero Banner
    st.markdown("""
    <div class="ocean-hero">
        <span class="hero-badge">🌊 Global Autonomous Ocean Array</span>
        <div class="hero-title">FloatChat: Ocean Visual Intelligence</div>
        <div class="hero-subtitle">
            Explore 3D temperature, salinity, and water masses across all world oceans. 
            Powered by authentic ARGO floats measuring the global ocean interior from the sunlit surface to 2,000 meters depth.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Call to Action Navigation Row
    cta1, cta2, cta3 = st.columns([1, 1, 1])
    with cta1:
        if st.button("📊 Launch Visualizations Dashboard", type="primary", use_container_width=True):
            st.session_state["current_page"] = "📊 Visualizations"
            st.rerun()
    with cta2:
        if st.button("🤖 Chat with FloatChat AI", use_container_width=True):
            st.session_state["current_page"] = "🤖 FloatChat AI"
            st.rerun()
    with cta3:
        if st.button("⚖️ Compare All Oceans", use_container_width=True):
            st.session_state["selected_ocean_preset"] = "⚖️ All Oceans (Comparison Mode)"
            st.session_state["current_page"] = "📊 Visualizations"
            st.rerun()

    st.write("")

    # Real-Time Global Array Counters
    st.markdown("### 🌐 Global ARGO Array Live Intelligence")
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown("""
        <div class="custom-metric">
            <div class="metric-label">Active Global Floats</div>
            <div class="metric-value">~3,800 Floats</div>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown("""
        <div class="custom-metric">
            <div class="metric-label">Max Profile Depth</div>
            <div class="metric-value">2,000 dbar</div>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown("""
        <div class="custom-metric">
            <div class="metric-label">Annual Ocean Profiles</div>
            <div class="metric-value">100,000+</div>
        </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown("""
        <div class="custom-metric">
            <div class="metric-label">Active Ocean Basins</div>
            <div class="metric-value">7 Basins + Global</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Front Page Live Pulse Chart: Surface Temp & Salinity Across Earth's Oceans
    st.markdown("### 📈 Live Ocean Basin Pulse: Surface Temperature & Salinity Across Earth")
    st.caption("Interactive preview generated from 162,000+ calibrated ARGO profiles. Click any point to inspect.")
    
    summary_df = get_ocean_comparison_summary()
    if not summary_df.empty:
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.plotly_chart(ocean_comparison_bar_chart(summary_df, metric="Surface Temp (°C)"), use_container_width=True)
        with col_c2:
            st.plotly_chart(ocean_comparison_bar_chart(summary_df, metric="Mean Salinity (PSU)"), use_container_width=True)

    st.markdown("---")

    # Interactive Ocean Basin Explorer with "Quick Dive" Buttons
    st.markdown("### 🌊 Interactive Ocean Basin Explorer")
    st.caption("Click 'Dive In 🌊' on any ocean basin to instantly open its depth profiles, T-S diagrams, and data.")

    b_col1, b_col2, b_col3 = st.columns(3)

    with b_col1:
        st.markdown("""
        <div class="ocean-card">
            <div class="ocean-card-icon">🌊</div>
            <div class="ocean-card-title">Indian Ocean</div>
            <div class="ocean-card-desc">Arabian Sea, Bay of Bengal, and Equatorial corridor. Warmest tropical sea surface temperatures and monsoon reversal dynamics.</div>
            <span class="ocean-pill">SST: ~28.2 °C</span>
            <span class="ocean-pill">Salinity: 35.1 PSU</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Dive into Indian Ocean 🌊", key="dive_indian", use_container_width=True):
            st.session_state["selected_ocean_preset"] = "Indian Ocean"
            st.session_state["current_page"] = "📊 Visualizations"
            st.rerun()

        st.write("")
        st.markdown("""
        <div class="ocean-card">
            <div class="ocean-card-icon">🏄</div>
            <div class="ocean-card-title">North Pacific Ocean</div>
            <div class="ocean-card-desc">Expansive Subtropical Gyre and Kuroshio extension. High atmospheric precipitation creates a fresher surface layer.</div>
            <span class="ocean-pill">SST: ~19.5 °C</span>
            <span class="ocean-pill">Salinity: 34.3 PSU</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Dive into North Pacific 🏄", key="dive_npac", use_container_width=True):
            st.session_state["selected_ocean_preset"] = "North Pacific"
            st.session_state["current_page"] = "📊 Visualizations"
            st.rerun()

    with b_col2:
        st.markdown("""
        <div class="ocean-card">
            <div class="ocean-card-icon">🚢</div>
            <div class="ocean-card-title">North Atlantic Ocean</div>
            <div class="ocean-card-desc">The saltiest open ocean on Earth. Key driver of the Atlantic Meridional Overturning Circulation (AMOC) and deep water convection.</div>
            <span class="ocean-pill">SST: ~19.6 °C</span>
            <span class="ocean-pill">Salinity: 35.9 PSU</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Dive into North Atlantic 🚢", key="dive_natl", use_container_width=True):
            st.session_state["selected_ocean_preset"] = "North Atlantic"
            st.session_state["current_page"] = "📊 Visualizations"
            st.rerun()

        st.write("")
        st.markdown("""
        <div class="ocean-card">
            <div class="ocean-card-icon">🏝️</div>
            <div class="ocean-card-title">South Pacific Ocean</div>
            <div class="ocean-card-desc">Vast South Pacific basin, Humboldt Current boundary, and core zone of the El Niño-Southern Oscillation (ENSO) ocean-atmosphere system.</div>
            <span class="ocean-pill">SST: ~26.5 °C</span>
            <span class="ocean-pill">Salinity: 34.8 PSU</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Dive into South Pacific 🏝️", key="dive_spac", use_container_width=True):
            st.session_state["selected_ocean_preset"] = "South Pacific"
            st.session_state["current_page"] = "📊 Visualizations"
            st.rerun()

    with b_col3:
        st.markdown("""
        <div class="ocean-card">
            <div class="ocean-card-icon">🧊</div>
            <div class="ocean-card-title">Southern Ocean</div>
            <div class="ocean-card-desc">Antarctic Circumpolar Current (ACC). Extremely cold, dense waters fueling global thermohaline circulation via Antarctic Bottom Water (AABW).</div>
            <span class="ocean-pill">SST: ~2.6 °C</span>
            <span class="ocean-pill">Salinity: 34.5 PSU</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Dive into Southern Ocean 🧊", key="dive_southern", use_container_width=True):
            st.session_state["selected_ocean_preset"] = "Southern Ocean"
            st.session_state["current_page"] = "📊 Visualizations"
            st.rerun()

        st.write("")
        st.markdown("""
        <div class="ocean-card">
            <div class="ocean-card-icon">❄️</div>
            <div class="ocean-card-title">Arctic Ocean</div>
            <div class="ocean-card-desc">Gateway to the polar abyss. Strongly stratified with sea-ice melting forming a fresh surface halocline capping Atlantic intermediate inflow.</div>
            <span class="ocean-pill">SST: ~2.9 °C</span>
            <span class="ocean-pill">Salinity: 35.0 PSU</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Dive into Arctic Ocean ❄️", key="dive_arctic", use_container_width=True):
            st.session_state["selected_ocean_preset"] = "Arctic Ocean"
            st.session_state["current_page"] = "📊 Visualizations"
            st.rerun()

    st.markdown("---")

    # How ARGO Floats Work: 4-Step Visual Workflow
    st.markdown("### 🔬 How Autonomous ARGO Floats Observe the Oceans")
    s1, s2, s3, s4 = st.columns(4)

    with s1:
        st.markdown("""
        <div class="step-card">
            <div class="step-num">STEP 01</div>
            <div class="step-title">Deploy & Descend</div>
            <div class="step-desc">Float descends by adjusting its buoyancy to a parking depth of 1,000 meters.</div>
        </div>
        """, unsafe_allow_html=True)

    with s2:
        st.markdown("""
        <div class="step-card">
            <div class="step-num">STEP 02</div>
            <div class="step-title">Drift for 10 Days</div>
            <div class="step-desc">Drifts with deep ocean currents for 9–10 days, recording subsurface current vectors.</div>
        </div>
        """, unsafe_allow_html=True)

    with s3:
        st.markdown("""
        <div class="step-card">
            <div class="step-num">STEP 03</div>
            <div class="step-title">Deep Profile Ascent</div>
            <div class="step-desc">Dives to 2,000m, then ascends over 6 hours continuously recording CTD measurements.</div>
        </div>
        """, unsafe_allow_html=True)

    with s4:
        st.markdown("""
        <div class="step-card">
            <div class="step-num">STEP 04</div>
            <div class="step-title">Satellite Uplink</div>
            <div class="step-desc">Surfaces to beam profile data via Iridium satellites directly to FloatChat.</div>
        </div>
        """, unsafe_allow_html=True)


# ==============================================================================
# PAGE 2: 📊 OCEAN VISUALIZATIONS DASHBOARD
# ==============================================================================
def render_visualizations_page():
    st.sidebar.markdown("### 🌊 Ocean Basin Selector")
    ocean_options = list(OCEAN_METADATA.keys()) + ["⚖️ All Oceans (Comparison Mode)", "📍 Custom Bounding Box"]

    # Pre-select basin if chosen from Home Page
    default_idx = 0
    if st.session_state.get("selected_ocean_preset") in ocean_options:
        default_idx = ocean_options.index(st.session_state["selected_ocean_preset"])

    selected_target = st.sidebar.selectbox(
        "Choose Ocean Basin or Mode:",
        options=ocean_options,
        index=default_idx
    )
    st.session_state["selected_ocean_preset"] = selected_target

    is_comparison_mode = (selected_target == "⚖️ All Oceans (Comparison Mode)")
    is_custom_box = (selected_target == "📍 Custom Bounding Box")

    st.sidebar.markdown("### 📡 Data Source")
    data_source = st.sidebar.radio(
        "Source Mode:",
        options=["Curated Multi-Ocean Archive (Fast & Offline)", "Live ERDDAP Fetch (argopy)"],
        index=0
    )
    live_fetch = (data_source == "Live ERDDAP Fetch (argopy)")

    st.sidebar.markdown("### ⏱️ 'Between to Between' Filters")

    # Depth Range Filter
    depth_slider = st.sidebar.slider(
        "Depth Range in between (dbar ~ meters):",
        min_value=0,
        max_value=1200,
        value=(0, 1200),
        step=25
    )

    # Date Range Filter - Dynamically defaults to today and auto-advances daily
    today = datetime.date.today()
    col_d1, col_d2 = st.sidebar.columns(2)
    with col_d1:
        start_date = st.date_input(
            "From Date:",
            value=datetime.date(2024, 1, 1),
            min_value=datetime.date(2020, 1, 1),
            max_value=today,
            help="Starting date for ARGO observation query"
        )
    with col_d2:
        end_date = st.date_input(
            "To Date (Today):",
            value=today,
            min_value=datetime.date(2020, 1, 1),
            max_value=today,
            help="Ending date for ARGO observation query (automatically set to today and advances daily)"
        )
    date_range = (start_date, end_date) if start_date <= end_date else (end_date, start_date)

    # Depth Zone Preset
    depth_zone_filter = st.sidebar.selectbox(
        "Depth Layer Preset:",
        options=["All Layers", "Epipelagic (0–200m)", "Mesopelagic (200–1000m)", "Bathypelagic (>1000m)"],
        index=0
    )

    custom_box_coords = None
    if is_custom_box:
        st.sidebar.markdown("**Custom Geographic Coordinates:**")
        c_lon1, c_lon2 = st.sidebar.columns(2)
        with c_lon1:
            custom_lon_min = st.number_input("Min Lon (°E)", value=65.0, min_value=-180.0, max_value=180.0)
        with c_lon2:
            custom_lon_max = st.number_input("Max Lon (°E)", value=85.0, min_value=-180.0, max_value=180.0)
        c_lat1, c_lat2 = st.sidebar.columns(2)
        with c_lat1:
            custom_lat_min = st.number_input("Min Lat (°N)", value=5.0, min_value=-90.0, max_value=90.0)
        with c_lat2:
            custom_lat_max = st.number_input("Max Lat (°N)", value=25.0, min_value=-90.0, max_value=90.0)
        custom_box_coords = [custom_lon_min, custom_lon_max, custom_lat_min, custom_lat_max, depth_slider[0], depth_slider[1], str(start_date), str(end_date)]

    with st.sidebar.expander("⚙️ Advanced Parameter Filters"):
        temp_filter_on = st.checkbox("Filter Temperature Range", value=False)
        temp_range = st.slider("Temperature Range (°C):", min_value=-2.0, max_value=35.0, value=(0.0, 30.0)) if temp_filter_on else None
        sal_filter_on = st.checkbox("Filter Salinity Range", value=False)
        psal_range = st.slider("Salinity Range (PSU):", min_value=30.0, max_value=40.0, value=(32.0, 38.0)) if sal_filter_on else None

    @st.cache_data(show_spinner=False)
    def load_viz_data(target, d_range, dt_range, live, c_box, t_range, s_range, zone_filter):
        if target == "⚖️ All Oceans (Comparison Mode)":
            df = get_all_oceans_data(depth_range=d_range, date_range=dt_range)
        elif target == "📍 Custom Bounding Box":
            df = get_argo_data(ocean_name="Custom Bounding Box", depth_range=d_range, date_range=dt_range, live_fetch=live, custom_box=c_box)
        else:
            df = get_argo_data(ocean_name=target, depth_range=d_range, date_range=dt_range, live_fetch=live, temp_range=t_range, psal_range=s_range)

        if zone_filter != "All Layers" and "DEPTH_ZONE" in df.columns:
            df = df[df["DEPTH_ZONE"] == zone_filter]
        return df

    with st.spinner("Fetching ARGO observations across requested boundaries..."):
        df = load_viz_data(selected_target, depth_slider, date_range, live_fetch, custom_box_coords, temp_range, psal_range, depth_zone_filter)

    st.title("📊 Ocean Visualizations & Analytical Discovery")

    if selected_target in OCEAN_METADATA:
        meta = OCEAN_METADATA[selected_target]
        st.info(f"{meta['icon']} **{selected_target}**: {meta['description']} *(Typical SST: {meta['typical_sst']} | Typical Salinity: {meta['typical_salinity']})*")
    elif is_comparison_mode:
        st.info("⚖️ **Global Multi-Ocean Comparison Mode**: Cross-comparing observations across Atlantic, Pacific, Indian, Southern, and Arctic oceans.")

    # Metrics row
    if not df.empty:
        m1, m2, m3, m4, m5, m6 = st.columns(6)
        m1.metric("Observations", f"{len(df):,}")
        unique_floats = df["PLATFORM_NUMBER"].nunique() if "PLATFORM_NUMBER" in df.columns else 0
        m2.metric("Active Floats", f"{unique_floats}")
        surf_df = df[df["PRES"] <= 50]
        surf_temp = surf_df["TEMP"].mean() if not surf_df.empty else df["TEMP"].mean()
        m3.metric("Surface Temp", f"{surf_temp:.2f} °C")
        deep_df = df[df["PRES"] >= 800]
        deep_temp = deep_df["TEMP"].mean() if not deep_df.empty else df["TEMP"].min()
        m4.metric("Deep Temp (>800m)", f"{deep_temp:.2f} °C")
        m5.metric("Mean Salinity", f"{df['PSAL'].mean():.2f} PSU")
        therm_est = estimate_thermocline_depth(df)
        m6.metric("Thermocline Depth", f"~{therm_est} m")

    st.write("")

    # Visualizations Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Vertical Depth Profiles",
        "🌡️ T-S Diagram (Water Masses)",
        "🗺️ Geographic Float Map",
        "⚖️ Ocean Basin Comparison",
        "📋 Data Tables & Layer Analytics"
    ])

    with tab1:
        st.markdown("### 📊 Vertical Water Column Profiles")
        st.caption("Reversed Y-axis shows the water column from surface (0 dbar) to abyss. Shaded bands represent Epipelagic (0–200m), Mesopelagic (200–1000m), and Bathypelagic (>1000m) zones.")
        pcol1, pcol2 = st.columns(2)
        with pcol1:
            st.plotly_chart(temperature_graph(df, ocean_name=selected_target), use_container_width=True)
        with pcol2:
            st.plotly_chart(salinity_graph(df, ocean_name=selected_target), use_container_width=True)
        st.markdown("#### 📉 Vertical Thermocline Gradient (|dT/dz| per 100m)")
        st.plotly_chart(thermocline_gradient_chart(df, ocean_name=selected_target), use_container_width=True)

    with tab2:
        st.markdown("### 🧬 Temperature-Salinity (T-S) Fingerprint & Density Isopycnals")
        st.markdown(r"The T-S diagram identifies water masses. Curved background lines are **isopycnals ($\sigma_\theta$ in kg/m³)** calculated via UNESCO seawater equations. Points are color-coded by depth.")
        st.plotly_chart(ts_diagram(df, ocean_name=selected_target), use_container_width=True)

    with tab3:
        st.markdown("### 🗺️ Geographic ARGO Float Map")
        color_option = st.radio("Color Map Observations By:", options=["Temperature (°C)", "Salinity (PSU)", "Ocean Basin"], horizontal=True)
        color_key = "TEMP" if color_option == "Temperature (°C)" else ("PSAL" if color_option == "Salinity (PSU)" else "OCEAN")
        st.plotly_chart(argo_map(df, color_by=color_key, title="ARGO Float Observation Locations"), use_container_width=True)

    with tab4:
        st.markdown("### ⚖️ Multi-Ocean Basin Comparison Suite")
        df_all_oceans = load_multi_ocean_archive()
        df_all_filtered = filter_between(df_all_oceans, depth_range=depth_slider, date_range=date_range)
        available_oceans = list(df_all_filtered["OCEAN"].unique()) if "OCEAN" in df_all_filtered.columns else []
        selected_compare = st.multiselect("Select Ocean Basins to Compare:", options=available_oceans, default=available_oceans)
        
        if selected_compare:
            c1, c2 = st.columns(2)
            with c1:
                st.plotly_chart(ocean_comparison_temp_chart(df_all_filtered, selected_compare), use_container_width=True)
            with c2:
                st.plotly_chart(ocean_comparison_sal_chart(df_all_filtered, selected_compare), use_container_width=True)
            st.plotly_chart(ocean_comparison_ts_chart(df_all_filtered, selected_compare), use_container_width=True)
            
            st.markdown("#### 📊 Comparative Summary Table Across Ocean Basins")
            summary_table = get_ocean_comparison_summary(df_all_filtered)
            if not summary_table.empty and selected_compare:
                sum_filt = summary_table[summary_table["Ocean Basin"].isin(selected_compare)]
                st.dataframe(sum_filt, use_container_width=True, hide_index=True)
                st.plotly_chart(ocean_comparison_bar_chart(sum_filt, metric="Surface Temp (°C)"), use_container_width=True)
                st.plotly_chart(ocean_comparison_bar_chart(sum_filt, metric="Mean Salinity (PSU)"), use_container_width=True)
        else:
            st.warning("Please select at least one ocean basin to view comparisons.")

    with tab5:
        st.markdown("### 📋 Oceanographic Layer Analytics & Data Explorer")
        if not df.empty and "DEPTH_ZONE" in df.columns:
            st.markdown("#### 🌊 Statistics by Ocean Depth Layer")
            layer_stats = df.groupby("DEPTH_ZONE", observed=False).agg(
                Observations=("PRES", "count"),
                Mean_Temp=("TEMP", "mean"),
                Min_Temp=("TEMP", "min"),
                Max_Temp=("TEMP", "max"),
                Mean_Salinity=("PSAL", "mean"),
                Min_Depth=("PRES", "min"),
                Max_Depth=("PRES", "max")
            ).round(2).reset_index()
            st.dataframe(layer_stats, use_container_width=True, hide_index=True)

        st.markdown("#### 🔍 Filtered ARGO Observations Table")
        display_cols = [c for c in ["PLATFORM_NUMBER", "CYCLE_NUMBER", "TIME", "LATITUDE", "LONGITUDE", "PRES", "TEMP", "PSAL", "SIGMA_THETA", "DEPTH_ZONE", "OCEAN"] if c in df.columns]
        st.dataframe(df[display_cols].head(500), use_container_width=True, hide_index=True)
        st.caption(f"Showing top 500 of {len(df):,} filtered observations.")
        
        csv_data = df[display_cols].to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Filtered Data as CSV",
            data=csv_data,
            file_name=f"argo_{selected_target.lower().replace(' ', '_')}_filtered.csv",
            mime="text/csv"
        )


# ==============================================================================
# PAGE 3: 🤖 FLOATCHAT AI (DEDICATED IMMERSIVE ASSISTANT)
# ==============================================================================
def render_ai_chat_page():
    st.title("🤖 FloatChat AI Assistant")
    st.markdown(
        "Chat with FloatChat AI to explore ocean physical characteristics, water masses, "
        "and comparative oceanography. Grounded in real ARGO measurements."
    )

    chat_ocean = st.selectbox(
        "Context Ocean Basin for AI grounding:",
        options=["All Oceans (Global Context)"] + list(OCEAN_METADATA.keys()),
        index=0
    )

    df_chat = load_multi_ocean_archive()
    if chat_ocean != "All Oceans (Global Context)":
        df_chat = df_chat[df_chat["OCEAN"] == chat_ocean]

    st.markdown("#### 💡 Quick Prompts (Click to Ask):")
    p1, p2, p3 = st.columns(3)
    clicked_prompt = None

    with p1:
        if st.button("⚖️ Compare Atlantic & Pacific", use_container_width=True):
            clicked_prompt = "Compare Atlantic and Pacific oceans in salinity and temperature, and explain why they differ."
    with p2:
        if st.button("🌡️ Temp between 200m & 600m", use_container_width=True):
            clicked_prompt = "What are the average temperature and salinity between 200m and 600m depth?"
    with p3:
        if st.button("🌊 Where is the Thermocline?", use_container_width=True):
            clicked_prompt = "Where is the core thermocline located in this dataset, and how rapidly does temperature drop?"

    st.divider()

    # Display Chat History
    for msg in st.session_state["chat_messages"]:
        if msg["role"] == "user":
            st.markdown(f'<div class="user-bubble">{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="ai-bubble">{msg["content"]}</div>', unsafe_allow_html=True)

    # Chat Input
    with st.form("chat_form", clear_on_submit=True):
        col_in, col_btn = st.columns([5, 1])
        with col_in:
            user_input = st.text_input(
                "Ask an ocean question:",
                value=clicked_prompt if clicked_prompt else "",
                placeholder="e.g. Which ocean has the highest salinity? Compare Indian and Atlantic oceans.",
                label_visibility="collapsed"
            )
        with col_btn:
            submitted = st.form_submit_button("Send 🚀", use_container_width=True)

    prompt_to_send = clicked_prompt if clicked_prompt else (user_input if submitted else None)

    if prompt_to_send and prompt_to_send.strip():
        st.session_state["chat_messages"].append({"role": "user", "content": prompt_to_send})

        with st.spinner("FloatChat AI is analyzing oceanographic observations..."):
            ai_ans = get_ai_response(prompt_to_send, df_chat, ocean_name=chat_ocean)

        st.session_state["chat_messages"].append({"role": "assistant", "content": ai_ans})
        st.rerun()


# ==============================================================================
# PAGE 4: ℹ️ ABOUT FLOATCHAT & ACADEMIC PROJECT REPORT
# ==============================================================================
def render_about_page():
    st.title("ℹ️ FloatChat: Academic Mini-Project Report & Visual Gallery")
    st.caption("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (DATA SCIENCE) — NEW HORIZON COLLEGE OF ENGINEERING, BENGALURU")

    # Institutional Metadata Banner
    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(10,37,64,0.9), rgba(13,27,49,0.95)); border: 1px solid #1e3a8a; border-radius: 12px; padding: 22px; margin-bottom: 25px; box-shadow: 0 4px 20px rgba(0,0,0,0.4);">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
            <div>
                <span style="background: rgba(56,189,248,0.15); color: #38bdf8; border: 1px solid #38bdf8; padding: 4px 12px; border-radius: 20px; font-size: 13px; font-weight: 700; text-transform: uppercase;">VTU Autonomous Mini-Project</span>
                <h2 style="color: #f8fafc; margin: 10px 0 6px 0; font-size: 24px; font-weight: 800;">FLOATCHAT: AI-Powered ARGO Ocean Data Discovery</h2>
                <p style="color: #94a3b8; margin: 0; font-size: 15px;">Multi-Ocean Thermodynamic Intelligence, Spatio-Temporal Ingestion & LLM Discovery Platform</p>
            </div>
            <div style="text-align: right; min-width: 280px;">
                <div style="color: #38bdf8; font-weight: 700; font-size: 15px;">New Horizon College of Engineering</div>
                <div style="color: #cbd5e1; font-size: 14px;">Dept. of CSE (Data Science) | 4th Sem B.E.</div>
                <div style="color: #f59e0b; font-size: 13px; margin-top: 4px; font-weight: 600;">Academic Semester: March 2026 – June 2026</div>
            </div>
        </div>
        <div style="margin-top: 18px; padding-top: 14px; border-top: 1px solid rgba(255,255,255,0.1); display: flex; flex-wrap: wrap; gap: 24px; font-size: 14px;">
            <div><strong style="color: #94a3b8;">Submitted By:</strong> <span style="color: #f8fafc;">K Sharanya (<code>1NH24CD069</code>) &amp; K Shreelakshmi (<code>1NH24CD070</code>)</span></div>
            <div><strong style="color: #94a3b8;">Guide:</strong> <span style="color: #f8fafc;">Ms. Kavitha U (Assistant Professor)</span></div>
            <div><strong style="color: #94a3b8;">HOD:</strong> <span style="color: #f8fafc;">Dr. Swathi B (Associate Professor &amp; HOD)</span></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Report Download Bar
    down_col1, down_col2 = st.columns(2)
    with down_col1:
        docx_path = os.path.join(os.path.dirname(__file__), "FloatChat_Mini_Project_Report.docx")
        if os.path.exists(docx_path):
            with open(docx_path, "rb") as f:
                docx_bytes = f.read()
            st.download_button(
                label="📄 Download Official College Report (.docx)",
                data=docx_bytes,
                file_name="FloatChat_Mini_Project_Report.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )
        else:
            st.info("Generating Word report...")

    with down_col2:
        md_path = os.path.join(os.path.dirname(__file__), "PROJECT_REPORT.md")
        if os.path.exists(md_path):
            with open(md_path, "r", encoding="utf-8") as f:
                md_text = f.read()
            st.download_button(
                label="📑 Download Full Project Report (.md)",
                data=md_text.encode("utf-8"),
                file_name="FloatChat_Project_Report.md",
                mime="text/markdown",
                use_container_width=True
            )

    st.write("")

    # Main Project Report Navigation Tabs
    tab_gallery, tab_cert, tab_chapters, tab_science = st.tabs([
        "📸 Project Pictures & Visual Gallery",
        "📜 Certificate & Acknowledgement",
        "📖 Complete Academic Chapters (1-4)",
        "🌊 Oceanographic Science & ARGO Program"
    ])

    # -------------------------------------------------------------
    # TAB 1: 📸 PROJECT PICTURES & VISUAL GALLERY
    # -------------------------------------------------------------
    with tab_gallery:
        st.markdown("### 📸 Project Figures & Visual Output Gallery")
        st.caption("Publication-grade diagrams and interactive snapshots illustrating FloatChat's system architecture, physical calculations, visualizations, and conversational AI.")

        figs = [
            ("Figure 3.1: FloatChat High-Level System Architecture",
             "assets/figures/fig_3_1_architecture.png",
             "Three-tier reactive architecture detailing the Presentation Tier (Streamlit), Data Processing & UNESCO Thermodynamic Physics Tier, Scientific ERDDAP Ingestion Gateway, and Cognitive AI Tier (Google Gemini 3.6 Flash / 3.8 Flash)."),

            ("Figure 3.2: FloatChat End-to-End Processing Flowchart",
             "assets/figures/fig_3_2_flowchart.png",
             "Step-by-step algorithmic data flow: User spatio-temporal filter configuration -> Ingestion Strategy -> Quality Control Flag filtering -> Potential Density (σθ) & Thermocline derivative computation -> Plotly rendering -> Grounded AI inquiry."),

            ("Figure 4.1: FloatChat Dynamic Ocean Landing Dashboard Snapshot",
             "assets/figures/fig_4_1_home_page.png",
             "The high-contrast Abyss Dark landing dashboard featuring array-wide metrics (162,417 observations, 7 basins, 130 floats), interactive ocean basin cards with 'Dive In 🌊' shortcuts, and live surface pulse bar charts."),

            ("Figure 4.2: Vertical Water Column Profiles & Thermocline Gradient (|dT/dz|)",
             "assets/figures/fig_4_2_depth_profiles.png",
             "Inverted pressure axis (0–1200 dbar) showing thermal decay, practical salinity haloclines, and the numerical derivative peak (|dT/dz|) marking the core thermocline across Epipelagic, Mesopelagic, and Bathypelagic zones."),

            ("Figure 4.3: Temperature-Salinity (T-S) Water Mass Diagram with UNESCO Density Isopycnals",
             "assets/figures/fig_4_3_ts_diagram.png",
             "Water mass fingerprint correlating potential temperature vs. practical salinity overlaid with continuous UNESCO EOS-80 potential density anomaly curves (σθ = 22.0 to 28.0 kg/m³). Points are color-coded by ocean basin."),

            ("Figure 4.4: Global ARGO Profiling Float Geospatial Cartography Map",
             "assets/figures/fig_4_4_ocean_map.png",
             "Equirectangular world cartographic projection illustrating in-situ float positions across the Indian, North Atlantic, South Atlantic, North Pacific, South Pacific, Southern, and Arctic oceans."),

            ("Figure 4.5: Multi-Ocean Basin Empirical Comparison Suite",
             "assets/figures/fig_4_5_basin_comparison.png",
             "Superimposed temperature profiles of all major ocean basins on identical axes alongside an empirical benchmark table contrasting warm saline Atlantic waters against cold fresh Pacific and isothermal Southern waters."),

            ("Figure 4.6: FloatChat AI Conversational Discovery Interface Grounded in Ocean Physics",
             "assets/figures/fig_4_6_ai_chat.png",
             "Conversational interface demonstrating complex oceanographic inquiries synthesized by Gemini with active ARGO float metrics, LaTeX formulas, and physical stratification principles.")
        ]

        for title, rel_path, desc in figs:
            fig_full_path = os.path.join(os.path.dirname(__file__), rel_path)
            st.markdown(f"#### {title}")
            if os.path.exists(fig_full_path):
                st.image(fig_full_path, use_container_width=True)
            else:
                st.warning(f"Figure file not found: {rel_path}")
            st.caption(f"**Description**: {desc}")
            st.divider()

    # -------------------------------------------------------------
    # TAB 2: 📜 CERTIFICATE & ACKNOWLEDGEMENT
    # -------------------------------------------------------------
    with tab_cert:
        st.markdown("### 📜 Bonafide Certificate")
        st.markdown("""
        <div style="background: rgba(15,23,42,0.8); border: 1px solid #334155; border-radius: 8px; padding: 25px; line-height: 1.8; font-size: 15px;">
            <p style="text-align: center; font-weight: 800; font-size: 18px; color: #38bdf8; margin-bottom: 15px;">
                NEW HORIZON COLLEGE OF ENGINEERING<br>
                <span style="font-size: 14px; font-weight: 500; color: #94a3b8;">DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (DATA SCIENCE)</span>
            </p>
            <p>
                This is to certify that the mini-project report entitled <strong>“FLOATCHAT: AI-POWERED ARGO OCEAN DATA DISCOVERY AND MULTI-OCEAN VISUAL INTELLIGENCE PLATFORM”</strong> 
                is a bonafide work carried out by <strong>K Sharanya (1NH24CD069)</strong> and <strong>K Shreelakshmi (1NH24CD070)</strong> 
                in partial fulfillment of the requirements for the award of the degree of <strong>Bachelor of Engineering in Computer Science and Engineering (Data Science)</strong> 
                of Visvesvaraya Technological University, Belagavi, during the academic semester (March 2026 – June 2026). It is certified that all corrections and suggestions 
                indicated for internal evaluation have been incorporated into this report.
            </p>
            <br>
            <div style="display: flex; justify-content: space-between; flex-wrap: wrap; margin-top: 25px; border-top: 1px dashed #475569; padding-top: 15px;">
                <div>
                    <strong>K Sharanya</strong> (1NH24CD069)<br>
                    <strong>K Shreelakshmi</strong> (1NH24CD070)<br>
                    <span style="color: #94a3b8; font-size: 13px;">Signatures of Students</span>
                </div>
                <div style="text-align: right;">
                    <strong>Ms. Kavitha U</strong> (Guide)<br>
                    <strong>Dr. Swathi B</strong> (HOD)<br>
                    <span style="color: #94a3b8; font-size: 13px;">Dept. of CSE (Data Science), NHCE</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        st.markdown("### 🙏 Acknowledgement")
        st.markdown("""
        Any scholastic achievement does not depend solely on individual effort but on the guidance, encouragement, and cooperation of intellectuals, teachers, elders, and peers. We would like to take this opportunity to express our sincere appreciation to everyone who made this work possible.

        - **Dr. Mohan Manghnani**, Chairman, New Horizon Educational Institutions, for providing state-of-the-art infrastructure and fostering an exceptional learning environment.
        - **Dr. Manjunatha**, Principal, New Horizon College of Engineering, for continuous encouragement and support throughout our academic tenure.
        - **Dr. Swathi B**, Associate Professor & Head of Department, Computer Science and Engineering (Data Science), for valuable insights, expert advice, and encouragement.
        - **Ms. Kavitha U**, Assistant Professor & Project Guide, Department of CSE (Data Science), for her dedicated mentorship, constructive critique, and patient guidance throughout the design and implementation of this project.
        - **Professors and Staff Members** of the Department of CSE (Data Science) for their assistance and academic support.
        - **Parents, Family Members, and Friends** for their unconditional support, motivation, and encouragement.

        **K Sharanya (1NH24CD069) & K Shreelakshmi (1NH24CD070)**  
        *Department of CSE (Data Science), New Horizon College of Engineering*
        """)

    # -------------------------------------------------------------
    # TAB 3: 📖 COMPLETE ACADEMIC CHAPTERS
    # -------------------------------------------------------------
    with tab_chapters:
        st.markdown("### 📖 Mini-Project Chapters (1-4)")
        
        with st.expander("📍 Chapter 1: INTRODUCTION", expanded=True):
            st.markdown("""
            #### 1.1 Purpose of Study
            The oceans cover 71% of Earth's surface and absorb 90% of excess heat from climate change. High-resolution understanding of ocean thermodynamics (temperature, salinity, density, and sound speed) is critical for weather prediction, cyclone forecasting, and marine ecosystems. The international ARGO Program, launched in 1999, deploys ~4,000 autonomous robotic profiling floats that cycle from surface to 2,000m depth every 10 days. FloatChat was engineered to make this vast in-situ dataset instantly accessible and analytical.

            #### 1.2 Problem Statement
            1. **Fragmented Regional Coverage**: Most tools focus on single basins rather than comparing all seven global oceans.
            2. **Rigid Depth Slicing**: Lack of granular 'between-to-between' filtering across arbitrary vertical depths (e.g., 200m–600m).
            3. **Missing Physical Parameter Derivations**: Raw data lacks automated UNESCO EOS-80 potential density anomalies (σθ) and vertical thermocline gradient detection (|dT/dz|).
            4. **Absence of Conversational AI**: No interactive conversational assistant grounded in marine science.

            #### 1.3 Objectives
            - Ingest, clean, and cache 160,000+ real ARGO profiles across all 7 oceans.
            - Vectorize UNESCO EOS-80 density polynomial calculations and gradient rate derivations.
            - Provide 10 interactive Plotly visualizations with inverted depth coordinates.
            - Ground Google Gemini 3.6 Flash / 3.8 Flash in active ARGO float metrics.
            """)

        with st.expander("🔬 Chapter 2: LITERATURE SURVEY & SYSTEM REQUIREMENTS"):
            st.markdown("""
            #### 2.1 Literature Survey Summary
            - **Roemmich et al. (2009)**: *The Argo Program: Observing the global ocean with profiling floats.* Established the robotic observing paradigm.
            - **Millero et al. (1980) & UNESCO (1983)**: *Algorithms for computation of fundamental properties of seawater.* Defined the EOS-80 polynomial formulation.
            - **Maze et al. (2020)**: *argopy: A Python library for Argo data.* Streamlined ERDDAP NetCDF ingestion.
            - **Google DeepMind (2024)**: *Gemini Model Family Architecture.* Advanced scientific reasoning and context grounding.

            #### 2.2 System Requirements
            - **OS**: Windows 11 / Linux Ubuntu 22.04 / macOS
            - **Runtime**: Python 3.10+ (64-bit)
            - **Libraries**: Streamlit 1.67, Plotly 7.1, NumPy 2.5, Pandas 3.1, Xarray, argopy 1.5, google-genai
            - **Dataset**: `argo_multi_ocean.csv` (162,417 authentic CTD observations, 7 major basins)
            """)

        with st.expander("⚙️ Chapter 3: SYSTEM ARCHITECTURE & FORMULATIONS"):
            st.markdown(r"""
            #### 3.1 Architecture Overview
            A modular 3-tier reactive pipeline:
            - **Presentation Tier**: Streamlit reactive interface, Abyss dark theme, dynamic selectors, and Plotly charts.
            - **Physical Computation Tier**: Vectorized UNESCO EOS-80 equation of state, quality control flag filtering, and depth layer classification.
            - **Data Access & Cognitive AI Tier**: IFREMER GDAC ERDDAP gateway, local multi-ocean cache, and Google Gemini LLM core.

            #### 3.2 Core Mathematical Formulations
            **1. UNESCO 1983 Seawater Equation of State (Potential Density Anomaly $\sigma_\theta$):**
            $$\rho_0 = 999.842594 + 6.793952 \times 10^{-2} T - 9.095290 \times 10^{-3} T^2 + 1.001685 \times 10^{-4} T^3 - 1.120083 \times 10^{-6} T^4 + 6.536332 \times 10^{-9} T^5$$
            $$A = 8.24493 \times 10^{-1} - 4.0899 \times 10^{-3} T + 7.6438 \times 10^{-5} T^2 - 8.2467 \times 10^{-7} T^3 + 5.3875 \times 10^{-9} T^4$$
            $$B = -5.72466 \times 10^{-3} + 1.0227 \times 10^{-4} T - 1.6546 \times 10^{-6} T^2, \quad C = 4.8314 \times 10^{-4}$$
            $$\rho(S, T, 0) = \rho_0 + A \cdot S + B \cdot S^{1.5} + C \cdot S^2$$
            $$\sigma_\theta = \rho(S, T, 0) - 1000 \, \text{kg/m}^3$$

            **2. Thermocline Gradient Derivation ($|dT/dz|$):**
            $$\left| \frac{dT}{dz} \right| = \lim_{\Delta z \to 0} \left| \frac{T(z + \Delta z) - T(z)}{\Delta z} \right| \times 100 \, \text{(°C / 100 dbar)}$$
            $$z_{\text{thermocline}} = \arg\max_z \left| \frac{dT}{dz} \right|$$
            """)

        with st.expander("📊 Chapter 4: RESULTS, EMPIRICAL BENCHMARKS & CONCLUSION"):
            st.markdown("""
            #### 4.1 Empirical Multi-Ocean Benchmark Summary
            """)
            st.markdown("""
            | Ocean Basin | Observations | Active Floats | Mean Temp (°C) | Deep Temp (>800m) | Mean Salinity (PSU) | Thermocline Depth |
            | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
            | **Indian Ocean** | 3,550 | 15 | 16.33 °C | 7.79 °C | 35.12 PSU | ~86 meters |
            | **North Atlantic** | 19,732 | 20 | 13.81 °C | 7.90 °C | 35.94 PSU | ~137 meters |
            | **South Atlantic** | 20,211 | 13 | 10.74 °C | 4.02 °C | 35.09 PSU | ~38 meters |
            | **North Pacific** | 57,745 | 36 | 8.40 °C | 3.82 °C | 34.31 PSU | ~187 meters |
            | **South Pacific** | 36,308 | 22 | 10.92 °C | 4.35 °C | 34.84 PSU | ~63 meters |
            | **Southern Ocean** | 20,657 | 19 | 1.39 °C | 1.18 °C | 34.50 PSU | ~88 meters |
            | **Arctic Ocean** | 4,214 | 5 | 1.50 °C | -0.29 °C | 34.96 PSU | ~312 meters |
            """)
            st.markdown("""
            #### 4.2 Key Findings
            - **Atlantic vs. Pacific Contrast**: The North Atlantic is markedly warmer and saltier (mean 35.94 PSU) due to heavy evaporation and the Atlantic Meridional Overturning Circulation (AMOC). In contrast, the North Pacific is significantly fresher (mean 34.31 PSU).
            - **Southern Ocean Overturning**: Shows nearly isothermal behavior (~1.39°C surface to 1.18°C deep) where stratification is controlled by salinity rather than temperature.
            
            #### 4.3 Conclusion
            FloatChat successfully democratizes in-situ ARGO ocean observation by combining scientific data engineering, rigorous thermodynamic physics, interactive visual intelligence, and grounded LLM assistance into a unified, user-friendly platform.
            """)

    # -------------------------------------------------------------
    # TAB 4: 🌊 OCEANOGRAPHIC SCIENCE & ARGO PROGRAM
    # -------------------------------------------------------------
    with tab_science:
        st.markdown("### 🌊 Oceanographic Principles & The ARGO Lifecycle")
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            st.markdown("#### 🔬 ARGO Float 10-Day Lifecycle")
            st.markdown("""
            1. **Deployment**: Floats are deployed from commercial vessels or aircraft and sink to a neutral parking depth of **1,000 dbar** (~1,000m).
            2. **Deep Drift (9 Days)**: Floats drift passively with subsurface deep ocean currents, recording velocity trajectories.
            3. **Descent to 2,000 dbar**: On day 10, an internal oil bladder deflates, dropping the float to 2,000 dbar.
            4. **Ascending CTD Profile**: The float inflates its external bladder, ascending through the water column while sampling Conductivity, Temperature, and Pressure every 1–2 dbar.
            5. **Satellite Telemetry**: Upon reaching the sea surface, an antenna connects to **Iridium / Argos satellites** to transmit profile telemetry in real time before diving again.
            """)
        with col_s2:
            st.markdown("#### 🌡️ The Three Ocean Depth Zones")
            st.markdown(r"""
            - **Epipelagic / Sunlit Zone (0 – 200m)**:
              Photosynthesis occurs here. Contains the wind-mixed surface layer and seasonal thermoclines. Experiences maximum diurnal and seasonal temperature variations.
            - **Mesopelagic / Twilight Zone (200 – 1,000m)**:
              Sunlight fades to zero. Houses the permanent main pycnocline and core thermocline where temperatures drop steeply.
            - **Bathypelagic / Midnight Abyss (> 1,000m)**:
              Completely dark, high hydrostatic pressure (>100 atm). Water temperatures stabilize globally between $-0.5\,^\circ\text{C}$ and $4\,^\circ\text{C}$.
            """)

        st.markdown("---")
        st.markdown("#### 🌐 Thermohaline Circulation (The Global Ocean Conveyor Belt)")
        st.caption(r"Driven by thermodynamic density gradients ($\sigma_\theta$). Dense, cold, saline water sinks in the North Atlantic (forming NADW) and near Antarctica (AABW), flowing equatorward along the abyssal sea floor before upwelling in the Indian and Pacific basins over multi-centennial timescales.")



# ==============================================================================
# ROUTER: RENDER CURRENT PAGE
# ==============================================================================
if st.session_state["current_page"] == "🏠 Home":
    render_home_page()
elif st.session_state["current_page"] == "📊 Visualizations":
    render_visualizations_page()
elif st.session_state["current_page"] == "🤖 FloatChat AI":
    render_ai_chat_page()
elif st.session_state["current_page"] == "ℹ️ About":
    render_about_page()
