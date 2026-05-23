import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
import os
from datetime import datetime
from utils.twin_engine import (
    load_twin_state, get_condition_colour, get_condition_bg,
    get_severity_colour, get_defect_colour,
    compute_maintenance_priority, generate_maintenance_recommendations,
    compute_defect_trends, days_until, format_coordinates
)

st.set_page_config(
    page_title="Infrastructure Digital Twin",
    page_icon="🌉",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Styling ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .stApp { background-color: #f8fafc; }
    [data-testid="stSidebar"] { background-color: #1F3863; }
    [data-testid="stSidebar"] * { color: #c8d8e8 !important; }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 { color: #ffffff !important; }

    .twin-header {
        background: linear-gradient(135deg, #1F3863 0%, #2c5282 100%);
        padding: 24px 32px;
        border-radius: 8px;
        margin-bottom: 24px;
        color: white;
    }
    .twin-title { font-size: 1.8rem; font-weight: 800; color: #ffffff; margin: 0; }
    .twin-subtitle { font-size: 0.9rem; color: #90cdf4; margin-top: 4px; }
    .twin-meta { font-size: 0.75rem; color: #63b3ed; margin-top: 8px; font-family: monospace; }

    .metric-card {
        background: white;
        border-radius: 8px;
        padding: 16px 20px;
        border: 1px solid #e2e8f0;
        border-top: 3px solid #1F3863;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    .metric-label { font-size: 0.65rem; color: #718096; letter-spacing: 0.12em; text-transform: uppercase; margin-bottom: 6px; font-weight: 600; }
    .metric-value { font-size: 1.8rem; font-weight: 800; color: #1F3863; }
    .metric-unit  { font-size: 0.7rem; color: #a0aec0; margin-top: 2px; }

    .element-card {
        background: white;
        border-radius: 8px;
        padding: 14px 18px;
        border: 1px solid #e2e8f0;
        margin: 6px 0;
        box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    }
    .element-name { font-size: 0.95rem; font-weight: 700; color: #2d3748; }
    .element-type { font-size: 0.7rem; color: #718096; text-transform: uppercase; letter-spacing: 0.1em; }

    .defect-pill {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 600;
        margin: 2px;
        color: white;
    }
    .alert-card {
        background: #fff5f5;
        border: 1px solid #fed7d7;
        border-left: 4px solid #e53e3e;
        border-radius: 6px;
        padding: 12px 16px;
        margin: 6px 0;
    }
    .section-title {
        font-size: 0.7rem;
        font-weight: 700;
        color: #1F3863;
        letter-spacing: 0.15em;
        text-transform: uppercase;
        border-bottom: 2px solid #e2e8f0;
        padding-bottom: 6px;
        margin: 20px 0 12px 0;
    }
    .footer { font-size: 0.7rem; color: #a0aec0; text-align: center; margin-top: 2rem; }
</style>
""", unsafe_allow_html=True)

PLOTLY_CLEAN = dict(
    paper_bgcolor="white",
    plot_bgcolor="#f8fafc",
    font=dict(family="Arial", color="#2d3748", size=11),
    margin=dict(l=40, r=20, t=50, b=40),
)

# ── Load Data ─────────────────────────────────────────────────────────────────
if not os.path.exists("data/twin_state.json"):
    st.error("Twin state not found. Run: python generate_twin_data.py")
    st.stop()

twin = load_twin_state()
bridge    = twin["bridge"]
elements  = twin["elements"]
inspections = twin["inspections"]
alerts    = twin["alerts"]
summary   = twin["summary"]

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## STRUCTURE PROJECT")
    st.markdown("### Asset Digital Twin")
    st.markdown("---")

    st.markdown(f"**{bridge['name']}**")
    st.caption(f"ID: {bridge['id']}")
    st.caption(f"Type: {bridge['type']}")
    st.caption(f"Built: {bridge['built']}")
    st.caption(f"Operator: {bridge['operator']}")
    st.markdown("---")

    view = st.radio("View", [
        "Asset Overview",
        "Element Detail",
        "Defect Inventory",
        "Maintenance Planning",
        "Inspection History",
        "Export Twin State"
    ])

    st.markdown("---")
    st.caption(f"Last updated: {summary['last_updated'][:10]}")
    st.caption("Source: UAV-YOLOv8 Inspection")
    st.caption("Pipeline: STRUCTURE EU Project")

# ── Header ────────────────────────────────────────────────────────────────────
overall_score = summary["overall_score"]
score_colour  = get_condition_colour(overall_score)

st.markdown(f"""
<div class="twin-header">
    <div class="twin-title">🌉 {bridge['name']} — Digital Twin</div>
    <div class="twin-subtitle">AI-Enabled Infrastructure Inspection and Asset Lifecycle Management | EU STRUCTURE Project</div>
    <div class="twin-meta">
        ASSET: {bridge['id']} &nbsp;|&nbsp;
        SPANS: {bridge['spans']} &nbsp;|&nbsp;
        LENGTH: {bridge['total_length_m']}m &nbsp;|&nbsp;
        STRUCTURE NO: {bridge['structure_id']} &nbsp;|&nbsp;
        SESSION: {datetime.now().strftime('%Y-%m-%dT%H:%M')}
    </div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# VIEW 1 — ASSET OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
if view == "Asset Overview":

    st.markdown('<div class="section-title">Overall Asset Condition</div>', unsafe_allow_html=True)

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    cards = [
        ("Overall Score",    f"{overall_score}",           "/100"),
        ("Total Elements",   summary["total_elements"],    ""),
        ("Active Defects",   summary["open_defects"],      "open"),
        ("Critical Defects", summary["critical_defects"],  ""),
        ("Maintenance Due",  summary["elements_maintenance_due"], "elements"),
        ("Active Alerts",    summary["active_alerts"],     ""),
    ]
    for col, (label, value, unit) in zip([c1,c2,c3,c4,c5,c6], cards):
        col.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-unit">{unit}</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">Alerts</div>', unsafe_allow_html=True)
    if alerts:
        for alert in alerts:
            st.markdown(f"""
            <div class="alert-card">
                <strong style="color:#e53e3e;">{alert['severity']}</strong>
                <span style="color:#2d3748; font-weight:600; margin-left:12px;">{alert['element']}</span>
                <span style="color:#718096; font-size:0.85rem; margin-left:8px;">{alert['message']}</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("No active alerts.")

    st.markdown('<div class="section-title">Element Condition Overview</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])

    with col1:
        elem_names  = [e["name"] for e in elements]
        elem_scores = [e["condition_score"] for e in elements]
        elem_colours = [get_condition_colour(s) for s in elem_scores]

        fig_bar = go.Figure(go.Bar(
            x=elem_scores,
            y=elem_names,
            orientation="h",
            marker_color=elem_colours,
            text=[f"{s} — {e['condition_label']}" for s, e in zip(elem_scores, elements)],
            textposition="inside",
            textfont=dict(color="white", size=11),
        ))
        fig_bar.update_layout(
            **PLOTLY_CLEAN,
            height=420,
            xaxis=dict(range=[0,100], title="Condition Score"),
            yaxis=dict(tickfont=dict(size=10)),
            title="Element Condition Scores"
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with col2:
        labels = ["Good (85+)", "Fair (70-84)", "Poor (50-69)", "Serious (<50)"]
        counts = [
            sum(1 for e in elements if e["condition_score"] >= 85),
            sum(1 for e in elements if 70 <= e["condition_score"] < 85),
            sum(1 for e in elements if 50 <= e["condition_score"] < 70),
            sum(1 for e in elements if e["condition_score"] < 50),
        ]
        colours = ["#27ae60", "#f39c12", "#e67e22", "#e74c3c"]
        fig_pie = go.Figure(go.Pie(
            labels=labels, values=counts,
            marker_colors=colours,
            hole=0.45,
            textfont=dict(size=11)
        ))
        fig_pie.update_layout(**PLOTLY_CLEAN, height=420, title="Condition Distribution",
                               showlegend=True, legend=dict(orientation="v", x=0, y=0))
        st.plotly_chart(fig_pie, use_container_width=True)

    st.markdown('<div class="section-title">Bridge Location</div>', unsafe_allow_html=True)
    loc = bridge["location"]
    elem_lats = [e["lat"] for e in elements]
    elem_lons = [e["lon"] for e in elements]
    elem_labels = [f"{e['name']}: {e['condition_score']}" for e in elements]
    elem_scores_map = [e["condition_score"] for e in elements]

    fig_map = px.scatter_mapbox(
        lat=elem_lats, lon=elem_lons,
        color=elem_scores_map,
        color_continuous_scale=["#e74c3c", "#e67e22", "#f39c12", "#27ae60"],
        range_color=[0, 100],
        hover_name=elem_labels,
        mapbox_style="carto-positron",
        zoom=15,
        size=[12]*len(elem_lats),
        size_max=18,
    )
    fig_map.update_layout(
        paper_bgcolor="white",
        plot_bgcolor="#f8fafc",
        font=dict(family="Arial", color="#2d3748", size=11),
        height=380,
        margin=dict(l=0, r=0, t=10, b=0),
        coloraxis_colorbar=dict(title="Score")
    )
    st.plotly_chart(fig_map, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# VIEW 2 — ELEMENT DETAIL
# ══════════════════════════════════════════════════════════════════════════════
elif view == "Element Detail":
    st.markdown('<div class="section-title">Select Structural Element</div>', unsafe_allow_html=True)

    elem_names = [e["name"] for e in elements]
    selected   = st.selectbox("Element", elem_names)
    elem       = next(e for e in elements if e["name"] == selected)

    score   = elem["condition_score"]
    colour  = get_condition_colour(score)
    bg      = get_condition_bg(score)

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(f'<div class="metric-card"><div class="metric-label">Condition Score</div><div class="metric-value" style="color:{colour}">{score}</div><div class="metric-unit">{elem["condition_label"]}</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="metric-card"><div class="metric-label">Total Defects</div><div class="metric-value">{elem["defect_count"]}</div></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="metric-card"><div class="metric-label">Last Inspection</div><div class="metric-value" style="font-size:1.1rem">{elem["last_inspection"]}</div></div>', unsafe_allow_html=True)
    c4.markdown(f'<div class="metric-card"><div class="metric-label">Next Inspection</div><div class="metric-value" style="font-size:1.1rem">{elem["next_inspection"]}</div><div class="metric-unit">{days_until(elem["next_inspection"])} days</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">Detected Defects</div>', unsafe_allow_html=True)

    if elem["defects"]:
        for d in elem["defects"]:
            dcol = get_defect_colour(d["type"])
            scol = get_severity_colour(d["severity"])
            st.markdown(f"""
            <div class="element-card" style="border-left: 4px solid {scol};">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                    <div>
                        <span class="defect-pill" style="background:{dcol}">{d['type'].replace('_',' ').title()}</span>
                        <span class="defect-pill" style="background:{scol}">{d['severity'].upper()}</span>
                        <span style="font-size:0.75rem; color:#718096; margin-left:8px;">Confidence: {d['confidence']:.0%}</span>
                    </div>
                    <div style="font-size:0.75rem; color:#718096; font-family:monospace;">{format_coordinates(d['coordinates'])}</div>
                </div>
                <div style="font-size:0.78rem; color:#718096; margin-top:6px;">
                    ID: {d['defect_id']} &nbsp;|&nbsp; Area: {d['area_cm2']} cm² &nbsp;|&nbsp;
                    Detected: {d['detected_date']} &nbsp;|&nbsp; Status: {d['status'].replace('_',' ').title()} &nbsp;|&nbsp;
                    Source: {d['source']}
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("No defects detected for this element.")

    st.markdown('<div class="section-title">Defect Breakdown</div>', unsafe_allow_html=True)
    if elem["defects"]:
        types = {}
        for d in elem["defects"]:
            types[d["type"]] = types.get(d["type"], 0) + 1
        fig_d = go.Figure(go.Bar(
            x=list(types.keys()),
            y=list(types.values()),
            marker_color=[get_defect_colour(t) for t in types.keys()],
        ))
        fig_d.update_layout(**PLOTLY_CLEAN, height=260, title="Defect Types", showlegend=False)
        st.plotly_chart(fig_d, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# VIEW 3 — DEFECT INVENTORY
# ══════════════════════════════════════════════════════════════════════════════
elif view == "Defect Inventory":
    st.markdown('<div class="section-title">Full Defect Inventory</div>', unsafe_allow_html=True)

    all_defects = []
    for elem in elements:
        for d in elem["defects"]:
            all_defects.append({
                "Element":     elem["name"],
                "Defect ID":   d["defect_id"],
                "Type":        d["type"].replace("_", " ").title(),
                "Severity":    d["severity"].upper(),
                "Confidence":  f"{d['confidence']:.0%}",
                "Area (cm2)":  d["area_cm2"],
                "Detected":    d["detected_date"],
                "Status":      d["status"].replace("_", " ").title(),
                "Coordinates": format_coordinates(d["coordinates"]),
            })

    df = pd.DataFrame(all_defects)

    col1, col2, col3 = st.columns(3)
    sev_filter  = col1.multiselect("Severity", ["CRITICAL","HIGH","MEDIUM","LOW"], default=["CRITICAL","HIGH","MEDIUM","LOW"])
    type_filter = col2.multiselect("Type", df["Type"].unique().tolist(), default=df["Type"].unique().tolist())
    stat_filter = col3.multiselect("Status", df["Status"].unique().tolist(), default=df["Status"].unique().tolist())

    filtered = df[
        df["Severity"].isin(sev_filter) &
        df["Type"].isin(type_filter) &
        df["Status"].isin(stat_filter)
    ]

    st.caption(f"Showing {len(filtered)} of {len(df)} defects")

    def colour_severity(val):
        colours = {"CRITICAL": "background-color:#f5eef8", "HIGH": "background-color:#fdedec",
                   "MEDIUM": "background-color:#fdf2e9", "LOW": "background-color:#eafaf1"}
        return colours.get(val, "")

    st.dataframe(filtered.style.map(colour_severity, subset=["Severity"]),
                 use_container_width=True, hide_index=True)

    st.markdown('<div class="section-title">Defect Distribution</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        type_counts = df["Type"].value_counts()
        fig_t = go.Figure(go.Pie(
            labels=type_counts.index, values=type_counts.values,
            marker_colors=[get_defect_colour(t.lower().replace(" ","_")) for t in type_counts.index],
            hole=0.4
        ))
        fig_t.update_layout(**PLOTLY_CLEAN, height=320, title="By Defect Type")
        st.plotly_chart(fig_t, use_container_width=True)

    with col2:
        sev_counts = df["Severity"].value_counts()
        fig_s = go.Figure(go.Bar(
            x=sev_counts.index, y=sev_counts.values,
            marker_color=[get_severity_colour(s.lower()) for s in sev_counts.index]
        ))
        fig_s.update_layout(**PLOTLY_CLEAN, height=320, title="By Severity")
        st.plotly_chart(fig_s, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# VIEW 4 — MAINTENANCE PLANNING
# ══════════════════════════════════════════════════════════════════════════════
elif view == "Maintenance Planning":
    st.markdown('<div class="section-title">Maintenance Priority Ranking</div>', unsafe_allow_html=True)

    prioritised = compute_maintenance_priority(elements)
    recs        = generate_maintenance_recommendations(elements)

    for i, elem in enumerate(prioritised[:8]):
        score  = elem["condition_score"]
        colour = get_condition_colour(score)
        maint  = "REQUIRED" if elem["maintenance_due"] else "NOT DUE"
        mcol   = "#e74c3c" if elem["maintenance_due"] else "#27ae60"

        st.markdown(f"""
        <div class="element-card" style="border-left:4px solid {colour};">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                <div>
                    <span style="font-size:0.75rem; color:#718096; font-weight:700;">#{i+1}</span>
                    <span style="font-size:1rem; font-weight:700; color:#2d3748; margin-left:8px;">{elem['name']}</span>
                    <span style="font-size:0.72rem; color:#718096; text-transform:uppercase; margin-left:8px;">{elem['type']}</span>
                </div>
                <div style="display:flex; gap:12px; align-items:center;">
                    <span style="color:{colour}; font-weight:800; font-size:1rem;">{score}/100</span>
                    <span style="color:{mcol}; font-size:0.75rem; font-weight:700;">{maint}</span>
                </div>
            </div>
            <div style="font-size:0.78rem; color:#718096; margin-top:6px;">
                Defects: {elem['defect_count']} &nbsp;|&nbsp; Next inspection: {elem['next_inspection']} ({days_until(elem['next_inspection'])} days)
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Recommended Actions</div>', unsafe_allow_html=True)

    for rec in recs:
        ucol = "#e74c3c" if "IMMEDIATE" in rec["urgency"] else "#e67e22" if "URGENT" in rec["urgency"] else "#f39c12" if "SCHEDULED" in rec["urgency"] else "#27ae60"
        st.markdown(f"""
        <div class="element-card" style="border-left:4px solid {ucol};">
            <div style="font-weight:700; color:#2d3748;">{rec['element']}</div>
            <div style="font-size:0.82rem; color:{ucol}; font-weight:700; margin-top:4px;">{rec['urgency']}</div>
            <div style="font-size:0.85rem; color:#4a5568; margin-top:4px;">{rec['action']}</div>
            <div style="font-size:0.75rem; color:#718096; margin-top:4px;">Open defects: {rec['defects']} | Condition: {rec['score']}/100</div>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# VIEW 5 — INSPECTION HISTORY
# ══════════════════════════════════════════════════════════════════════════════
elif view == "Inspection History":
    st.markdown('<div class="section-title">Inspection History</div>', unsafe_allow_html=True)

    trend = compute_defect_trends(inspections)

    c1, c2, c3 = st.columns(3)
    c1.markdown(f'<div class="metric-card"><div class="metric-label">Total Inspections</div><div class="metric-value">{len(inspections)}</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="metric-card"><div class="metric-label">Condition Trend</div><div class="metric-value" style="font-size:1.2rem">{trend["trend"].upper()}</div><div class="metric-unit">{trend["change"]:+.1f} points</div></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="metric-card"><div class="metric-label">Last Inspection</div><div class="metric-value" style="font-size:1.1rem">{inspections[0]["date"] if inspections else "N/A"}</div></div>', unsafe_allow_html=True)

    if inspections:
        dates  = [i["date"] for i in sorted(inspections, key=lambda x: x["date"])]
        scores = [i["overall_score"] for i in sorted(inspections, key=lambda x: x["date"])]
        defcts = [i["defects_found"] for i in sorted(inspections, key=lambda x: x["date"])]

        fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                             subplot_titles=("Overall Condition Score Over Time", "Defects Found Per Inspection"))
        fig.add_trace(go.Scatter(x=dates, y=scores, mode="lines+markers",
                                  line=dict(color="#1F3863", width=2),
                                  marker=dict(color="#1F3863", size=8),
                                  name="Condition Score"), row=1, col=1)
        fig.add_hline(y=70, line_dash="dash", line_color="#e67e22",
                      annotation_text="Minimum Acceptable", row=1, col=1)
        fig.add_trace(go.Bar(x=dates, y=defcts, marker_color="#e74c3c",
                              name="Defects Found"), row=2, col=1)
        fig.update_layout(**PLOTLY_CLEAN, height=450)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-title">Inspection Log</div>', unsafe_allow_html=True)
    insp_df = pd.DataFrame(inspections)
    st.dataframe(insp_df, use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════════════════════════════════════
# VIEW 6 — EXPORT
# ══════════════════════════════════════════════════════════════════════════════
elif view == "Export Twin State":
    st.markdown('<div class="section-title">Export Digital Twin State</div>', unsafe_allow_html=True)
    st.info("Full twin state export — compatible with BIM platforms, asset management systems, and STRUCTURE consortium reporting.")

    c1, c2 = st.columns(2)
    c1.markdown(f"**Asset:** {bridge['name']}")
    c1.markdown(f"**ID:** {bridge['id']}")
    c1.markdown(f"**Overall Score:** {overall_score}/100")
    c2.markdown(f"**Elements:** {summary['total_elements']}")
    c2.markdown(f"**Open Defects:** {summary['open_defects']}")
    c2.markdown(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    with open("data/twin_state.json", "r") as f:
        raw = f.read()

    st.download_button(
        "Download Twin State (JSON)",
        data=raw,
        file_name=f"twin_state_{bridge['id']}_{datetime.now().strftime('%Y%m%d')}.json",
        mime="application/json"
    )
    st.caption("JSON format — directly ingestible by BIM platforms, GIS systems, and asset lifecycle management tools.")

st.markdown(
    '<p class="footer">Infrastructure Digital Twin — Lakshan Divakar — Brunel University London — EU STRUCTURE Project</p>',
    unsafe_allow_html=True
)
