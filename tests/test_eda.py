from pathlib import Path
from src.analyze import run_analysis


def test_logistics_supply_chain_eda():
    root = Path(__file__).resolve().parent.parent
    res = run_analysis(root)
    assert res["rows"] == 3200
    assert res["missing_values"] == 0
    assert res["top_disruption_delay_days"] > res["no_disruption_delay_days"]
    for fname in [
        "summary.json",
        "mode_sla_cost_summary.csv",
        "disruption_delay_impact.csv",
        "corridor_delay_matrix.csv",
        "lsc_mode_sla_cost.png",
        "lsc_disruption_delay_drivers.png",
        "lsc_corridor_dwell_heatmap.png",
    ]:
        assert (root / "outputs" / fname).exists()
