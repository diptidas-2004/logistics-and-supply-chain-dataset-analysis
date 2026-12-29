from pathlib import Path
import numpy as np
import pandas as pd


def generate_logistics_supply_chain_dataset(n_rows: int = 3200, seed: int = 111) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    origins = ["Shanghai", "Singapore", "Rotterdam", "Mumbai", "Los Angeles"]
    modes = ["Ocean", "Air", "Road", "Rail"]
    cats = ["Industrial Equipment", "Electronics", "Pharma", "Apparel", "Consumer Goods"]
    disruptions = ["No Disruption", "Port Congestion", "Customs Hold", "Weather", "Carrier Shortage"]

    rows = []
    for i in range(n_rows):
        orig = str(rng.choice(origins, p=[0.26, 0.22, 0.20, 0.17, 0.15]))
        mode = str(rng.choice(modes, p=[0.38, 0.22, 0.24, 0.16]))
        cat = str(rng.choice(cats, p=[0.22, 0.24, 0.16, 0.20, 0.18]))
        weight = round(float(np.clip(rng.gamma(2.1, 420 if mode != "Air" else 140), 25, 8500)), 1)

        rate_per_kg = {"Air": 6.4, "Road": 1.85, "Rail": 1.25, "Ocean": 0.72}[mode]
        freight_cost = round(weight * rate_per_kg * rng.uniform(0.85, 1.18), 2)

        planned_days = {"Air": 3.0, "Road": 6.5, "Rail": 9.0, "Ocean": 21.0}[mode] + rng.uniform(-0.5, 2.0)
        customs_hrs = round(float(np.clip(rng.exponential(16.0 if mode in ("Ocean", "Air") else 6.0), 1.5, 110.0)), 1)
        dwell_hrs = round(float(np.clip(rng.exponential(14.0) + (8.0 if orig in ("Los Angeles", "Rotterdam") else 0.0), 2.0, 96.0)), 1)

        disr_p = 0.28 if mode == "Ocean" else (0.18 if mode == "Road" else 0.14)
        disruption = "No Disruption" if rng.random() > disr_p else str(rng.choice(disruptions[1:], p=[0.34, 0.26, 0.24, 0.16]))

        delay_extra = {"No Disruption": 0.0, "Weather": 1.8, "Carrier Shortage": 2.4, "Customs Hold": 3.1, "Port Congestion": 4.2}[disruption]
        actual_days = round(float(max(1.0, planned_days + customs_hrs / 24.0 + dwell_hrs / 48.0 + delay_extra + rng.normal(0, 0.8))), 1)
        delay_days = round(actual_days - planned_days, 2)
        sla_met = bool(delay_days <= 1.2)
        claim_usd = round(float(freight_cost * rng.uniform(0.05, 0.28)) if (not sla_met and rng.random() < 0.22) else 0.0, 2)
        inv_turn = round(float(np.clip(rng.normal(7.5 - 0.35 * max(0, delay_days), 1.4), 2.0, 14.0)), 2)

        rows.append({
            "shipment_id": f"LSC_{i+1:05d}",
            "origin_port": orig,
            "shipping_mode": mode,
            "product_category": cat,
            "shipment_weight_kg": weight,
            "freight_cost_usd": freight_cost,
            "customs_clearance_hours": customs_hrs,
            "warehouse_dwell_hours": dwell_hrs,
            "transit_days_planned": round(planned_days, 1),
            "transit_days_actual": actual_days,
            "delay_days": delay_days,
            "disruption_type": disruption,
            "sla_met": sla_met,
            "damage_claim_usd": claim_usd,
            "inventory_turnover": inv_turn,
        })

    return pd.DataFrame(rows)


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out = root / "data" / "logistics_supply_chain.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df = generate_logistics_supply_chain_dataset()
    df.to_csv(out, index=False)
    print(f"Generated {out} with shape {df.shape}")


if __name__ == "__main__":
    main()
