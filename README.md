# 🌉 Infrastructure Digital Twin Dashboard

**AI-enabled digital twin for bridge infrastructure inspection and asset lifecycle management — aligned with the EU-funded [STRUCTURE project](https://structure-project.eu) on UAV-based inspection and digital twin development.**

---

## What It Does

This dashboard demonstrates the digital twin layer of an AI-enabled infrastructure inspection pipeline. It ingests UAV inspection outputs — defect detections, coordinates, confidence scores — and maintains a live structured asset model for ongoing condition monitoring and maintenance planning.

This is the step AFTER AI detection. The bridge defect detector produces detections. This digital twin ingests them and turns them into actionable asset intelligence.

**Pipeline:**
```
UAV capture → YOLOv8 defect detection → World-frame localisation → Digital Twin ingestion → Asset lifecycle management
```

**Core capabilities:**

- Live asset condition scoring per structural element (deck, pier, abutment, beam, joint)
- Full defect inventory with severity, coordinates, confidence, and status tracking
- Automated maintenance priority ranking based on condition scores and open defects
- Maintenance action recommendations referenced to defect type
- Inspection history tracking with condition trend analysis
- Active alert system for elements below condition thresholds
- Full twin state export as structured JSON for BIM platform integration

---

## Dashboard Views

| View | What It Shows |
|---|---|
| Asset Overview | Overall condition, alerts, element scores, bridge map |
| Element Detail | Per-element defect inventory with 3D coordinates |
| Defect Inventory | Full filterable defect table with distribution charts |
| Maintenance Planning | Priority-ranked elements with recommended actions |
| Inspection History | Condition trend over time, inspection log |
| Export Twin State | JSON export for BIM and asset management systems |

---

## Tech Stack

- **App:** Streamlit
- **Visualisation:** Plotly (bar charts, pie charts, scatter mapbox, time series)
- **Data:** JSON twin state, Pandas
- **Twin Engine:** Custom asset lifecycle management logic
- **Language:** Python 3.10+

---

## Quickstart

### 1. Clone the repo
```bash
git clone https://github.com/Lakshan-D/digital-twin-dashboard.git
cd digital-twin-dashboard
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate  # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Generate twin state data
```bash
python generate_twin_data.py
```

### 5. Run the dashboard
```bash
streamlit run app.py
```

Opens at `http://localhost:8501`

---

## Project Structure

```
digital-twin-dashboard/
├── app.py                    # Main Streamlit dashboard
├── generate_twin_data.py     # Twin state data generator
├── requirements.txt
├── utils/
│   └── twin_engine.py        # Asset lifecycle management engine
└── data/
    └── twin_state.json       # Generated twin state (after running generator)
```

---

## Relevance to STRUCTURE Project

The [STRUCTURE](https://structure-project.eu) EU project develops AI-enabled UAV inspection and digital twin systems for transportation infrastructure. This dashboard demonstrates the digital twin layer of that pipeline — the component that:

- Ingests AI-derived defect detections from UAV inspection
- Maintains a structured, queryable asset model
- Tracks condition over time across structural elements
- Generates maintenance recommendations and priority rankings
- Exports structured data for BIM platform integration

The same architecture extends to the [MariSens](https://marisens-project.eu) project for offshore and coastal maritime asset inspection.

---

## Author

**Lakshan Divakar**
MSc Electronics & Electrical Engineering, Brunel University London
Dissertation: *Autonomous UAV Infrastructure Inspection using LiDAR and YOLOv5*
Co-author: *Environment Sensing and Landmarks Detection for Accurate Self-Localisation*, IEEE FNWF 2024

[GitHub](https://github.com/Lakshan-D) | [LinkedIn](https://linkedin.com/in/lakshan-d) | [Email](mailto:lakshan.d.2108@gmail.com)

---

## License

MIT License — free to use, modify, and share with attribution.
