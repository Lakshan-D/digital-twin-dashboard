"""
generate_twin_data.py
Generates realistic digital twin state data for a bridge structure.
Simulates defect detection outputs from UAV inspection ingested into the twin.
Run once: python generate_twin_data.py
"""

import json
import random
import math
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

# ── Bridge Structure Definition ───────────────────────────────────────────────
BRIDGE = {
    "id": "BRI-M6-J12-001",
    "name": "M6 Junction 12 Overbridge",
    "type": "Prestressed Concrete Beam",
    "location": {"lat": 52.612, "lon": -2.081, "description": "Cannock, Staffordshire, UK"},
    "built": 1987,
    "last_major_inspection": "2023-04-15",
    "spans": 3,
    "total_length_m": 87.5,
    "width_m": 12.4,
    "operator": "National Highways",
    "structure_id": "7/441/0A"
}

# ── Structural Elements ───────────────────────────────────────────────────────
ELEMENTS = [
    {"id": "DECK-01", "name": "Main Deck — Span 1", "type": "deck",      "span": 1, "lat": 52.6118, "lon": -2.0808},
    {"id": "DECK-02", "name": "Main Deck — Span 2", "type": "deck",      "span": 2, "lat": 52.6120, "lon": -2.0812},
    {"id": "DECK-03", "name": "Main Deck — Span 3", "type": "deck",      "span": 3, "lat": 52.6122, "lon": -2.0816},
    {"id": "PIER-01", "name": "Pier 1 — North",     "type": "pier",      "span": 1, "lat": 52.6119, "lon": -2.0810},
    {"id": "PIER-02", "name": "Pier 2 — South",     "type": "pier",      "span": 2, "lat": 52.6121, "lon": -2.0814},
    {"id": "ABUT-N",  "name": "North Abutment",     "type": "abutment",  "span": 1, "lat": 52.6117, "lon": -2.0806},
    {"id": "ABUT-S",  "name": "South Abutment",     "type": "abutment",  "span": 3, "lat": 52.6123, "lon": -2.0818},
    {"id": "BEAM-01", "name": "Beam 1 — Span 1",    "type": "beam",      "span": 1, "lat": 52.6118, "lon": -2.0809},
    {"id": "BEAM-02", "name": "Beam 2 — Span 2",    "type": "beam",      "span": 2, "lat": 52.6120, "lon": -2.0813},
    {"id": "BEAM-03", "name": "Beam 3 — Span 3",    "type": "beam",      "span": 3, "lat": 52.6122, "lon": -2.0817},
    {"id": "JNTS-01", "name": "Expansion Joint 1",  "type": "joint",     "span": 1, "lat": 52.6119, "lon": -2.0811},
    {"id": "JNTS-02", "name": "Expansion Joint 2",  "type": "joint",     "span": 2, "lat": 52.6121, "lon": -2.0815},
]

DEFECT_TYPES = ["crack", "spalling", "corrosion", "efflorescence", "exposed_rebar"]
SEVERITY     = ["low", "medium", "high", "critical"]
SEV_WEIGHTS  = [0.40, 0.35, 0.18, 0.07]

