"""Adamanture — IoT Data Logger Market Intelligence dashboard.

Run: streamlit run src/dashboard/app.py
"""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.dashboard import data
from src.dashboard.bootstrap import bootstrap

# ---------- Page config ----------
st.set_page_config(
    page_title="Adamanture · Market Intelligence",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def _run_bootstrap() -> dict:
    """Ensure schema exists and seed the DB from raw batches if empty.

    Runs once per Streamlit worker (cache_resource). Idempotent — the ingest
    pipeline dedupes by (company, model_number) for hardware and by `name`
    for software, so re-runs never create duplicates.
    """
    return bootstrap()


_schema = _run_bootstrap()

# ---------- Design system ----------
PRIMARY = "#1E3A8A"       # deep indigo
PRIMARY_LIGHT = "#3B82F6"  # bright blue
ACCENT = "#06B6D4"         # cyan
SUCCESS = "#10B981"
WARNING = "#F59E0B"
DANGER = "#EF4444"
NEUTRAL = "#64748B"
BG_SOFT = "#F8FAFC"
BORDER = "#E2E8F0"
TEXT_DARK = "#0F172A"

PLOT_SEQ = [PRIMARY, PRIMARY_LIGHT, ACCENT, SUCCESS, WARNING, "#8B5CF6", "#EC4899", NEUTRAL]

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    /* Hide only the Streamlit menu + footer + deploy button.
       NEVER hide the whole header — it contains the sidebar reopen arrow
       (data-testid="collapsedControl"); hiding it traps the sidebar closed. */
    #MainMenu {{ visibility: hidden; }}
    footer {{ visibility: hidden; }}
    .stDeployButton {{ display: none; }}
    header[data-testid="stHeader"] {{
        background: transparent;
        height: 2.5rem;
    }}
    /* Make the sidebar toggle clearly visible on any background */
    [data-testid="collapsedControl"] {{
        background: {PRIMARY};
        color: white !important;
        border-radius: 0 8px 8px 0;
        box-shadow: 0 4px 12px -2px rgba(30,58,138,0.4);
        padding: 0.3rem 0.5rem;
        top: 0.75rem !important;
        z-index: 999;
    }}
    [data-testid="collapsedControl"] svg {{ fill: white; color: white; }}
    [data-testid="collapsedControl"]:hover {{ background: {PRIMARY_LIGHT}; }}

    /* Main container padding */
    .block-container {{
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }}

    /* Sidebar */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%);
    }}
    section[data-testid="stSidebar"] * {{ color: #E2E8F0 !important; }}
    section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {{ color: #FFFFFF !important; }}
    section[data-testid="stSidebar"] [data-testid="stRadio"] label {{
        padding: 0.4rem 0.6rem;
        border-radius: 6px;
        transition: background 0.15s;
    }}
    section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {{
        background: rgba(255,255,255,0.05);
    }}

    /* Hero header */
    .hero {{
        background: linear-gradient(135deg, {PRIMARY} 0%, {PRIMARY_LIGHT} 60%, {ACCENT} 100%);
        padding: 1.5rem 2rem;
        border-radius: 14px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -10px rgba(30,58,138,0.4);
    }}
    .hero-title {{
        font-size: 1.75rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.02em;
    }}
    .hero-sub {{
        font-size: 0.95rem;
        opacity: 0.9;
        margin-top: 0.3rem;
    }}
    .hero-meta {{
        display: flex;
        gap: 1.5rem;
        margin-top: 0.75rem;
        font-size: 0.8rem;
        opacity: 0.85;
    }}

    /* KPI cards */
    .kpi {{
        background: white;
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 1.1rem 1.2rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
        height: 100%;
    }}
    .kpi:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 20px -8px rgba(30,58,138,0.25);
    }}
    .kpi-label {{
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: {NEUTRAL};
        font-weight: 600;
    }}
    .kpi-value {{
        font-size: 1.9rem;
        font-weight: 800;
        color: {TEXT_DARK};
        line-height: 1.1;
        margin-top: 0.4rem;
    }}
    .kpi-foot {{
        font-size: 0.75rem;
        color: {NEUTRAL};
        margin-top: 0.3rem;
    }}
    .kpi-accent {{
        display: inline-block;
        width: 36px;
        height: 4px;
        background: {PRIMARY_LIGHT};
        border-radius: 2px;
        margin-bottom: 0.6rem;
    }}
    .kpi-accent.cyan {{ background: {ACCENT}; }}
    .kpi-accent.green {{ background: {SUCCESS}; }}
    .kpi-accent.amber {{ background: {WARNING}; }}

    /* Section heading */
    .section-title {{
        font-size: 1.35rem;
        font-weight: 700;
        color: {TEXT_DARK};
        margin: 1.5rem 0 0.75rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid {BORDER};
    }}

    /* Badges */
    .badge {{
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.02em;
    }}
    .badge-high {{ background: #DCFCE7; color: #15803D; }}
    .badge-medium {{ background: #FEF3C7; color: #B45309; }}
    .badge-low {{ background: #FEE2E2; color: #B91C1C; }}
    .badge-info {{ background: #DBEAFE; color: #1D4ED8; }}
    .badge-neutral {{ background: #F1F5F9; color: #475569; }}

    /* Cards */
    .card {{
        background: white;
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        transition: box-shadow 0.15s;
    }}
    .card:hover {{ box-shadow: 0 8px 24px -10px rgba(15,23,42,0.15); }}
    .card-title {{
        font-size: 1.05rem;
        font-weight: 700;
        color: {TEXT_DARK};
        margin-bottom: 0.3rem;
    }}
    .card-meta {{
        font-size: 0.78rem;
        color: {NEUTRAL};
        margin-bottom: 0.8rem;
    }}
    .card-body {{ font-size: 0.9rem; color: #334155; line-height: 1.55; }}
    .opp-tag {{
        display: inline-block;
        margin-top: 0.75rem;
        padding: 0.75rem 1rem;
        background: linear-gradient(90deg, #EFF6FF 0%, #ECFEFF 100%);
        border-left: 3px solid {PRIMARY_LIGHT};
        border-radius: 6px;
        font-size: 0.88rem;
        color: {TEXT_DARK};
    }}

    /* Dataframe polish */
    [data-testid="stDataFrame"] {{
        border: 1px solid {BORDER};
        border-radius: 10px;
        overflow: hidden;
    }}

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 0.4rem;
        border-bottom: 2px solid {BORDER};
    }}
    .stTabs [data-baseweb="tab"] {{
        padding: 0.6rem 1rem;
        border-radius: 8px 8px 0 0;
        font-weight: 600;
        font-size: 0.9rem;
    }}
    .stTabs [aria-selected="true"] {{
        background: {BG_SOFT};
        color: {PRIMARY} !important;
    }}

    /* Metric fallback */
    [data-testid="stMetricValue"] {{ font-size: 1.7rem; font-weight: 800; }}

    /* Buttons */
    .stDownloadButton button, .stButton button {{
        background: {PRIMARY};
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.45rem 1rem;
        transition: all 0.15s;
    }}
    .stDownloadButton button:hover, .stButton button:hover {{
        background: {PRIMARY_LIGHT};
        transform: translateY(-1px);
        box-shadow: 0 4px 12px -2px rgba(59,130,246,0.4);
    }}

    .footer-note {{
        text-align: center;
        color: {NEUTRAL};
        font-size: 0.78rem;
        margin-top: 2.5rem;
        padding-top: 1rem;
        border-top: 1px solid {BORDER};
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Helpers ----------

def kpi_card(label: str, value, foot: str = "", accent: str = ""):
    acc_class = f"kpi-accent {accent}".strip()
    st.markdown(
        f"""<div class="kpi"><div class="{acc_class}"></div>
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-foot">{foot}</div></div>""",
        unsafe_allow_html=True,
    )


def badge(text: str, kind: str = "neutral") -> str:
    return f'<span class="badge badge-{kind}">{text}</span>'


def confidence_badge(c: str) -> str:
    c = (c or "").lower()
    if c == "high":
        return badge("HIGH", "high")
    if c == "medium":
        return badge("MED", "medium")
    if c == "low":
        return badge("LOW", "low")
    if c == "unavailable":
        return badge("N/A", "neutral")
    return badge(c.upper() or "—", "neutral")


def _bool_icon(v):
    if v is True:
        return "✓"
    if v is False:
        return "·"
    return "—"


def _plotly_defaults(fig):
    fig.update_layout(
        font=dict(family="Inter, sans-serif", size=12, color=TEXT_DARK),
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=10, r=10, t=40, b=10),
        colorway=PLOT_SEQ,
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Inter"),
    )
    fig.update_xaxes(gridcolor="#F1F5F9", zeroline=False)
    fig.update_yaxes(gridcolor="#F1F5F9", zeroline=False)
    return fig


def download_csv(df: pd.DataFrame, filename: str, label: str = "Download CSV"):
    if df is None or df.empty:
        return
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(label, csv, file_name=filename, mime="text/csv",
                       use_container_width=False)


# ---------- Sidebar ----------

st.sidebar.markdown(
    f"""
    <div style='padding: 0.5rem 0 1rem 0;'>
        <div style='font-size: 1.4rem; font-weight: 800; letter-spacing: -0.02em;'>
            ◆ Adamanture
        </div>
        <div style='font-size: 0.78rem; opacity: 0.7; margin-top: 0.15rem;'>
            IoT Data Logger · Market Intelligence
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

section = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Hardware comparison",
        "Software comparison",
        "Market opportunities",
        "Customer research",
        "Research sources",
    ],
    index=0,
    label_visibility="collapsed",
)

st.sidebar.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
st.sidebar.markdown("---")

# Live counts in sidebar — wrapped so any DB failure shows a clear message
# instead of a raw SQLAlchemy stack trace on every page.
try:
    _counts = data.overview_counts()
except Exception as exc:
    st.error(
        f"**Database error.** Could not read from `{_schema.get('database_url', '?')}`.\n\n"
        f"`{type(exc).__name__}: {exc}`\n\n"
        "Check that the path is reachable from the running process and that "
        "the schema has been initialised (`python -m src.db.init`)."
    )
    st.stop()

_ingest = _schema.get("ingest_summary", {})
if _schema.get("tables_created") and _ingest.get("files"):
    st.success(
        f"Fresh deployment initialised: created "
        f"{len(_schema['tables_created'])} tables and ingested "
        f"{_ingest.get('persisted', 0)} records from "
        f"{_ingest.get('files', 0)} evidence batches."
    )
elif _schema.get("tables_created"):
    st.info(
        f"Schema tables created on this host: "
        f"**{', '.join(_schema['tables_created'][:8])}"
        + ("…" if len(_schema['tables_created']) > 8 else "")
        + "**. If counts show zero, load data via `python -m src.pipeline.run ingest ...`."
    )
st.sidebar.markdown(
    f"""
    <div style='font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.08em;
                opacity: 0.6; margin-bottom: 0.5rem;'>Database</div>
    <div style='display: flex; justify-content: space-between; font-size: 0.85rem; padding: 0.2rem 0;'>
        <span style='opacity: 0.75;'>Products</span><b>{_counts['hardware_products']}</b></div>
    <div style='display: flex; justify-content: space-between; font-size: 0.85rem; padding: 0.2rem 0;'>
        <span style='opacity: 0.75;'>Platforms</span><b>{_counts['software_platforms']}</b></div>
    <div style='display: flex; justify-content: space-between; font-size: 0.85rem; padding: 0.2rem 0;'>
        <span style='opacity: 0.75;'>Sources</span><b>{_counts['sources']}</b></div>
    <div style='display: flex; justify-content: space-between; font-size: 0.85rem; padding: 0.2rem 0;'>
        <span style='opacity: 0.75;'>Evidence claims</span><b>{_counts['evidence']}</b></div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Evidence-backed research. Missing specs are shown as unavailable, never guessed."
)
st.sidebar.caption(f"Loaded {datetime.now().strftime('%Y-%m-%d %H:%M')}")


# ---------- Hero header ----------

def hero(title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-title">{title}</div>
            <div class="hero-sub">{subtitle}</div>
            <div class="hero-meta">
                <span>◆ {_counts['hardware_products']} hardware products</span>
                <span>◆ {_counts['software_platforms']} software platforms</span>
                <span>◆ {_counts['evidence']} evidence claims</span>
                <span>◆ {_counts['sources']} sources</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------- Overview ----------

def view_overview():
    hero(
        "Market Intelligence Overview",
        "Product-market fit analysis for Adamanture's IoT Data Logger — hardware, software and industry coverage.",
    )

    # KPI row 1
    cols = st.columns(4)
    with cols[0]:
        kpi_card("Manufacturers", _counts["manufacturers"], "Hardware vendors tracked", "")
    with cols[1]:
        kpi_card("Hardware products", _counts["hardware_products"], "Data loggers compared", "cyan")
    with cols[2]:
        kpi_card("Software platforms", _counts["software_platforms"], "IoT clouds compared", "green")
    with cols[3]:
        kpi_card("Pricing records", _counts["pricing_records"], "Across HW + SW", "amber")

    # KPI row 2
    cols = st.columns(4)
    with cols[0]:
        kpi_card("Sources", _counts["sources"], "Traceable URLs", "")
    with cols[1]:
        kpi_card("Evidence claims", _counts["evidence"], "Field-level with confidence", "cyan")
    with cols[2]:
        kpi_card("Industries", _counts["industries"], "Target segments", "green")
    with cols[3]:
        kpi_card("Market gaps", _counts["market_gaps"], "Opportunities identified", "amber")

    st.markdown("<div class='section-title'>Coverage & provenance</div>", unsafe_allow_html=True)

    c1, c2 = st.columns([1, 1])
    with c1:
        conf = data.evidence_confidence_breakdown()
        if not conf.empty:
            fig = px.pie(
                conf, values="count", names="confidence", hole=0.55,
                color="confidence",
                color_discrete_map={
                    "high": SUCCESS, "medium": WARNING, "low": DANGER,
                    "unavailable": NEUTRAL,
                },
            )
            fig.update_traces(textinfo="percent+label", pull=[0.02] * len(conf))
            fig.update_layout(title="Evidence confidence distribution",
                              showlegend=True, height=330)
            st.plotly_chart(_plotly_defaults(fig), use_container_width=True)
        else:
            st.info("No evidence claims yet.")

    with c2:
        tgt = data.evidence_by_target_table()
        if not tgt.empty:
            fig = px.bar(
                tgt.sort_values("count"), x="count", y="target_table", orientation="h",
                text="count",
            )
            fig.update_traces(marker_color=PRIMARY_LIGHT, textposition="outside")
            fig.update_layout(title="Evidence by target table",
                              xaxis_title="Claims", yaxis_title="", height=330)
            st.plotly_chart(_plotly_defaults(fig), use_container_width=True)

    st.markdown("<div class='section-title'>Research runs</div>", unsafe_allow_html=True)
    df = data.runs_df()
    if df.empty:
        st.info("No research runs recorded yet.")
    else:
        st.dataframe(
            df, use_container_width=True, hide_index=True,
            column_config={
                "status": st.column_config.TextColumn("Status"),
                "discovered": st.column_config.NumberColumn("Discovered", format="%d"),
                "persisted": st.column_config.NumberColumn("Persisted", format="%d"),
                "errors": st.column_config.NumberColumn("Errors", format="%d"),
            },
        )

    st.markdown("<div class='section-title'>What this platform does</div>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    for col, (icon, title, body) in zip([c1, c2, c3], [
        ("◆", "Evidence-backed", "Every spec carries a source URL and a High/Medium/Low confidence tag. Nothing guessed."),
        ("◆", "Side-by-side comparison", "Hardware channels, sensors, protocols and pricing in one normalized schema across 30+ vendors."),
        ("◆", "Gap synthesis", "Market opportunities surfaced from feature/price distributions with concrete Adamanture product recommendations."),
    ]):
        with col:
            st.markdown(
                f"""<div class="card"><div class="card-title">{icon} {title}</div>
                <div class="card-body">{body}</div></div>""",
                unsafe_allow_html=True,
            )


# ---------- Hardware ----------

def view_hardware():
    hero(
        "Hardware comparison",
        "Normalized specs across industrial data loggers — channels, sensors, protocols, pricing.",
    )

    df = data.hardware_df()
    if df.empty:
        st.info("No hardware products yet.")
        return

    # --- Sidebar filters ---
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Hardware filters**")
    companies = sorted(df["company"].dropna().unique())
    f_company = st.sidebar.multiselect("Manufacturer", companies, default=[])
    countries = sorted(df["country"].dropna().unique())
    f_country = st.sidebar.multiselect("Country", countries, default=[])
    max_ch = int(df["analog_in"].dropna().max()) if df["analog_in"].notna().any() else 0
    f_ch = st.sidebar.slider("Min analog channels", 0, max(1, max_ch), 0)

    cc1, cc2 = st.sidebar.columns(2)
    f_420 = cc1.checkbox("4-20 mA")
    f_rtd = cc2.checkbox("RTD")
    cc3, cc4 = st.sidebar.columns(2)
    f_tc = cc3.checkbox("Thermocouple")
    f_mqtt = cc4.checkbox("MQTT")

    mask = pd.Series([True] * len(df))
    if f_company:
        mask &= df["company"].isin(f_company)
    if f_country:
        mask &= df["country"].isin(f_country)
    if f_ch > 0:
        mask &= df["analog_in"].fillna(0) >= f_ch
    if f_420:
        mask &= df["4-20mA"] == True  # noqa: E712
    if f_rtd:
        mask &= df["RTD"] == True
    if f_tc:
        mask &= df["Thermocouple"] == True
    if f_mqtt:
        mask &= df["MQTT"] == True

    sub = df[mask].copy()

    # --- Summary KPIs ---
    cols = st.columns(4)
    with cols[0]:
        kpi_card("Matching products", len(sub), f"of {len(df)} total", "")
    with cols[1]:
        kpi_card("Avg analog channels",
                 f"{sub['analog_in'].dropna().mean():.1f}" if sub["analog_in"].notna().any() else "—",
                 "Across matches", "cyan")
    with cols[2]:
        mqtt_pct = (sub["MQTT"] == True).sum() / len(sub) * 100 if len(sub) else 0
        kpi_card("Native MQTT", f"{mqtt_pct:.0f}%", "Share of matches", "green")
    with cols[3]:
        rs485_pct = (sub["RS485"] == True).sum() / len(sub) * 100 if len(sub) else 0
        kpi_card("RS-485 bus", f"{rs485_pct:.0f}%", "Share of matches", "amber")

    tabs = st.tabs(["Comparison", "Connectivity", "Sensors", "Channels", "Pricing", "Links"])

    with tabs[0]:
        cols_show = [
            "company", "model_number", "name", "country",
            "analog_in", "4-20mA", "0-10V", "RTD", "Thermocouple",
            "RS485", "Modbus RTU", "Modbus TCP", "MQTT", "Ethernet", "WiFi", "4G", "USB",
            "resolution_bits", "sample_rate_hz", "local_storage_mb",
            "isolation", "power", "temp_c",
        ]
        cols_show = [c for c in cols_show if c in sub.columns]
        bool_cols = ["4-20mA", "0-10V", "RTD", "Thermocouple", "RS485", "Modbus RTU",
                     "Modbus TCP", "MQTT", "Ethernet", "WiFi", "4G", "USB"]
        display = sub[cols_show].copy()
        for b in bool_cols:
            if b in display.columns:
                display[b] = display[b].map(_bool_icon)
        st.dataframe(display, use_container_width=True, hide_index=True, height=460)
        download_csv(sub, "adamanture_hardware.csv", "⬇ Download hardware CSV")

    with tabs[1]:
        cov = data.hardware_connectivity_coverage()
        if cov.empty:
            st.info("No connectivity data yet.")
        else:
            fig = px.bar(cov, x="pct", y="protocol", orientation="h",
                         text=cov["pct"].astype(str) + "%",
                         hover_data={"supported": True, "total": True, "pct": False})
            fig.update_traces(marker_color=PRIMARY_LIGHT, textposition="outside")
            fig.update_layout(
                title=f"Protocol support across {int(cov['total'].iloc[0])} products",
                xaxis_title="% of products supporting", yaxis_title="", height=430,
                xaxis=dict(range=[0, 110]),
            )
            st.plotly_chart(_plotly_defaults(fig), use_container_width=True)

    with tabs[2]:
        sc = data.hardware_sensor_coverage()
        if sc.empty:
            st.info("No sensor data yet.")
        else:
            fig = px.bar(sc, x="pct", y="sensor", orientation="h",
                         text=sc["pct"].astype(str) + "%")
            fig.update_traces(marker_color=ACCENT, textposition="outside")
            fig.update_layout(
                title=f"Sensor input support across {int(sc['total'].iloc[0])} products",
                xaxis_title="% supporting", yaxis_title="", height=330,
                xaxis=dict(range=[0, 110]),
            )
            st.plotly_chart(_plotly_defaults(fig), use_container_width=True)

        cc = data.hardware_country_counts()
        if not cc.empty:
            fig2 = px.bar(cc.sort_values("count"), x="count", y="country",
                          orientation="h", text="count")
            fig2.update_traces(marker_color=PRIMARY, textposition="outside")
            fig2.update_layout(title="Vendors by country", height=330,
                               xaxis_title="Products", yaxis_title="")
            st.plotly_chart(_plotly_defaults(fig2), use_container_width=True)

    with tabs[3]:
        ch = data.hardware_channel_distribution()
        if ch.empty:
            st.info("No channel counts captured.")
        else:
            ch["label"] = ch["company"] + " · " + ch["model_number"].astype(str)
            fig = px.bar(ch, x="analog_in", y="label", orientation="h", text="analog_in",
                         color="analog_in", color_continuous_scale="Blues")
            fig.update_traces(textposition="outside")
            fig.update_layout(title="Analog input channels per product",
                              xaxis_title="Channels", yaxis_title="",
                              height=max(300, 32 * len(ch)),
                              coloraxis_showscale=False)
            st.plotly_chart(_plotly_defaults(fig), use_container_width=True)

    with tabs[4]:
        pdf = data.hardware_pricing_df()
        if pdf.empty:
            st.info("No pricing records captured.")
        else:
            st.dataframe(pdf, use_container_width=True, hide_index=True,
                         column_config={"source_url": st.column_config.LinkColumn("Source"),
                                        "price": st.column_config.NumberColumn("Price",
                                                                                format="$ %.2f")})
            st.caption("Prices as listed on vendor pages at research time. Some vendors require a quote (MOQ/region/options).")
            download_csv(pdf, "adamanture_hardware_pricing.csv", "⬇ Download pricing CSV")

    with tabs[5]:
        link_rows = sub[["company", "model_number", "product_url", "datasheet_url"]].copy()
        link_rows = link_rows.fillna("")
        st.dataframe(
            link_rows, use_container_width=True, hide_index=True,
            column_config={
                "product_url": st.column_config.LinkColumn("Product page"),
                "datasheet_url": st.column_config.LinkColumn("Datasheet"),
            },
        )


# ---------- Software ----------

def view_software():
    hero(
        "Software comparison",
        "IoT platforms benchmarked on features, hosting, licensing and pricing.",
    )

    df = data.software_df()
    if df.empty:
        st.info("No software platforms yet.")
        return

    c1, c2, c3 = st.columns(3)
    cats = sorted(df["category"].dropna().unique())
    f_cat = c1.multiselect("Category", cats, default=cats)
    host = sorted(df["hosting"].dropna().unique())
    f_host = c2.multiselect("Hosting", host, default=host)
    f_os = c3.selectbox("Open source", ["All", "Yes", "No"])

    sub = df.copy()
    if f_cat:
        sub = sub[sub["category"].isin(f_cat)]
    if f_host:
        sub = sub[sub["hosting"].isin(f_host)]
    if f_os == "Yes":
        sub = sub[sub["open_source"] == True]
    elif f_os == "No":
        sub = sub[sub["open_source"] == False]

    cols = st.columns(4)
    with cols[0]:
        kpi_card("Matching platforms", len(sub), f"of {len(df)} total")
    with cols[1]:
        os_count = (sub["open_source"] == True).sum()
        kpi_card("Open source", os_count, f"{os_count/len(sub)*100:.0f}% of matches" if len(sub) else "", "green")
    with cols[2]:
        mqtt_count = (sub["MQTT"] == True).sum() if "MQTT" in sub.columns else 0
        kpi_card("MQTT native", mqtt_count, "platforms", "cyan")
    with cols[3]:
        kpi_card("Cloud + self-host", int(sub["hosting"].isin(["cloud", "self-hosted", "both"]).sum()),
                 "deployment options", "amber")

    tabs = st.tabs(["Comparison", "Feature coverage", "Pricing"])

    with tabs[0]:
        bool_cols = ["device_mgmt", "dashboards", "alerts", "automation", "analytics",
                     "REST API", "MQTT", "Modbus", "OTA", "multi_tenant", "white_label"]
        display = sub.copy()
        for b in bool_cols:
            if b in display.columns:
                display[b] = display[b].map(_bool_icon)
        cols_show = ["name", "vendor", "category", "hosting", "open_source"] + bool_cols
        cols_show = [c for c in cols_show if c in display.columns]
        st.dataframe(display[cols_show], use_container_width=True, hide_index=True, height=400)
        download_csv(sub, "adamanture_software.csv", "⬇ Download software CSV")

    with tabs[1]:
        mat = data.software_feature_matrix()
        if mat.empty:
            st.info("No feature data yet.")
        else:
            mat_show = mat.loc[mat.index.isin(sub["name"])]
            if mat_show.empty:
                st.info("No matches for current filters.")
            else:
                fig = px.imshow(
                    mat_show.T,
                    labels=dict(x="Platform", y="Feature", color="Supported"),
                    color_continuous_scale=[[0, "#F1F5F9"], [0.5, "#CBD5E1"], [1, PRIMARY_LIGHT]],
                    aspect="auto",
                )
                fig.update_layout(
                    title="Feature coverage heatmap",
                    height=max(360, 30 * len(mat_show.columns)),
                    coloraxis_showscale=False,
                )
                fig.update_xaxes(tickangle=-30)
                st.plotly_chart(_plotly_defaults(fig), use_container_width=True)

    with tabs[2]:
        pdf = data.software_pricing_df()
        if pdf.empty:
            st.info("No pricing records captured.")
        else:
            pdf = pdf.sort_values(["platform", "price"], na_position="last")
            st.dataframe(
                pdf, use_container_width=True, hide_index=True,
                column_config={
                    "source_url": st.column_config.LinkColumn("Source"),
                    "price": st.column_config.NumberColumn("Price", format="%.4f"),
                },
            )
            st.caption(
                "Hyperscaler (AWS/Azure) prices are usage-metered — the price column shows unit rate "
                "for the named component. Empty = contact-sales."
            )
            download_csv(pdf, "adamanture_software_pricing.csv", "⬇ Download pricing CSV")

            priced = pdf.dropna(subset=["price"])
            if not priced.empty:
                fig = px.scatter(
                    priced, x="platform", y="price", color="billing_period",
                    hover_data=["tier_name", "currency", "notes"],
                    size_max=15,
                )
                fig.update_traces(marker=dict(size=12, line=dict(width=1, color="white")))
                fig.update_layout(title="Pricing landscape", height=380,
                                  xaxis_title="", yaxis_title="Price")
                fig.update_xaxes(tickangle=-30)
                st.plotly_chart(_plotly_defaults(fig), use_container_width=True)


# ---------- Market opportunities ----------

def view_opportunities():
    hero(
        "Market opportunities",
        "Evidence-driven gaps and Adamanture product recommendations.",
    )

    df = data.market_gaps_df()
    if df.empty:
        st.info(
            "No market gap rows yet. Gaps are synthesized once there is enough research coverage."
        )
        return

    pc = data.market_gap_priority_counts()
    cols = st.columns(4)
    with cols[0]:
        kpi_card("Gaps identified", len(df), "Across categories")
    with cols[1]:
        p1 = int(pc[pc["priority"] == "1"]["count"].sum()) if not pc.empty else 0
        kpi_card("Top-priority (P1)", p1, "Flagship candidates", "green")
    with cols[2]:
        cats = df["category"].nunique()
        kpi_card("Categories", cats, "hardware · software · business", "cyan")
    with cols[3]:
        high_ev = (df["evidence_strength"].str.lower() == "high").sum() if "evidence_strength" in df.columns else 0
        kpi_card("High-evidence", high_ev, "well-supported gaps", "amber")

    st.markdown("<div class='section-title'>Opportunities ranked by priority</div>",
                unsafe_allow_html=True)

    search = st.text_input("Filter by keyword", "", placeholder="e.g. MQTT, pricing, 4-20mA")
    cat_filter = st.multiselect("Category",
                                sorted(df["category"].dropna().unique()),
                                default=sorted(df["category"].dropna().unique()))

    view = df.copy()
    if search:
        s = search.lower()
        view = view[
            view.apply(lambda r: s in str(r.get("title", "")).lower()
                       or s in str(r.get("description", "")).lower()
                       or s in str(r.get("adamanture_opportunity", "")).lower(),
                       axis=1)
        ]
    if cat_filter:
        view = view[view["category"].isin(cat_filter)]

    st.caption(f"{len(view)} of {len(df)} opportunities match")

    def _ev_badge(v):
        v = (v or "").lower()
        if v == "high":
            return badge("HIGH EVIDENCE", "high")
        if v == "medium":
            return badge("MED EVIDENCE", "medium")
        if v == "low":
            return badge("LOW EVIDENCE", "low")
        return badge("—", "neutral")

    def _pri_badge(v):
        try:
            n = int(v)
        except (TypeError, ValueError):
            return badge("P?", "neutral")
        if n == 1:
            return badge("P1", "high")
        if n == 2:
            return badge("P2", "info")
        return badge(f"P{n}", "neutral")

    for _, row in view.sort_values("priority").iterrows():
        opp_html = ""
        if row.get("adamanture_opportunity"):
            opp_html = f"<div class='opp-tag'><b>For Adamanture:</b> {row['adamanture_opportunity']}</div>"
        st.markdown(
            f"""
            <div class="card">
                <div style='display:flex; justify-content:space-between; align-items:flex-start; gap:1rem;'>
                    <div>
                        <div class="card-title">{row['title']}</div>
                        <div class="card-meta">
                            {_pri_badge(row.get('priority'))}
                            &nbsp; {_ev_badge(row.get('evidence_strength'))}
                            &nbsp; {badge(row.get('category', '—'), 'info')}
                        </div>
                    </div>
                </div>
                <div class="card-body">{row.get('description', '')}</div>
                {opp_html}
            </div>
            """,
            unsafe_allow_html=True,
        )


# ---------- Customer research ----------

def view_customer_research():
    hero(
        "Customer research",
        "Industry targets and primary research pipeline.",
    )

    cols = st.columns(4)
    with cols[0]:
        kpi_card("Target industries", _counts["industries"], "Segments defined")
    with cols[1]:
        kpi_card("Interviews scheduled", 0, "Phase 2 target: 8-12", "amber")
    with cols[2]:
        kpi_card("Interviews completed", 0, "Primary research pending", "amber")
    with cols[3]:
        kpi_card("Segments covered", 0, "Of 7 industries", "amber")

    st.markdown("<div class='section-title'>Target industries</div>", unsafe_allow_html=True)
    idf = data.industries_df()
    if idf.empty:
        st.info(
            "No industries seeded. Run `python -m src.research.synthesis` to seed them."
        )
    else:
        cols = st.columns(2)
        for i, (_, row) in enumerate(idf.iterrows()):
            with cols[i % 2]:
                st.markdown(
                    f"""
                    <div class="card">
                        <div class="card-title">◆ {row['name'].title()}</div>
                        <div class="card-body">{row.get('description') or 'Target segment — primary research pending.'}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.markdown("<div class='section-title'>Interview plan</div>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="card">
            <div class="card-body">
                <b>Phase 2 plan:</b> 8-12 structured interviews across the 7 target industries.
                <br><br>
                <b>Core questions:</b>
                <ul style='margin-top: 0.3rem;'>
                    <li>Current data-logging workflow and pain points</li>
                    <li>Channel count, sensor mix and sampling needs</li>
                    <li>Connectivity constraints (cellular availability, on-prem requirements)</li>
                    <li>Budget range per site; preferred OpEx vs CapEx</li>
                    <li>Must-have integrations (ERP, SCADA, LIMS)</li>
                    <li>Compliance concerns (FDA 21 CFR Part 11, HACCP, GxP, GLP)</li>
                </ul>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------- Sources ----------

def view_sources():
    hero(
        "Research sources & evidence",
        "Every product spec is traceable to a URL with confidence tag and timestamp.",
    )

    sdf = data.sources_df()
    edf = data.evidence_df()

    cols = st.columns(4)
    with cols[0]:
        kpi_card("Total sources", len(sdf), "URLs captured")
    with cols[1]:
        kpi_card("Evidence claims", len(edf), "Field-level", "cyan")
    with cols[2]:
        high = (edf["confidence"] == "high").sum() if not edf.empty else 0
        kpi_card("High-confidence", high, f"{high/len(edf)*100:.0f}% of claims" if len(edf) else "", "green")
    with cols[3]:
        kinds = sdf["kind"].nunique() if not sdf.empty else 0
        kpi_card("Source types", kinds, "datasheet · page · pdf", "amber")

    tabs = st.tabs(["Sources", "Evidence claims"])

    with tabs[0]:
        if sdf.empty:
            st.info("No sources yet.")
        else:
            search = st.text_input("Search sources", "", placeholder="url or title…")
            view = sdf.copy()
            if search:
                s = search.lower()
                view = view[view.apply(lambda r: s in str(r.get("url", "")).lower()
                                       or s in str(r.get("title", "")).lower(), axis=1)]
            st.dataframe(
                view, use_container_width=True, hide_index=True,
                column_config={"url": st.column_config.LinkColumn("URL")},
            )
            download_csv(sdf, "adamanture_sources.csv", "⬇ Download sources CSV")

    with tabs[1]:
        if edf.empty:
            st.info("No evidence claims yet.")
            return
        c1, c2 = st.columns(2)
        conf = sorted(edf["confidence"].dropna().unique()) if "confidence" in edf.columns else []
        f_conf = c1.multiselect("Confidence", conf, default=conf)
        tgt = sorted(edf["target_table"].dropna().unique())
        f_tgt = c2.multiselect("Target table", tgt, default=tgt)
        sub = edf.copy()
        if f_conf:
            sub = sub[sub["confidence"].isin(f_conf)]
        if f_tgt:
            sub = sub[sub["target_table"].isin(f_tgt)]
        st.caption(f"{len(sub)} of {len(edf)} claims")
        st.dataframe(
            sub, use_container_width=True, hide_index=True, height=520,
            column_config={"source_url": st.column_config.LinkColumn("Source")},
        )
        download_csv(sub, "adamanture_evidence.csv", "⬇ Download evidence CSV")


# ---------- Router ----------

views = {
    "Overview": view_overview,
    "Hardware comparison": view_hardware,
    "Software comparison": view_software,
    "Market opportunities": view_opportunities,
    "Customer research": view_customer_research,
    "Research sources": view_sources,
}
views[section]()

# ---------- Footer ----------
st.markdown(
    """
    <div class="footer-note">
        Adamanture Market Intelligence · Evidence-backed · Built with Claude Code + Streamlit + Plotly
    </div>
    """,
    unsafe_allow_html=True,
)
