"""
BookScraper Pro — Streamlit Dashboard
Sources: Open Library · Project Gutenberg
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from datetime import datetime

from scraper import scrape_books, CSV_PATH
from analyze import get_stats, top5_bottom5, top_subjects, predict_trend

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="BookScraper Pro",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Theme tokens ──────────────────────────────────────────────────────────────
ACCENT   = "#6C63FF"
ACCENT2  = "#F7B731"
DARK     = "#0E1117"
CARD_BG  = "#1A1D2E"
BORDER   = "#2D3158"
TEXT     = "#E8EAF6"
SUBTEXT  = "#9E9EBD"
SUCCESS  = "#00E676"
DANGER   = "#FF5370"

PALETTE = [ACCENT, ACCENT2, "#00E5FF", "#FF6B6B", "#A8E063", "#FD7014",
           "#C471ED", "#12c2e9", "#f64f59", "#43CEA2"]

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@500;700&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
    background: {DARK};
    color: {TEXT};
}}
.stApp {{ background: {DARK}; }}

/* ── Sidebar ── */
[data-testid="stSidebar"] {{
    background: {CARD_BG} !important;
    border-right: 1px solid {BORDER} !important;
}}
[data-testid="stSidebar"] * {{ color: {TEXT} !important; }}

/* ── Buttons ── */
.stButton > button {{
    background: linear-gradient(135deg, {ACCENT}, #9C59D1) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    padding: 10px 20px !important;
    transition: transform .15s, box-shadow .15s !important;
    animation: none !important;
}}
.stButton > button:hover {{
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(108,99,255,.4) !important;
}}

/* ── Metric cards ── */
[data-testid="metric-container"] {{
    background: {CARD_BG} !important;
    border: 1px solid {BORDER} !important;
    border-radius: 14px !important;
    padding: 16px !important;
}}
[data-testid="metric-container"] label {{ color: {SUBTEXT} !important; }}
[data-testid="metric-container"] [data-testid="stMetricValue"] {{
    color: {TEXT} !important; font-size: 28px !important; font-weight: 700 !important;
}}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {{ gap: 6px; border-bottom: 1px solid {BORDER}; }}
.stTabs [data-baseweb="tab"] {{
    background: transparent !important;
    border-radius: 8px 8px 0 0 !important;
    color: {SUBTEXT} !important;
    padding: 10px 20px !important;
    font-weight: 500 !important;
    border-bottom: 2px solid transparent !important;
}}
.stTabs [aria-selected="true"] {{
    color: {ACCENT} !important;
    border-bottom-color: {ACCENT} !important;
    background: rgba(108,99,255,.08) !important;
}}

/* ── Inputs ── */
.stTextInput input, .stSelectbox > div, .stMultiselect > div {{
    background: {CARD_BG} !important;
    border: 1px solid {BORDER} !important;
    border-radius: 8px !important;
    color: {TEXT} !important;
}}
.stSlider .st-bk {{ background: {ACCENT}; }}

/* ── DataFrames ── */
.stDataFrame {{ border-radius: 12px; overflow: hidden; border: 1px solid {BORDER}; }}
.stDataFrame th {{ background: {CARD_BG} !important; color: {SUBTEXT} !important; }}
.stDataFrame td {{ color: {TEXT} !important; background: {DARK} !important; }}

/* ── Alerts ── */
.stAlert {{ background: {CARD_BG} !important; border: 1px solid {BORDER} !important; border-radius: 10px !important; }}

/* ── Divider ── */
hr {{ border-color: {BORDER} !important; }}

/* ── Stat card ── */
.stat-card {{
    background: {CARD_BG};
    border: 1px solid {BORDER};
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 12px;
    transition: border-color .2s;
}}
.stat-card:hover {{ border-color: {ACCENT}; }}
.stat-card .label {{ color: {SUBTEXT}; font-size: 13px; font-weight: 500; margin-bottom: 4px; }}
.stat-card .value {{ color: {TEXT}; font-size: 26px; font-weight: 700; }}

/* ── Book card ── */
.book-card {{
    background: {CARD_BG};
    border: 1px solid {BORDER};
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 10px;
    border-left: 4px solid {ACCENT};
    transition: transform .15s, box-shadow .15s;
}}
.book-card:hover {{ transform: translateX(4px); box-shadow: 0 4px 20px rgba(108,99,255,.2); }}
.book-card .btitle {{ font-weight: 600; font-size: 15px; color: {TEXT}; }}
.book-card .bauthor {{ color: {SUBTEXT}; font-size: 13px; margin-top: 4px; }}
.book-card .bmeta {{ color: {ACCENT2}; font-size: 12px; margin-top: 6px; }}

/* ── Hero ── */
.hero {{
    background: linear-gradient(135deg, rgba(108,99,255,.15), rgba(247,183,49,.08));
    border: 1px solid {BORDER};
    border-radius: 20px;
    padding: 36px 40px;
    margin-bottom: 28px;
}}
.hero h1 {{
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.8rem;
    font-weight: 700;
    background: linear-gradient(135deg, {ACCENT}, {ACCENT2});
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 8px 0;
}}
.hero p {{ color: {SUBTEXT}; font-size: 16px; margin: 0; }}

/* ── Badge ── */
.badge {{
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 600;
    margin-right: 6px;
}}
.badge-purple {{ background: rgba(108,99,255,.2); color: {ACCENT}; border: 1px solid {ACCENT}; }}
.badge-gold   {{ background: rgba(247,183,49,.2);  color: {ACCENT2}; border: 1px solid {ACCENT2}; }}
.badge-green  {{ background: rgba(0,230,118,.15);  color: {SUCCESS}; border: 1px solid {SUCCESS}; }}
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def plotly_layout(fig, title=""):
    fig.update_layout(
        title=dict(text=title, font=dict(color=TEXT, size=16, family="Inter")),
        plot_bgcolor=CARD_BG,
        paper_bgcolor=CARD_BG,
        font=dict(color=TEXT, family="Inter"),
        xaxis=dict(gridcolor=BORDER, linecolor=BORDER, showgrid=True),
        yaxis=dict(gridcolor=BORDER, linecolor=BORDER, showgrid=True),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=TEXT)),
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


def load_data() -> pd.DataFrame:
    if os.path.exists(CSV_PATH) and os.path.getsize(CSV_PATH) > 10:
        df = pd.read_csv(CSV_PATH)
        for col in ("publish_year", "rating"):
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")
        return df
    return pd.DataFrame()


# ── Hero header ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>BookScraper Pro</h1>
  <p>Scrape · Analyse · Predict — Open Library &amp; Project Gutenberg</p>
</div>
""", unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"<h2 style='color:{ACCENT};font-family:Space Grotesk;'>Controls</h2>", unsafe_allow_html=True)

    source = st.selectbox(
        "Data source",
        ["openlibrary", "gutenberg"],
        format_func=lambda x: "Open Library" if x == "openlibrary" else "Project Gutenberg",
    )

    max_books = st.slider("Target books", 200, 1500, 1000, step=100)

    scrape_clicked = st.button("Scrape Now", use_container_width=True)

    st.divider()
    st.markdown(f"<h3 style='color:{SUBTEXT};font-size:14px;'>FILTERS</h3>", unsafe_allow_html=True)

    df_sidebar = load_data()
    year_min, year_max = 1000, datetime.now().year
    if not df_sidebar.empty and "publish_year" in df_sidebar.columns:
        yr = df_sidebar["publish_year"].dropna()
        if not yr.empty:
            year_min, year_max = int(yr.min()), int(yr.max())

    year_range = st.slider("Publish year", year_min, year_max, (max(year_min, 1800), year_max))

    rating_min = st.slider("Min rating", 0.0, 5.0, 0.0, 0.5)

    subjects_available = []
    if not df_sidebar.empty and "subject" in df_sidebar.columns:
        subjects_available = sorted(df_sidebar["subject"].dropna().unique().tolist())

    genre_filter = st.multiselect("Genres", options=subjects_available, placeholder="All genres")

    st.divider()
    st.markdown(f"""
    <div style='font-size:12px;color:{SUBTEXT};'>
    <b style='color:{TEXT};'>Source info</b><br><br>
    <span class='badge badge-purple'>Open Library</span> 40M+ works<br><br>
    <span class='badge badge-gold'>Gutenberg</span> 70K+ classics<br><br>
    Respects <code>robots.txt</code> · Rate-limited
    </div>
    """, unsafe_allow_html=True)