def random_date(start_days_ago=365, end_days_ago=0):
    days = random.randint(end_days_ago, start_days_ago)
    return (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")

def condition_score_from_defects(defects):
    if not defects: return 95
    penalty = {"low": 3, "medium": 8, "high": 18, "critical": 35}
    score = 100
    for d in defects:
        score -= penalty.get(d["severity"], 5)
    return max(0, min(100, score))

def condition_label(score):
    if score >= 85: return "Good"
    if score >= 70: return "Fair"
    if score >= 50: return "Poor"
    if score >= 30: return "Serious"
    return "Critical"

# ── Generate Defects Per Element ──────────────────────────────────────────────
twin_state = {"bridge": BRIDGE, "elements": [], "inspections": [], "alerts": []}

element_defect_counts = {
    "DECK-01": 2, "DECK-02": 4, "DECK-03": 1,
    "PIER-01": 3, "PIER-02": 5,
    "ABUT-N":  1, "ABUT-S":  2,
    "BEAM-01": 2, "BEAM-02": 3, "BEAM-03": 1,
    "JNTS-01": 4, "JNTS-02": 2
}

all_defects = []
for elem in ELEMENTS:
    n_defects = element_defect_counts.get(elem["id"], 1)
    defects = []
    for i in range(n_defects):
        sev  = random.choices(SEVERITY, weights=SEV_WEIGHTS)[0]
        conf = round(random.uniform(0.72, 0.99), 3)
        defect = {
            "defect_id":    f"{elem['id']}-DEF-{i+1:02d}",
            "type":         random.choice(DEFECT_TYPES),
            "severity":     sev,
            "confidence":   conf,
            "detected_date": random_date(180, 0),
            "coordinates": {
                "lat": round(elem["lat"] + random.uniform(-0.0001, 0.0001), 6),
                "lon": round(elem["lon"] + random.uniform(-0.0001, 0.0001), 6),
                "x_m": round(random.uniform(0, 87.5), 2),
                "y_m": round(random.uniform(0, 12.4), 2),
                "z_m": round(random.uniform(-2, 8), 2)
            },
            "area_cm2":     round(random.uniform(5, 450), 1),
            "source":       "UAV-YOLOv8-Inspection",
            "status":       random.choice(["open", "open", "open", "under_review", "repaired"])
        }
        defects.append(defect)
        all_defects.append({**defect, "element_id": elem["id"], "element_name": elem["name"]})

    score = condition_score_from_defects(defects)
    twin_state["elements"].append({
        **elem,
        "defects":          defects,
        "defect_count":     len(defects),
        "condition_score":  score,
        "condition_label":  condition_label(score),
        "last_inspection":  random_date(90, 0),
        "next_inspection":  (datetime.now() + timedelta(days=random.randint(60, 365))).strftime("%Y-%m-%d"),
        "maintenance_due":  score < 70
    })

# ── Generate Inspection History ───────────────────────────────────────────────
for i in range(6):
    date = random_date(720, i * 90)
    twin_state["inspections"].append({
        "inspection_id":   f"INS-{2023+i//2}-{i+1:02d}",
        "date":            date,
        "method":          random.choice(["UAV-LiDAR", "UAV-Visual", "Ground-Visual", "UAV-Multispectral"]),
        "operator":        "BCU Research Team",
        "defects_found":   random.randint(2, 12),
        "overall_score":   random.randint(55, 90),
        "report_ref":      f"RPT-{2023+i//2}-{random.randint(100, 999)}"
    })

twin_state["inspections"].sort(key=lambda x: x["date"], reverse=True)

# ── Generate Alerts ───────────────────────────────────────────────────────────
critical_elements = [e for e in twin_state["elements"] if e["condition_score"] < 60]
for elem in critical_elements:
    twin_state["alerts"].append({
        "alert_id":   f"ALT-{elem['id']}",
        "element":    elem["name"],
        "type":       "Condition Threshold Breach",
        "severity":   "HIGH",
        "message":    f"Condition score {elem['condition_score']} below acceptable threshold (60). Immediate inspection recommended.",
        "raised":     datetime.now().strftime("%Y-%m-%d"),
        "status":     "open"
    })

overdue = [e for e in twin_state["elements"] if e["maintenance_due"]]
twin_state["summary"] = {
    "total_elements":       len(ELEMENTS),
    "total_defects":        sum(e["defect_count"] for e in twin_state["elements"]),
    "critical_defects":     sum(1 for d in all_defects if d["severity"] == "critical"),
    "high_defects":         sum(1 for d in all_defects if d["severity"] == "high"),
    "open_defects":         sum(1 for d in all_defects if d["status"] == "open"),
    "elements_maintenance_due": len(overdue),
    "overall_score":        round(sum(e["condition_score"] for e in twin_state["elements"]) / len(twin_state["elements"]), 1),
    "last_updated":         datetime.now().isoformat(),
    "active_alerts":        len(twin_state["alerts"])
}

Path("data").mkdir(exist_ok=True)
with open("data/twin_state.json", "w") as f:
    json.dump(twin_state, f, indent=2)

print(f"Twin state generated:")
print(f"  Elements:      {twin_state['summary']['total_elements']}")
print(f"  Total defects: {twin_state['summary']['total_defects']}")
print(f"  Critical:      {twin_state['summary']['critical_defects']}")
print(f"  Overall score: {twin_state['summary']['overall_score']}")
print(f"Saved to data/twin_state.json")
print("Run: streamlit run app.py")
