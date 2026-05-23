"""
twin_engine.py
Core digital twin state management and analysis engine.
Processes UAV inspection outputs and maintains asset lifecycle model.
"""

import json
from typing import Dict, List, Any
from datetime import datetime, timedelta


def load_twin_state(path: str = "data/twin_state.json") -> Dict:
    with open(path, "r") as f:
        return json.load(f)


def get_condition_colour(score: float) -> str:
    if score >= 85: return "#27ae60"
    if score >= 70: return "#f39c12"
    if score >= 50: return "#e67e22"
    if score >= 30: return "#e74c3c"
    return "#8e44ad"


def get_condition_bg(score: float) -> str:
    if score >= 85: return "#eafaf1"
    if score >= 70: return "#fef9e7"
    if score >= 50: return "#fdf2e9"
    if score >= 30: return "#fdedec"
    return "#f5eef8"


def get_severity_colour(severity: str) -> str:
    return {
        "critical": "#8e44ad",
        "high":     "#e74c3c",
        "medium":   "#e67e22",
        "low":      "#27ae60"
    }.get(severity.lower(), "#95a5a6")


def get_defect_colour(defect_type: str) -> str:
    return {
        "crack":         "#e74c3c",
        "spalling":      "#e67e22",
        "corrosion":     "#8e44ad",
        "efflorescence": "#2980b9",
        "exposed_rebar": "#27ae60"
    }.get(defect_type.lower(), "#95a5a6")


def compute_maintenance_priority(elements: List[Dict]) -> List[Dict]:
    """Rank elements by maintenance priority."""
    severity_weight = {"critical": 100, "high": 40, "medium": 15, "low": 5}

    prioritised = []
    for elem in elements:
        score = 100 - elem["condition_score"]
        for d in elem.get("defects", []):
            if d["status"] == "open":
                score += severity_weight.get(d["severity"], 0)
        prioritised.append({**elem, "priority_score": score})

    return sorted(prioritised, key=lambda x: x["priority_score"], reverse=True)


def generate_maintenance_recommendations(elements: List[Dict]) -> List[Dict]:
    """Generate maintenance recommendations per element."""
    recs = []
    action_map = {
        "crack":         "Apply crack injection/sealing. Monitor crack width progression.",
        "spalling":      "Remove loose concrete, apply patch repair. Assess reinforcement.",
        "corrosion":     "Apply corrosion inhibitor. Assess rebar condition. Consider cathodic protection.",
        "efflorescence": "Clean surface, identify and seal water ingress path.",
        "exposed_rebar": "Urgent: clean rebar, apply corrosion protection, reinstate cover concrete."
    }
    urgency_map = {
        "critical": "IMMEDIATE — within 2 weeks",
        "high":     "URGENT — within 3 months",
        "medium":   "SCHEDULED — within 12 months",
        "low":      "ROUTINE — next inspection cycle"
    }

    for elem in elements:
        open_defects = [d for d in elem.get("defects", []) if d["status"] == "open"]
        if not open_defects:
            continue

        worst = max(open_defects, key=lambda d: ["low","medium","high","critical"].index(d["severity"]))
        recs.append({
            "element":    elem["name"],
            "element_id": elem["id"],
            "score":      elem["condition_score"],
            "defects":    len(open_defects),
            "action":     action_map.get(worst["type"], "Detailed inspection required."),
            "urgency":    urgency_map.get(worst["severity"], "ROUTINE"),
            "severity":   worst["severity"]
        })

    return sorted(recs, key=lambda x: ["low","medium","high","critical"].index(x["severity"]), reverse=True)


def compute_defect_trends(inspections: List[Dict]) -> Dict:
    """Analyse defect trend across inspection history."""
    if len(inspections) < 2:
        return {"trend": "insufficient_data", "change": 0}

    sorted_insp = sorted(inspections, key=lambda x: x["date"])
    first = sorted_insp[0]["overall_score"]
    last  = sorted_insp[-1]["overall_score"]
    change = last - first

    if change > 5:   trend = "improving"
    elif change < -5: trend = "deteriorating"
    else:             trend = "stable"

    return {"trend": trend, "change": round(change, 1), "first_score": first, "last_score": last}


def days_until(date_str: str) -> int:
    try:
        target = datetime.strptime(date_str, "%Y-%m-%d")
        return (target - datetime.now()).days
    except:
        return 999


def format_coordinates(coords: Dict) -> str:
    return f"X:{coords.get('x_m',0):.1f}m Y:{coords.get('y_m',0):.1f}m Z:{coords.get('z_m',0):.1f}m"