# ── Scrape action ─────────────────────────────────────────────────────────────
if scrape_clicked:
    bar_placeholder = st.empty()
    status_placeholder = st.empty()
    progress_bar = bar_placeholder.progress(0)

    def progress_cb(done, total):
        pct = min(done / total, 1.0)
        progress_bar.progress(pct)
        status_placeholder.markdown(
            f"<p style='color:{SUBTEXT};font-size:13px;'>Scraped <b style='color:{TEXT};'>{done}</b> / {total} books…</p>",
            unsafe_allow_html=True,
        )

    with st.spinner("Scraping in progress — please wait…"):
        df_fresh = scrape_books(source=source, max_books=max_books, progress_cb=progress_cb)

    bar_placeholder.empty()
    status_placeholder.empty()

    if df_fresh.empty:
        st.error("No books scraped. Check network / source availability.")
    else:
        st.success(f"Scraped **{len(df_fresh):,}** books from **{source}**!")


# ── Load & filter data ────────────────────────────────────────────────────────
df = load_data()

if df.empty:
    st.markdown(f"""
    <div class='stat-card' style='text-align:center;padding:48px;'>
      <div style='font-size:64px;'></div>
      <div class='value' style='font-size:22px;margin-top:12px;'>No data yet</div>
      <div class='label' style='margin-top:8px;'>Click <b>Scrape Now</b> in the sidebar to get started.</div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# apply filters
dff = df.copy()
if "publish_year" in dff.columns:
    mask = dff["publish_year"].isna() | (
        (dff["publish_year"] >= year_range[0]) & (dff["publish_year"] <= year_range[1])
    )
    dff = dff[mask]
if "rating" in dff.columns:
    dff = dff[dff["rating"] >= rating_min]
if genre_filter and "subject" in dff.columns:
    dff = dff[dff["subject"].isin(genre_filter)]


# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_home, tab_viz, tab_ranks, tab_predict = st.tabs(
    ["Home", "Visualisations", "Rankings", "AI Prediction"]
)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — HOME
# ══════════════════════════════════════════════════════════════════════════════
with tab_home:
    stats = get_stats(dff)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Books", f"{stats['total']:,}")
    c2.metric("Oldest year", stats["min_year"] or "—")
    c3.metric("Newest year", stats["max_year"] or "—")
    c4.metric("Mean year", f"{stats['mean_year']:.0f}" if stats["mean_year"] else "—")
    c5.metric("Avg rating", f"{stats['avg_rating']:.2f}" if stats["avg_rating"] else "—")

    st.divider()

    col_l, col_r = st.columns([2, 1])

    with col_l:
        st.markdown(f"<h3 style='color:{TEXT};'>Browse Books</h3>", unsafe_allow_html=True)
        search = st.text_input("", placeholder="Search by title or author…", label_visibility="collapsed")
        df_show = dff.copy()
        if search:
            mask = (
                df_show["title"].str.contains(search, case=False, na=False) |
                df_show["author"].str.contains(search, case=False, na=False)
            )
            df_show = df_show[mask]

        show_cols = [c for c in ["title", "author", "subject", "publish_year", "rating", "source"] if c in df_show.columns]
        st.dataframe(
            df_show[show_cols].head(50),
            use_container_width=True,
            column_config={
                "title": "Title",
                "author": "Author",
                "subject": "Genre",
                "publish_year": st.column_config.NumberColumn("Year", format="%d"),
                "rating": st.column_config.NumberColumn("Rating", format="%.1f"),
                "source": "Source",
            },
            hide_index=True,
        )

    with col_r:
        st.markdown(f"<h3 style='color:{TEXT};'>Top Genres</h3>", unsafe_allow_html=True)
        if "subject" in dff.columns:
            top_s = top_subjects(dff, 8)
            for _, row in top_s.iterrows():
                cnt = row.iloc[1]
                subj = row.iloc[0]
                st.markdown(f"""
                <div class='book-card'>
                  <div class='btitle'>{subj}</div>
                  <div class='bmeta'>{int(cnt):,} books</div>
                </div>
                """, unsafe_allow_html=True)

    st.divider()
    csv_dl = dff.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Export filtered data (CSV)",
        data=csv_dl,
        file_name=f"books_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv",
    )


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — VISUALISATIONS
# ══════════════════════════════════════════════════════════════════════════════
with tab_viz:
    st.markdown(f"<h3 style='color:{TEXT};'>Data Visualisations</h3>", unsafe_allow_html=True)

    # Row 1
    col1, col2 = st.columns(2)

    with col1:
        if "publish_year" in dff.columns:
            fig = px.histogram(
                dff.dropna(subset=["publish_year"]),
                x="publish_year", nbins=60,
                color_discrete_sequence=[ACCENT],
                labels={"publish_year": "Publish Year", "count": "Books"},
            )
            plotly_layout(fig, "Publication Year Distribution")
            fig.update_traces(marker_line_color=DARK, marker_line_width=0.5)
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        if "subject" in dff.columns:
            top_s = top_subjects(dff, 10)
            fig = px.pie(
                top_s,
                values=top_s.columns[1],
                names=top_s.columns[0],
                color_discrete_sequence=PALETTE,
                hole=0.45,
            )
            plotly_layout(fig, "Genre Distribution")
            fig.update_traces(textposition="none", textinfo="none")
            st.plotly_chart(fig, use_container_width=True)

    # Row 2
    col3, col4 = st.columns(2)

    with col3:
        if "subject" in dff.columns:
            top_s = top_subjects(dff, 12)
            fig = px.bar(
                top_s,
                x=top_s.columns[1],
                y=top_s.columns[0],
                orientation="h",
                color=top_s.columns[1],
                color_continuous_scale=[[0, ACCENT], [1, ACCENT2]],
                labels={top_s.columns[1]: "Count", top_s.columns[0]: "Genre"},
            )
            plotly_layout(fig, "Top Genres (bar)")
            fig.update_layout(coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig, use_container_width=True)

    with col4:
        if "rating" in dff.columns:
            fig = px.histogram(
                dff, x="rating", nbins=20,
                color_discrete_sequence=[ACCENT2],
                labels={"rating": "Rating", "count": "Books"},
            )
            plotly_layout(fig, "Rating Distribution")
            fig.update_traces(marker_line_color=DARK, marker_line_width=0.5)
            st.plotly_chart(fig, use_container_width=True)

    # Row 3 — scatter
    if "publish_year" in dff.columns and "rating" in dff.columns and "subject" in dff.columns:
        _scatter_base = dff.dropna(subset=["publish_year", "rating"])
        sample = _scatter_base.sample(min(1000, len(_scatter_base)), random_state=42)
        fig = px.scatter(
            sample, x="publish_year", y="rating",
            color="subject",
            hover_data=["title", "author"],
            color_discrete_sequence=PALETTE,
            opacity=0.7,
            labels={"publish_year": "Year", "rating": "Rating"},
        )
        plotly_layout(fig, "Year vs. Rating (sample of 1000)")
        st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — RANKINGS
# ══════════════════════════════════════════════════════════════════════════════
with tab_ranks:
    st.markdown(f"<h3 style='color:{TEXT};'>Book Rankings</h3>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    oldest, newest = top5_bottom5(dff)

    with c1:
        st.markdown(f"<h4 style='color:{ACCENT2};'>Top 5 Oldest</h4>", unsafe_allow_html=True)
        show_cols = [c for c in ["title", "author", "publish_year", "subject"] if c in oldest.columns]
        st.dataframe(oldest[show_cols], use_container_width=True, hide_index=True)

    with c2:
        st.markdown(f"<h4 style='color:{ACCENT};'>Top 5 Newest</h4>", unsafe_allow_html=True)
        show_cols = [c for c in ["title", "author", "publish_year", "subject"] if c in newest.columns]
        st.dataframe(newest[show_cols], use_container_width=True, hide_index=True)

    st.divider()

    # Top rated
    if "rating" in dff.columns:
        st.markdown(f"<h4 style='color:{SUCCESS};'>Top 10 Highest Rated</h4>", unsafe_allow_html=True)
        cols = [c for c in ["title", "author", "rating", "publish_year", "subject"] if c in dff.columns]
        top_rated = dff.nlargest(10, "rating")[cols].reset_index(drop=True)

        for _, row in top_rated.iterrows():
            stars = "*" * int(round(row.get("rating", 0)))
            yr = int(row["publish_year"]) if pd.notna(row.get("publish_year")) else "?"
            st.markdown(f"""
            <div class='book-card'>
              <div class='btitle'>{row['title']}</div>
              <div class='bauthor'> {row.get('author','Unknown')}</div>
              <div class='bmeta'>{stars} {row.get('rating','?')} &nbsp;|&nbsp;  {yr} &nbsp;|&nbsp;  {row.get('subject','—')}</div>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    # Detailed stats
    stats = get_stats(dff)
    st.markdown(f"<h4 style='color:{TEXT};'>Detailed Statistics</h4>", unsafe_allow_html=True)
    sc1, sc2, sc3, sc4 = st.columns(4)
    sc1.metric("Min Year", stats["min_year"] or "—")
    sc2.metric("Max Year", stats["max_year"] or "—")
    sc3.metric("Mean Year", f"{stats['mean_year']:.0f}" if stats["mean_year"] else "—")
    sc4.metric("Median Year", f"{stats['median_year']:.0f}" if stats["median_year"] else "—")


# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — AI PREDICTION
# ══════════════════════════════════════════════════════════════════════════════
with tab_predict:
    st.markdown(f"<h3 style='color:{TEXT};'>AI Trend Prediction</h3>", unsafe_allow_html=True)
    st.markdown(f"<p style='color:{SUBTEXT};'>Uses Prophet (if installed) or LinearRegression to forecast book-count trends by decade.</p>", unsafe_allow_html=True)

    periods = st.slider("Forecast periods (decades)", 2, 10, 5)

    with st.spinner("Running prediction model…"):
        forecast = predict_trend(dff, periods=periods)

    if forecast.empty:
        st.warning("Not enough data to run prediction (need at least 10 books with publish years).")
    else:
        split_idx = len(forecast) - periods
        hist_df = forecast.iloc[:split_idx]
        pred_df = forecast.iloc[split_idx:]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=hist_df["ds"], y=hist_df["yhat"],
            mode="lines+markers", name="Historical",
            line=dict(color=ACCENT, width=2),
            marker=dict(size=6),
        ))
        fig.add_trace(go.Scatter(
            x=pred_df["ds"], y=pred_df["yhat"],
            mode="lines+markers", name="Forecast",
            line=dict(color=ACCENT2, width=2, dash="dot"),
            marker=dict(size=8, symbol="diamond"),
        ))
        fig.add_vrect(
            x0=pred_df["ds"].iloc[0], x1=pred_df["ds"].iloc[-1],
            fillcolor=ACCENT2, opacity=0.05,
            line_width=0, annotation_text="Forecast zone",
            annotation_font_color=ACCENT2,
        )
        plotly_layout(fig, "Book Count Trend by Decade (Historical + Forecast)")
        fig.update_layout(legend=dict(orientation="h", y=1.1))
        st.plotly_chart(fig, use_container_width=True)

        st.markdown(f"<h4 style='color:{TEXT};'>Forecast Table</h4>", unsafe_allow_html=True)
        pred_show = pred_df.copy()
        pred_show["ds"] = pred_show["ds"].dt.year
        pred_show.columns = ["Decade", "Predicted Book Count"]
        st.dataframe(pred_show, use_container_width=True, hide_index=True)

        # Model info
        try:
            from prophet import Prophet  # type: ignore
            model_name = "Meta Prophet"
        except Exception:
            model_name = "Scikit-learn LinearRegression"

        st.markdown(f"""
        <div class='stat-card'>
          <div class='label'>Model used</div>
          <div class='value' style='font-size:18px;'>{model_name}</div>
          <div class='label' style='margin-top:8px;'>Training samples: {len(hist_df)} decades</div>
        </div>
        """, unsafe_allow_html=True)