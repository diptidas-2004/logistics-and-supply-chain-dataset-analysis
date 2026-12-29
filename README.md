# Logistics and Supply Chain Dataset Analysis

> **The Manhattan Project · Data Science & EDA Portfolio — EDA Project 11**

Multimodal freight resilience analysis on **3,200 international shipments**, breaking down transit SLA compliance, `$ / kg` cost tiers, disruption event delays (`Port Congestion`, `Customs Hold`), and corridor delay heatmaps.

## Verified Key Findings & Metrics

| Metric | Value |
|---|---|
| Rows | `3200` |
| Columns | `15` |
| Missing Values | `0` |
| Overall Sla Met Pct | `54.69` |
| Avg Delay Days | `1.44` |
| Top Disruption Driver | `Port Congestion` |
| Top Disruption Delay Days | `5.14` |
| No Disruption Delay Days | `0.83` |
| Total Damage Claims Usd | `67,874.37` |
| Mode Delay Anova P | `1.23e-34` |

## Visualizations

![Lsc Mode Sla Cost](outputs/lsc_mode_sla_cost.png)

![Lsc Disruption Delay Drivers](outputs/lsc_disruption_delay_drivers.png)

![Lsc Corridor Dwell Heatmap](outputs/lsc_corridor_dwell_heatmap.png)

## Project Structure

```text
├── data/logistics_supply_chain.csv
├── notebooks/logistics_and_supply_chain_eda.ipynb
├── outputs/
│   ├── corridor_delay_matrix.csv
│   ├── disruption_delay_impact.csv
│   ├── lsc_corridor_dwell_heatmap.png
│   ├── lsc_disruption_delay_drivers.png
│   ├── lsc_mode_sla_cost.png
│   ├── mode_sla_cost_summary.csv
│   └── summary.json
├── src/
│   ├── __init__.py
│   ├── generate_data.py
│   └── analyze.py
├── tests/test_eda.py
├── requirements.txt
└── README.md
```

## Quickstart

```bash
pip install -r requirements.txt
python -m src.generate_data
python -m src.analyze
python -m pytest -v
```
---

## My GitHub Profile

GitHub: https://github.com/diptidas-2004
