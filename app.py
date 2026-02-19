import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from scripts.database_manager import DatabaseManager
from scripts.recommender import FoodRecommender
import random

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE CONFIG
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
st.set_page_config(
    page_title="Zomato Analytics · Bangalore",
    layout="wide",
    page_icon="🔴",
    initial_sidebar_state="expanded",
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  ZOMATO/SWIGGY PREMIUM CSS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
    /* ─── GLOBAL ─── */
    *, html, body, [class*="st-"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    #MainMenu, footer, header {visibility: hidden;}

    /* White main bg */
    .stApp, [data-testid="stAppViewContainer"] {
        background: #ffffff;
    }
    .block-container {
        padding: 2rem 3rem !important;
        max-width: 1200px;
    }

    /* ─── SIDEBAR ─── */
    [data-testid="stSidebar"] {
        background: #ffffff !important;
        border-right: 1px solid #ebebeb !important;
    }
    [data-testid="stSidebar"] .block-container {
        padding: 1rem 0.8rem !important;
    }
    /* Hide the collapse arrow 'keyboard_double_arrow_left' text */
    [data-testid="stSidebar"] button[kind="header"],
    [data-testid="collapsedControl"],
    .st-emotion-cache-1gwp28j,
    [data-testid="stSidebarCollapseButton"] {
        display: none !important;
    }
    /* Also hide the top bar toggle */
    [data-testid="stSidebarNavToggle"],
    [data-testid="stSidebarNav"] {
        display: none !important;
    }

    /* Hide radio label header */
    [data-testid="stSidebar"] .stRadio > label,
    [data-testid="stSidebar"] .stRadio [data-testid="stWidgetLabel"] {
        display: none !important;
    }
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] {
        gap: 2px !important;
    }
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {
        background: transparent !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 10px 16px !important;
        margin: 0 !important;
        cursor: pointer;
        transition: all 0.15s ease;
    }
    /* HIDE the radio dot/circle */
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label > div:first-child {
        display: none !important;
    }
    [data-testid="stSidebar"] .stRadio input[type="radio"] {
        display: none !important;
    }
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label p {
        font-size: 0.9rem !important;
        font-weight: 500 !important;
        color: #3e4152 !important;
        margin: 0 !important;
    }
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:hover {
        background: #f8f8f8 !important;
    }
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label[data-checked="true"] {
        background: #fef0f0 !important;
    }
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label[data-checked="true"] p {
        color: #E23744 !important;
        font-weight: 700 !important;
    }

    /* Nav category labels */
    .nav-category {
        font-size: 0.68rem;
        font-weight: 700;
        color: #93959f;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        padding: 16px 16px 6px 16px;
        margin: 0;
    }

    /* ─── CARDS ─── */
    .z-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        border: 1px solid #e8e8e8;
        box-shadow: 0 1px 4px rgba(0,0,0,0.04);
    }
    .z-card:hover {
        box-shadow: 0 4px 16px rgba(0,0,0,0.08);
    }

    /* ─── KPI BOXES ─── */
    .z-kpi-box {
        background: #fff;
        border: 1px solid #e8e8e8;
        border-radius: 14px;
        padding: 20px 18px;
        text-align: center;
        transition: all 0.2s ease;
    }
    .z-kpi-box:hover {
        border-color: #E23744;
        box-shadow: 0 4px 12px rgba(226,55,68,0.08);
    }
    .z-kpi-val {
        font-size: 1.7rem;
        font-weight: 800;
        color: #1C1C1C;
        margin: 0;
    }
    .z-kpi-label {
        font-size: 0.72rem;
        font-weight: 600;
        color: #93959f;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin-top: 6px;
    }

    /* ─── RESTAURANT CARDS ─── */
    .resto-card {
        background: #ffffff;
        border-radius: 16px;
        overflow: hidden;
        margin-bottom: 20px;
        border: 1px solid #e8e8e8;
        transition: all 0.25s cubic-bezier(0.4,0,0.2,1);
        cursor: pointer;
    }
    .resto-card:hover {
        transform: scale(1.02);
        box-shadow: 0 8px 25px rgba(0,0,0,0.12);
    }
    .resto-banner {
        height: 140px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 3.2rem;
        position: relative;
    }
    .resto-body {
        padding: 14px 16px 16px;
    }
    .resto-name {
        font-size: 1rem;
        font-weight: 700;
        color: #1C1C1C;
        margin: 0 0 2px 0;
        line-height: 1.3;
    }
    .resto-cuisine {
        font-size: 0.8rem;
        color: #93959f;
        margin: 0 0 8px 0;
    }
    .resto-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding-top: 10px;
        border-top: 1px solid #f0f0f5;
    }
    /* Zomato green rating badge */
    .rating-pill {
        display: inline-flex;
        align-items: center;
        gap: 3px;
        padding: 3px 8px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.82rem;
        color: #fff;
    }
    .rating-green { background: #267E3E; }
    .rating-yellow { background: #DB7C38; }
    .rating-red { background: #E23744; }
    .cost-text {
        font-size: 0.85rem;
        font-weight: 600;
        color: #1C1C1C;
    }

    /* ─── SECTION HEADERS ─── */
    .section-title {
        font-size: 1.8rem;
        font-weight: 800;
        color: #1C1C1C;
        margin: 0 0 4px 0;
    }
    .section-subtitle {
        font-size: 1rem;
        color: #93959f;
        margin: 0 0 24px 0;
        font-weight: 400;
    }

    /* ─── STAT ROW ─── */
    .stat-row {
        display: flex;
        align-items: center;
        padding: 12px 0;
        border-bottom: 1px solid #f0f0f5;
    }
    .stat-row:last-child { border-bottom: none; }
    .stat-rank {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        background: #f0f0f5;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 0.8rem;
        color: #1C1C1C;
        margin-right: 14px;
        flex-shrink: 0;
    }
    .stat-name {
        flex: 1;
        font-weight: 600;
        color: #1C1C1C;
        font-size: 0.92rem;
    }
    .stat-val {
        font-weight: 700;
        color: #E23744;
        font-size: 0.92rem;
    }

    /* ─── SEARCH BAR ─── */
    .stTextInput > div > div > input {
        border-radius: 12px !important;
        border: 1px solid #e8e8e8 !important;
        padding: 12px 16px !important;
        font-size: 1rem !important;
        background: #f4f4f5 !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #E23744 !important;
        box-shadow: 0 0 0 2px rgba(226,55,68,0.12) !important;
    }

    /* ─── BUTTONS ─── */
    .stButton > button[kind="primary"] {
        background: #E23744 !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        padding: 10px 24px !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: #c82d39 !important;
    }

    /* ─── TABS ─── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        border-bottom: 2px solid #f0f0f5;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 12px 28px !important;
        font-weight: 600 !important;
        color: #93959f !important;
        border-bottom: 3px solid transparent;
    }
    .stTabs [aria-selected="true"] {
        color: #E23744 !important;
        border-bottom: 3px solid #E23744 !important;
    }

    /* ─── PLOTLY CHARTS ─── */
    .stPlotlyChart {
        border-radius: 12px;
        overflow: hidden;
    }

    /* ─── DIVIDERS ─── */
    hr {
        border-color: #f0f0f5 !important;
    }

    /* ─── DATAFRAME ─── */
    .stDataFrame {
        border-radius: 12px !important;
        overflow: hidden;
    }

    /* ─── MATCH BADGE ─── */
    .match-badge {
        background: linear-gradient(135deg, #E23744, #ff6b6b);
        color: white;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 700;
    }
    .insight-card {
        background: #fef7f7;
        border: 1px solid #fce4e4;
        border-radius: 12px;
        padding: 16px 20px;
        margin: 8px 0;
    }
    .insight-card-green {
        background: #f0faf0;
        border: 1px solid #d4edda;
        border-radius: 12px;
        padding: 16px 20px;
        margin: 8px 0;
    }
</style>
""", unsafe_allow_html=True)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  DATA LAYER (Cached)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
@st.cache_resource
def init(_v=2):
    return DatabaseManager(), FoodRecommender()

db, rec = init()

@st.cache_data
def load_data():
    return rec.get_data()

@st.cache_data
def load_cuisine_data():
    return db.run_query(
        "SELECT cuisine, COUNT(*) as count, ROUND(AVG(rating),2) as avg_rating "
        "FROM restaurants GROUP BY cuisine ORDER BY count DESC LIMIT 15"
    )

@st.cache_data
def load_area_stats():
    return rec.get_area_stats()

@st.cache_data
def load_market_gaps():
    return rec.get_market_opportunity()

@st.cache_data
def load_clusters():
    return rec.apply_clustering()

@st.cache_resource
def train_price_model():
    return rec.train_price_model()

@st.cache_data
def load_cuisine_list():
    return rec.get_data_with_cuisine()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SIDEBAR
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with st.sidebar:
    # ── Zomato Brand Logo ──
    st.markdown("""
    <div style="text-align:center; padding: 14px 0 10px 0;">
        <div style="display:inline-flex; align-items:center; gap:8px;">
            <div style="background:#E23744; width:36px; height:36px; border-radius:10px; display:flex; align-items:center; justify-content:center;">
                <span style="color:white; font-size:1.2rem; font-weight:800;">Z</span>
            </div>
            <div>
                <span style="color:#E23744; font-size:1.6rem; font-weight:800; letter-spacing:-1px;">zomato</span>
            </div>
        </div>
        <p style="color:#93959f; font-size:0.7rem; font-weight:600; margin:6px 0 0 0; letter-spacing:2px; text-transform:uppercase;">Analytics Engine</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Navigation ──
    st.markdown('<p class="nav-category">Overview</p>', unsafe_allow_html=True)
    page = st.radio("nav", [
        "📊 Dashboard",
        "🔍 Restaurant Finder",
        "🎰 Surprise Me",
    ], label_visibility="collapsed")

    st.markdown('<p class="nav-category">Intelligence</p>', unsafe_allow_html=True)
    page2 = st.radio("nav2", [
        "📈 Market Strategy",
        "🤖 AI Segments",
        "🏆 Area Rankings",
        "🧬 Cuisine DNA",
    ], label_visibility="collapsed")

    st.markdown('<p class="nav-category">AI Tools</p>', unsafe_allow_html=True)
    page3 = st.radio("nav3", [
        "🔮 Price Predictor",
        "🍽️ Similar Restaurants",
        "⚔️ Competitor Spy",
    ], label_visibility="collapsed")

    st.markdown('<p class="nav-category">More</p>', unsafe_allow_html=True)
    page4 = st.radio("nav4", [
        "📄 About",
    ], label_visibility="collapsed")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Live Data Badge ──
    st.markdown("""
    <div style="background:#f8f8f8; border:1px solid #ebebeb; border-radius:12px; padding:14px 16px; margin:0 8px;">
        <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
            <div style="width:8px; height:8px; border-radius:50%; background:#267E3E; box-shadow: 0 0 6px rgba(38,126,62,0.4);"></div>
            <span style="font-size:0.75rem; font-weight:700; color:#267E3E; text-transform:uppercase; letter-spacing:1px;">Connected</span>
        </div>
        <div style="font-size:0.8rem; color:#3e4152; font-weight:600;">Bangalore Dataset</div>
        <div style="font-size:0.72rem; color:#93959f; margin-top:2px;">41,654 restaurants · SQLite</div>
    </div>
    """, unsafe_allow_html=True)

# Determine active page from radio groups
# Only one radio can be "active" at a time, but Streamlit returns defaults for all.
# We use session_state to track which group was last clicked.
all_pages_map = {
    "nav": page, "nav2": page2, "nav3": page3, "nav4": page4
}
# Track clicks
for key, val in all_pages_map.items():
    if key not in st.session_state:
        st.session_state[key] = val

# Detect which nav group changed
active_page = "📊 Dashboard"  # default
for key, val in all_pages_map.items():
    if st.session_state.get(f"_prev_{key}") != val:
        active_page = val
        break
else:
    # No change detected, use the last known active
    active_page = st.session_state.get("_active_page", "📊 Dashboard")

# Save state
for key, val in all_pages_map.items():
    st.session_state[f"_prev_{key}"] = val
st.session_state["_active_page"] = active_page

page = active_page

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  HELPER FUNCTIONS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def kpi(label, value, accent=False):
    color = "#E23744" if accent else "#1C1C1C"
    st.markdown(f"""
    <div class="z-kpi-box">
        <div class="z-kpi-val" style="color:{color};">{value}</div>
        <div class="z-kpi-label">{label}</div>
    </div>""", unsafe_allow_html=True)

def rating_badge(r):
    if r >= 4.0:
        return f'<span class="rating-pill rating-green">{r:.1f} ★</span>'
    elif r >= 3.0:
        return f'<span class="rating-pill rating-yellow">{r:.1f} ★</span>'
    return f'<span class="rating-pill rating-red">{r:.1f} ★</span>'

def section_header(title, subtitle=""):
    st.markdown(f'<p class="section-title">{title}</p>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<p class="section-subtitle">{subtitle}</p>', unsafe_allow_html=True)

CHART_COLORS = ['#E23744', '#ff6b6b', '#267E3E', '#1C1C1C', '#93959f',
                '#fbbf24', '#6366f1', '#06b6d4', '#f97316', '#a855f7']

CHART_LAYOUT = dict(
    plot_bgcolor='#ffffff',
    paper_bgcolor='#ffffff',
    font=dict(family='Plus Jakarta Sans', color='#1C1C1C'),
    margin=dict(l=0, r=0, t=40, b=0),
)

GRADIENTS = [
    "linear-gradient(135deg, #E23744, #ff6b6b)",
    "linear-gradient(135deg, #267E3E, #4ade80)",
    "linear-gradient(135deg, #f97316, #fbbf24)",
    "linear-gradient(135deg, #6366f1, #818cf8)",
    "linear-gradient(135deg, #06b6d4, #22d3ee)",
    "linear-gradient(135deg, #a855f7, #d946ef)",
    "linear-gradient(135deg, #1C1C1C, #4a4a4a)",
    "linear-gradient(135deg, #E23744, #f97316)",
]

ICONS = ["🍕","🍔","🥘","🥗","🍣","🍰","🍜","🍛","🍩","🍹","🍲","🥪","🌮","🥙","🧁","🍱"]

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE 1: DASHBOARD
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
if page == "📊 Dashboard":
    section_header("Bangalore Market Snapshot", "Real-time analytics of the food delivery ecosystem")

    df = load_data()

    # KPI ROW
    k1, k2, k3, k4 = st.columns(4)
    with k1: kpi("Total Restaurants", f"{len(df):,}", accent=True)
    with k2: kpi("Avg Market Rating", f"{df['rating'].mean():.2f} ★")
    with k3: kpi("Median Price", f"₹{df['cost_for_two'].median():,.0f}")
    with k4: kpi("Total Reviews", f"{df['votes'].sum()/1e6:.1f}M")

    st.markdown("<br>", unsafe_allow_html=True)

    # Charts Row 1
    col_l, col_r = st.columns(2)

    with col_l:
        st.markdown("#### Top 10 Food Hubs")
        loc = df['location'].value_counts().head(10).reset_index()
        loc.columns = ['Location', 'Restaurants']
        fig1 = px.bar(loc, y='Location', x='Restaurants', orientation='h',
                      color='Restaurants', color_continuous_scale=['#fce4e4', '#E23744'])
        fig1.update_layout(**CHART_LAYOUT, coloraxis_showscale=False,
                           yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig1, use_container_width=True)

    with col_r:
        st.markdown("#### Popular Cuisines")
        cuis = load_cuisine_data().head(8)
        fig2 = px.pie(cuis, values='count', names='cuisine', hole=0.5,
                      color_discrete_sequence=CHART_COLORS)
        fig2.update_layout(**CHART_LAYOUT)
        fig2.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig2, use_container_width=True)

    # Chart Row 2
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("#### Rating Distribution")
        fig3 = px.histogram(df, x='rating', nbins=30, color_discrete_sequence=['#E23744'])
        fig3.update_layout(**CHART_LAYOUT, bargap=0.05)
        st.plotly_chart(fig3, use_container_width=True)

    with col_b:
        st.markdown("#### Price vs Quality")
        sample = df.sample(min(4000, len(df)), random_state=42)
        fig4 = px.scatter(sample, x='cost_for_two', y='rating', opacity=0.25,
                          color_discrete_sequence=['#E23744'],
                          labels={'cost_for_two': 'Cost for Two (₹)', 'rating': 'Rating'})
        fig4.update_layout(**CHART_LAYOUT)
        st.plotly_chart(fig4, use_container_width=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE 2: RESTAURANT FINDER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "🔍 Restaurant Finder":
    section_header("Discover Restaurants", "Find your next favourite meal with smart filters")

    df = load_data()

    # Filter row
    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        budget = st.slider("💰 Max Budget (for two)", 100, 6000, 1000, step=100)
    with fc2:
        areas = sorted(df['location'].dropna().unique())
        sel_areas = st.multiselect("📍 Areas", areas)
    with fc3:
        sort = st.selectbox("Sort", ["Best Rating", "Most Voted", "Cheapest First"])

    st.divider()

    # Apply filters
    mask = df['cost_for_two'] <= budget
    if sel_areas:
        mask &= df['location'].isin(sel_areas)
    filtered = df[mask].copy()

    if sort == "Best Rating":
        filtered = filtered.sort_values('rating', ascending=False)
    elif sort == "Most Voted":
        filtered = filtered.sort_values('votes', ascending=False)
    else:
        filtered = filtered.sort_values('cost_for_two', ascending=True)

    st.caption(f"**{len(filtered):,}** restaurants match your filters")

    # CARD GRID
    random.seed(42)
    show = filtered.head(15)
    cols = st.columns(3)

    for i, (_, row) in enumerate(show.iterrows()):
        c = cols[i % 3]
        bg = GRADIENTS[i % len(GRADIENTS)]
        icon = ICONS[i % len(ICONS)]
        badge = rating_badge(row['rating'])
        c.markdown(f"""
        <div class="resto-card">
            <div class="resto-banner" style="background:{bg};">{icon}</div>
            <div class="resto-body">
                <p class="resto-name">{row['name']}</p>
                <p class="resto-cuisine">📍 {row['location']}</p>
                <div class="resto-footer">
                    {badge}
                    <span class="cost-text">₹{row['cost_for_two']:,.0f} for two</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE 3: MARKET STRATEGY
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "📈 Market Strategy":
    section_header("Strategy & Site Selection", "Where should you open your next restaurant?")

    tab1, tab2 = st.tabs(["🎯 Market Gaps", "⚖️ Value Quadrant"])

    with tab1:
        opp = load_market_gaps()
        col_l, col_r = st.columns([1, 1.5])
        with col_l:
            st.markdown("#### Untapped Opportunities")
            st.caption("Areas where popular cuisines are missing or have low-quality competition.")
            st.dataframe(opp.head(20), use_container_width=True, hide_index=True)
        with col_r:
            if not opp.empty:
                fig = px.sunburst(opp, path=['reason', 'location', 'cuisine'],
                                  color='reason',
                                  color_discrete_map={
                                      'Cuisine Missing': '#E23744',
                                      'Low Quality Competition': '#1C1C1C',
                                  })
                fig.update_layout(**CHART_LAYOUT)
                st.plotly_chart(fig, use_container_width=True)

    with tab2:
        st.markdown("#### The Restaurant Quadrant")
        st.caption("**Top-left** = Value Gems · **Top-right** = Premium Elite · **Bottom-right** = Overpriced")
        df_q = load_data()
        samp = df_q.sample(min(4000, len(df_q)), random_state=42)
        fig_q = px.scatter(samp, x='cost_for_two', y='rating', hover_name='name',
                           opacity=0.3, color_discrete_sequence=['#E23744'],
                           labels={'cost_for_two': 'Cost for Two (₹)', 'rating': 'Rating'})
        fig_q.add_hline(y=df_q['rating'].mean(), line_dash="dot", line_color="#93959f",
                        annotation_text="Avg Rating")
        fig_q.add_vline(x=df_q['cost_for_two'].median(), line_dash="dot", line_color="#93959f",
                        annotation_text="Median Cost")
        fig_q.update_layout(**CHART_LAYOUT)
        st.plotly_chart(fig_q, use_container_width=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE 4: AI SEGMENTS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "🤖 AI Segments":
    section_header("ML Market Segmentation", "K-Means clustering discovers 3 natural market tiers")

    clustered = load_clusters()

    col1, col2 = st.columns([2, 1])

    with col1:
        fig_c = px.scatter(clustered.sample(min(5000, len(clustered)), random_state=42),
                           x='cost_for_two', y='rating',
                           color='segment', size='votes', hover_name='name',
                           color_discrete_map={
                               'Budget Options': '#267E3E',
                               'Standard Choice': '#f97316',
                               'Premium Experience': '#E23744',
                           },
                           labels={'cost_for_two': 'Cost for Two (₹)', 'rating': 'Rating'})
        fig_c.update_layout(**CHART_LAYOUT)
        st.plotly_chart(fig_c, use_container_width=True)

    with col2:
        st.markdown("#### Segment Profiles")
        summary = clustered.groupby('segment').agg(
            Restaurants=('name', 'count'),
            Avg_Rating=('rating', 'mean'),
            Avg_Cost=('cost_for_two', 'mean'),
        ).reset_index()
        summary['Avg_Rating'] = summary['Avg_Rating'].round(2)
        summary['Avg_Cost'] = summary['Avg_Cost'].round(0).astype(int)
        st.dataframe(summary, use_container_width=True, hide_index=True)

        # Segment pie
        seg_counts = clustered['segment'].value_counts().reset_index()
        seg_counts.columns = ['Segment', 'Count']
        fig_pie = px.pie(seg_counts, values='Count', names='Segment',
                         color='Segment', hole=0.45,
                         color_discrete_map={
                             'Budget Options': '#267E3E',
                             'Standard Choice': '#f97316',
                             'Premium Experience': '#E23744',
                         })
        fig_pie.update_layout(**CHART_LAYOUT)
        st.plotly_chart(fig_pie, use_container_width=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE 5: AREA RANKINGS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "🏆 Area Rankings":
    section_header("Area Quality Leaderboard", "Which neighborhoods have the best food scene?")

    area = load_area_stats()

    # Top 3 podium
    top3 = area.head(3)
    p1, p2, p3 = st.columns(3)
    for col, (_, r), medal in zip([p1, p2, p3], top3.iterrows(), ["🥇", "🥈", "🥉"]):
        with col:
            kpi(f"{medal} {r['location']}", f"{r['quality_score']:.2f}")

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns([1.5, 1])

    with col1:
        st.markdown("#### Quality Bubble Chart")
        fig_a = px.scatter(area.head(25), x='restaurant_count', y='rating',
                           size='votes', color='quality_score', hover_name='location',
                           color_continuous_scale=['#fce4e4', '#E23744'],
                           labels={'restaurant_count': '# Restaurants', 'rating': 'Avg Rating'})
        fig_a.update_layout(**CHART_LAYOUT)
        st.plotly_chart(fig_a, use_container_width=True)

    with col2:
        st.markdown("#### Full Rankings")
        # Styled ranking list
        for i, (_, r) in enumerate(area.head(15).iterrows()):
            st.markdown(f"""
            <div class="stat-row">
                <div class="stat-rank">{i+1}</div>
                <div class="stat-name">{r['location']}</div>
                <div class="stat-val">{r['quality_score']:.2f}</div>
            </div>
            """, unsafe_allow_html=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE 6: CUISINE DNA
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "🧬 Cuisine DNA":
    section_header("Cuisine Analytics", "Deep dive into Bangalore's food culture")

    cuis_full = load_cuisine_data()

    st.markdown("#### Top 15 Cuisines: Volume vs Quality")
    fig_bar = go.Figure()
    fig_bar.add_trace(go.Bar(name='Restaurants', x=cuis_full['cuisine'], y=cuis_full['count'],
                             marker_color='#E23744'))
    fig_bar.add_trace(go.Bar(name='Rating ×500', x=cuis_full['cuisine'],
                             y=cuis_full['avg_rating'] * 500, marker_color='#267E3E'))
    fig_bar.update_layout(barmode='group', **CHART_LAYOUT,
                          legend=dict(orientation="h", yanchor="bottom", y=1.02))
    st.plotly_chart(fig_bar, use_container_width=True)

    st.divider()

    # Cuisine Explorer
    st.markdown("#### Cuisine Explorer")
    all_cuisines_df = db.run_query("SELECT DISTINCT cuisine FROM restaurants ORDER BY cuisine")
    chosen = st.selectbox("Pick a cuisine", all_cuisines_df['cuisine'].tolist())

    if chosen:
        cdf = db.run_query(
            f"SELECT name, location, rating, cost_for_two, votes FROM restaurants WHERE cuisine = '{chosen}'"
        )
        if not cdf.empty:
            m1, m2, m3 = st.columns(3)
            with m1: kpi(f"{chosen} Restaurants", f"{len(cdf):,}", accent=True)
            with m2: kpi("Avg Rating", f"{cdf['rating'].mean():.2f} ★")
            with m3: kpi("Avg Cost", f"₹{cdf['cost_for_two'].mean():,.0f}")

            st.markdown("<br>", unsafe_allow_html=True)
            col_l, col_r = st.columns(2)
            with col_l:
                st.markdown(f"##### Top Rated {chosen}")
                st.dataframe(cdf.sort_values('rating', ascending=False).head(10),
                            use_container_width=True, hide_index=True)
            with col_r:
                st.markdown(f"##### {chosen} Price Distribution")
                fig_box = px.box(cdf, y='cost_for_two', color_discrete_sequence=['#E23744'],
                                 labels={'cost_for_two': 'Cost for Two (₹)'})
                fig_box.update_layout(**CHART_LAYOUT)
                st.plotly_chart(fig_box, use_container_width=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE 7: PRICE PREDICTOR
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "🔮 Price Predictor":
    section_header("AI Price Predictor", "Random Forest model predicts ideal pricing for your restaurant")

    model, le_cuisine, le_location, feat_cols = train_price_model()

    st.markdown("""
    <div class="insight-card-green">
        <span style="font-weight:700; color:#267E3E;">✓ Model Ready</span>
        <span style="color:#696969;"> — Random Forest (100 trees, max_depth=12) trained on 40k+ data points</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_in, col_out = st.columns([1, 1])

    with col_in:
        st.markdown("#### Configure Parameters")
        all_cuisines = sorted(le_cuisine.classes_.tolist())
        all_locations = sorted(le_location.classes_.tolist())

        sel_cuisine = st.selectbox("Cuisine Type", all_cuisines,
                                   index=all_cuisines.index('North Indian') if 'North Indian' in all_cuisines else 0)
        sel_location = st.selectbox("Location", all_locations,
                                    index=all_locations.index('Koramangala 5th Block') if 'Koramangala 5th Block' in all_locations else 0)
        sel_rating = st.slider("Expected Rating", 1.0, 5.0, 3.8, step=0.1)
        sel_votes = st.number_input("Expected Votes", min_value=0, max_value=50000, value=200, step=50)

        predict_btn = st.button("🚀 Predict Ideal Price", type="primary", use_container_width=True)

    with col_out:
        if predict_btn:
            predicted = rec.predict_price(model, le_cuisine, le_location,
                                          sel_cuisine, sel_location, sel_rating, sel_votes)

            kpi("Predicted Price (for two)", f"₹{predicted:,.0f}", accent=True)

            st.markdown("<br>", unsafe_allow_html=True)

            df_ctx = load_data()
            area_avg = df_ctx[df_ctx['location'] == sel_location]['cost_for_two'].mean()

            if predicted > area_avg * 1.2:
                st.markdown(f"""
                <div class="insight-card">
                    ⚠️ <strong>Above market</strong> — Predicted ₹{predicted:,.0f} vs area avg ₹{area_avg:,.0f}. Position as premium.
                </div>""", unsafe_allow_html=True)
            elif predicted < area_avg * 0.8:
                st.markdown(f"""
                <div class="insight-card-green">
                    💡 <strong>Value positioning</strong> — Predicted ₹{predicted:,.0f} is below area avg ₹{area_avg:,.0f}.
                </div>""", unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="insight-card-green">
                    ✅ <strong>Market aligned</strong> — ₹{predicted:,.0f} matches area avg ₹{area_avg:,.0f}.
                </div>""", unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("##### Feature Importance")
            importances = model.feature_importances_
            imp_df = pd.DataFrame({'Feature': feat_cols, 'Importance': importances}).sort_values('Importance', ascending=True)
            fig_imp = px.bar(imp_df, x='Importance', y='Feature', orientation='h',
                            color='Importance', color_continuous_scale=['#fce4e4', '#E23744'])
            fig_imp.update_layout(**CHART_LAYOUT, coloraxis_showscale=False)
            st.plotly_chart(fig_imp, use_container_width=True)
        else:
            st.markdown("""
            <div style="text-align:center; padding: 60px 20px; color:#93959f;">
                <div style="font-size:3rem; margin-bottom:12px;">🔮</div>
                <div style="font-size:1.1rem; font-weight:600;">Configure & Click Predict</div>
                <div style="font-size:0.85rem; margin-top:6px;">The model considers cuisine, location, rating, and votes</div>
            </div>
            """, unsafe_allow_html=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE 8: SIMILAR RESTAURANTS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "🍽️ Similar Restaurants":
    section_header("Find Similar Restaurants", "Cosine similarity on standardized feature vectors")

    search_name = st.text_input("🔎 Type a restaurant name", placeholder="e.g. Jalsa, Empire, Truffles...")

    if search_name:
        with st.spinner("Computing similarity matrix..."):
            similar = rec.find_similar(search_name, top_n=8)

        if similar.empty:
            st.error(f"No restaurant found matching '{search_name}'.")
        else:
            st.markdown(f"**{len(similar)} similar restaurants found**")
            st.markdown("<br>", unsafe_allow_html=True)

            for i, (_, row) in enumerate(similar.iterrows()):
                badge = rating_badge(row['rating'])
                st.markdown(f"""
                <div class="z-card" style="padding:16px 20px; display:flex; align-items:center; gap:16px;">
                    <div style="flex:1;">
                        <span style="font-weight:700; font-size:1rem; color:#1C1C1C;">{row['name']}</span>
                        <span style="color:#93959f; font-size:0.85rem; margin-left:8px;">📍 {row['location']}</span>
                    </div>
                    <div>{badge}</div>
                    <div style="font-weight:600; color:#1C1C1C;">₹{row['cost_for_two']:,.0f}</div>
                    <div><span class="match-badge">{row['similarity_pct']}% match</span></div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align:center; padding: 60px 20px; color:#93959f;">
            <div style="font-size:3rem; margin-bottom:12px;">🍽️</div>
            <div style="font-size:1.1rem; font-weight:600;">Search for any restaurant</div>
            <div style="font-size:0.85rem; margin-top:6px;">We'll find the most similar options using AI</div>
        </div>
        """, unsafe_allow_html=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE 9: COMPETITOR SPY
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "⚔️ Competitor Spy":
    section_header("Competitor Intelligence", "Analyze any restaurant's competitive landscape")

    spy_name = st.text_input("🔎 Restaurant Name", placeholder="e.g. Meghana Foods, A2B, Empire...")

    if spy_name:
        with st.spinner("Scanning market..."):
            comp_df, target_info = rec.get_competitors(spy_name)

        if not target_info:
            st.error(f"No restaurant found matching '{spy_name}'.")
        else:
            # Target profile
            st.markdown("#### 🎯 Target Profile")
            tc1, tc2, tc3, tc4 = st.columns(4)
            with tc1: kpi("Restaurant", target_info['name'])
            with tc2: kpi("Rating", f"{target_info['rating']:.1f} ★")
            with tc3: kpi("Price", f"₹{target_info['cost']:,.0f}")
            with tc4: kpi("Votes", f"{int(target_info['votes']):,}")

            st.caption(f"📍 {target_info['location']} · 🍽️ {target_info['cuisine']}")

            st.divider()

            if comp_df.empty:
                st.warning("No direct competitors found (same area + same cuisine).")
            else:
                st.markdown(f"#### ⚔️ {len(comp_df)} Direct Competitors")

                col_t, col_c = st.columns([1.5, 1])

                with col_t:
                    display_comp = comp_df.copy()
                    display_comp.columns = ['Name', 'Rating', 'Cost ₹', 'Votes', 'Price Diff ₹', 'Rating Diff']
                    display_comp['Rating Diff'] = display_comp['Rating Diff'].round(2)
                    display_comp['Price Diff ₹'] = display_comp['Price Diff ₹'].round(0).astype(int)
                    st.dataframe(display_comp, use_container_width=True, hide_index=True)

                with col_c:
                    fig_comp = px.scatter(comp_df, x='cost_for_two', y='rating',
                                         hover_name='name', size='votes',
                                         color_discrete_sequence=['#6366f1'],
                                         labels={'cost_for_two': 'Cost (₹)', 'rating': 'Rating'})
                    fig_comp.add_trace(go.Scatter(
                        x=[target_info['cost']], y=[target_info['rating']],
                        mode='markers+text', text=['YOU'],
                        textposition='top center',
                        marker=dict(color='#E23744', size=18, symbol='star'),
                        name='Target'
                    ))
                    fig_comp.update_layout(**CHART_LAYOUT)
                    st.plotly_chart(fig_comp, use_container_width=True)

                # Insights
                avg_r = comp_df['rating'].mean()
                avg_c = comp_df['cost_for_two'].mean()
                st.divider()
                st.markdown("#### 📋 Competitive Insights")

                if target_info['rating'] > avg_r:
                    st.markdown(f"""<div class="insight-card-green">✅ <strong>Rating Advantage</strong> — You ({target_info['rating']:.1f}) beat the avg competition ({avg_r:.1f})</div>""", unsafe_allow_html=True)
                else:
                    st.markdown(f"""<div class="insight-card">⚠️ <strong>Rating Gap</strong> — You ({target_info['rating']:.1f}) are below competition avg ({avg_r:.1f})</div>""", unsafe_allow_html=True)

                if target_info['cost'] < avg_c:
                    st.markdown(f"""<div class="insight-card-green">✅ <strong>Price Advantage</strong> — ₹{avg_c - target_info['cost']:,.0f} cheaper than competitors</div>""", unsafe_allow_html=True)
                else:
                    st.markdown(f"""<div class="insight-card">💰 <strong>Premium Pricing</strong> — ₹{target_info['cost'] - avg_c:,.0f} above competitor average</div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align:center; padding: 60px 20px; color:#93959f;">
            <div style="font-size:3rem; margin-bottom:12px;">⚔️</div>
            <div style="font-size:1.1rem; font-weight:600;">Enter a restaurant to spy on its competition</div>
            <div style="font-size:0.85rem; margin-top:6px;">See how it stacks up against rivals in the same area</div>
        </div>
        """, unsafe_allow_html=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE 10: SURPRISE ME
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "🎰 Surprise Me":
    section_header("Surprise Me! + Quick Search", "Feeling lucky? Let AI pick for you.")

    tab1, tab2 = st.tabs(["🎲 Random Pick", "🔎 Quick Search"])

    with tab1:
        col_f, col_b = st.columns([2, 1])
        with col_f:
            min_r = st.slider("Minimum Rating", 3.0, 5.0, 4.0, step=0.1, key="sr")
            max_c = st.slider("Max Budget", 200, 5000, 1500, step=100, key="sc")
        with col_b:
            st.markdown("<br><br>", unsafe_allow_html=True)
            go_btn = st.button("🎲 Surprise Me!", type="primary", use_container_width=True)

        if go_btn:
            df_s = load_data()
            pool = df_s[(df_s['rating'] >= min_r) & (df_s['cost_for_two'] <= max_c)]
            if pool.empty:
                st.error("No matches. Try relaxing filters.")
            else:
                pick = pool.sample(1).iloc[0]
                st.divider()
                badge = rating_badge(pick['rating'])
                bg = random.choice(GRADIENTS)
                icon = random.choice(ICONS)

                st.markdown(f"""
                <div style="max-width:400px; margin:0 auto;">
                    <div class="resto-card">
                        <div class="resto-banner" style="background:{bg}; height:180px; font-size:4rem;">{icon}</div>
                        <div class="resto-body">
                            <p class="resto-name" style="font-size:1.2rem;">{pick['name']}</p>
                            <p class="resto-cuisine">📍 {pick['location']}</p>
                            <div class="resto-footer">
                                {badge}
                                <span class="cost-text">₹{pick['cost_for_two']:,.0f} for two</span>
                            </div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.balloons()

    with tab2:
        query = st.text_input("🔎 Search", placeholder="Type any restaurant name...")
        if query and len(query) >= 2:
            df_q = load_data()
            results = df_q[df_q['name'].str.lower().str.contains(query.lower(), na=False)]
            if results.empty:
                st.warning(f"No results for '{query}'.")
            else:
                st.caption(f"**{len(results)}** result(s)")
                display = results[['name', 'location', 'rating', 'cost_for_two', 'votes']].copy()
                display.columns = ['Restaurant', 'Location', 'Rating', 'Cost (₹)', 'Votes']
                st.dataframe(display.head(25), use_container_width=True, hide_index=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE 11: ABOUT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "📄 About":
    section_header("Project Architecture", "Built as a professional-grade data science portfolio project")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 🛠️ Technology Stack")
        st.markdown("""
        | Layer | Technology |
        |-------|-----------|
        | **Data Store** | SQLite |
        | **Processing** | Pandas, NumPy |
        | **Machine Learning** | Scikit-learn (K-Means, Random Forest) |
        | **Similarity Engine** | Cosine Similarity |
        | **Visualization** | Plotly |
        | **Frontend** | Streamlit |
        | **Dataset** | Zomato Bangalore (40k+) |
        """)

    with col2:
        st.markdown("#### 💡 Key Innovations")
        st.markdown("""
        - **Cuisine Normalization** — Exploded multi-valued columns into relational model
        - **Market Gap Analysis** — Cross-referencing cuisines × locations
        - **Bayesian Quality Scoring** — Balances rating with volume
        - **K-Means Segmentation** — Unsupervised market tier discovery
        - **Price Prediction** — Random Forest regressor for pricing intelligence
        - **Content-Based Recommendations** — Cosine similarity engine
        - **Competitive Intelligence** — Automated rival analysis
        """)

    st.divider()

    st.markdown("""
    <div style="background:linear-gradient(135deg, #E23744, #ff6b6b); border-radius:16px; padding:32px; color:white; text-align:center;">
        <div style="font-size:1.4rem; font-weight:800; margin-bottom:8px;">This isn't just a dashboard — it's a Decision Support System</div>
        <div style="font-size:0.95rem; opacity:0.9;">
            40k+ messy records → Cleaned → Analyzed → ML-Powered → Business-Ready Intelligence
        </div>
    </div>
    """, unsafe_allow_html=True)
