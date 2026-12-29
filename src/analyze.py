import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats


def run_analysis(project_root: Path | None = None) -> dict:
    root = Path(project_root) if project_root else Path(__file__).resolve().parent.parent
    out_dir = root / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(root / "data" / "logistics_supply_chain.csv")
    df["cost_per_kg"] = df["freight_cost_usd"] / df["shipment_weight_kg"]

    mode_summary = (
        df.groupby("shipping_mode")
        .agg(
            shipments=("shipment_id", "count"),
            avg_cost_per_kg=("cost_per_kg", "mean"),
            avg_delay_days=("delay_days", "mean"),
            sla_met_pct=("sla_met", lambda s: s.mean() * 100),
            total_claims_usd=("damage_claim_usd", "sum"),
        )
        .round(2)
        .sort_values("sla_met_pct", ascending=False)
    )
    mode_summary.to_csv(out_dir / "mode_sla_cost_summary.csv")

    disr_summary = (
        df.groupby("disruption_type")
        .agg(
            shipments=("shipment_id", "count"),
            avg_delay_days=("delay_days", "mean"),
            sla_met_pct=("sla_met", lambda s: s.mean() * 100),
            avg_customs_hrs=("customs_clearance_hours", "mean"),
        )
        .round(2)
        .sort_values("avg_delay_days", ascending=False)
    )
    disr_summary.to_csv(out_dir / "disruption_delay_impact.csv")

    port_mode_delay = df.pivot_table(index="origin_port", columns="shipping_mode", values="delay_days", aggfunc="mean").round(2)
    port_mode_delay.to_csv(out_dir / "corridor_delay_matrix.csv")

    _, mode_p = stats.f_oneway(*[g["delay_days"].values for _, g in df.groupby("shipping_mode")])

    sns.set_theme(style="whitegrid", context="notebook")

    # Chart 1: Mode SLA vs Cost per kg
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.0))
    ms = mode_summary.reset_index()
    sns.barplot(data=ms, x="shipping_mode", y="sla_met_pct", hue="shipping_mode", palette="crest", legend=False, ax=axes[0])
    for idx, val in enumerate(ms["sla_met_pct"]):
        axes[0].text(idx, val + 1.0, f"{val:.1f}%", ha="center", fontweight="bold")
    axes[0].set_ylim(0, 100)
    axes[0].set_title(f"SLA Compliance by Shipping Mode (p = {mode_p:.2e})", fontweight="bold")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("SLA Met (%)")

    sns.barplot(data=ms, x="shipping_mode", y="avg_cost_per_kg", hue="shipping_mode", palette="Blues_r", legend=False, ax=axes[1])
    for idx, val in enumerate(ms["avg_cost_per_kg"]):
        axes[1].text(idx, val + 0.12, f"${val:.2f}/kg", ha="center", fontweight="bold")
    axes[1].set_ylim(0, ms["avg_cost_per_kg"].max() + 1.2)
    axes[1].set_title("Unit Freight Cost ($/kg) by Mode", fontweight="bold")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Cost per kg (USD)")
    plt.tight_layout()
    fig.savefig(out_dir / "lsc_mode_sla_cost.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Chart 2: Disruption delay drivers
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))
    ds = disr_summary.reset_index()
    sns.barplot(data=ds, x="avg_delay_days", y="disruption_type", hue="disruption_type", palette="Reds_r", legend=False, ax=axes[0])
    for idx, val in enumerate(ds["avg_delay_days"]):
        axes[0].text(val + 0.12, idx, f"{val:.2f}d", va="center", fontweight="bold")
    axes[0].set_xlim(0, ds["avg_delay_days"].max() + 1.2)
    axes[0].set_title("Mean Schedule Slip by Disruption Event", fontweight="bold")
    axes[0].set_xlabel("Average Delay Beyond Plan (Days)")
    axes[0].set_ylabel("")

    sns.scatterplot(data=df.sample(900, random_state=42), x="customs_clearance_hours", y="delay_days", hue="shipping_mode", alpha=0.55, s=28, ax=axes[1])
    axes[1].set_title("Customs Clearance Bottleneck vs. Total Delay", fontweight="bold")
    axes[1].set_xlabel("Customs Clearance Time (Hours)")
    axes[1].set_ylabel("Delay Beyond Plan (Days)")
    plt.tight_layout()
    fig.savefig(out_dir / "lsc_disruption_delay_drivers.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Chart 3: Port x Mode delay heatmap
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    sns.heatmap(port_mode_delay, annot=True, fmt=".2f", cmap="YlOrRd", linewidths=0.5, ax=ax, cbar_kws={"label": "Mean Delay (Days)"})
    ax.set_title("Mean Delay (Days) Across Origin Ports & Transport Modes", fontsize=13.5, fontweight="bold")
    ax.set_xlabel("Shipping Mode")
    ax.set_ylabel("Origin Port")
    plt.tight_layout()
    fig.savefig(out_dir / "lsc_corridor_dwell_heatmap.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    summary = {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1] - 1),
        "missing_values": int(df.isna().sum().sum()),
        "overall_sla_met_pct": round(float(df["sla_met"].mean() * 100), 2),
        "avg_delay_days": round(float(df["delay_days"].mean()), 2),
        "top_disruption_driver": str(disr_summary.index[0]),
        "top_disruption_delay_days": float(disr_summary["avg_delay_days"].iloc[0]),
        "no_disruption_delay_days": float(disr_summary.loc["No Disruption", "avg_delay_days"]),
        "total_damage_claims_usd": round(float(df["damage_claim_usd"].sum()), 2),
        "mode_delay_anova_p": float(mode_p),
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(run_analysis(), indent=2))
