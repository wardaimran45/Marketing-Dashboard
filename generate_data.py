"""
generate_data.py
-----------------
Produces SYNTHETIC (placeholder) sales data for the Summit Foods marketing
dashboard, "Smart Check". Replace this with a loader for your real sales
export (see README) once you have actuals -- the rest of the pipeline
(analyze.py / build_dashboard.py) expects the same column shape, so nothing
downstream has to change.

Output: data/sales_data.csv
Columns: date, brand, region, channel, units, revenue
"""

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)

# ---- Category setup --------------------------------------------------
# Fictional brands so nothing here is mistaken for a real competitor's data.
BRANDS = ["Summit Bars", "PowerPeak", "IronFuel", "VitalCrunch", "Trailhead"]
REGIONS = ["Northeast", "Midwest", "South", "West"]
CHANNELS = ["Grocery", "Convenience", "E-commerce", "Gym/Specialty"]

N_MONTHS = 24
START = pd.Period("2024-09", freq="M")
MONTHS = [START + i for i in range(N_MONTHS)]

# Starting monthly unit-sales base per brand (category leader at t0 is IronFuel)
BASE_UNITS = {
    "Summit Bars": 42_000,
    "IronFuel": 68_000,
    "PowerPeak": 55_000,
    "VitalCrunch": 47_000,
    "Trailhead": 33_000,
}

# Monthly compound growth rate per brand -- this is the whole story:
# Summit climbs steadily, category leader erodes, others are roughly flat.
GROWTH = {
    "Summit Bars": 0.041,   # ~4.1%/mo compounding -> strong, steady share gain
    "IronFuel": -0.006,     # slow erosion
    "PowerPeak": 0.004,
    "VitalCrunch": 0.001,
    "Trailhead": -0.010,
}

AVG_PRICE = {  # avg revenue per unit ($), with small drift
    "Summit Bars": 2.35,
    "IronFuel": 2.15,
    "PowerPeak": 2.05,
    "VitalCrunch": 1.95,
    "Trailhead": 2.20,
}

REGION_WEIGHT = {  # relative regional mix, applied per brand with noise
    "Northeast": 0.30,
    "Midwest": 0.22,
    "South": 0.26,
    "West": 0.22,
}

CHANNEL_WEIGHT = {
    "Grocery": 0.44,
    "Convenience": 0.18,
    "E-commerce": 0.23,
    "Gym/Specialty": 0.15,
}

# Summit specifically has been pushing e-commerce + gym/specialty harder
CHANNEL_WEIGHT_SUMMIT_SHIFT = {
    "Grocery": -0.06,
    "Convenience": -0.04,
    "E-commerce": +0.07,
    "Gym/Specialty": +0.03,
}


def seasonal_factor(month_period):
    """Mild seasonality: January (resolutions) and June (summer) bumps."""
    m = month_period.month
    bump = {1: 1.14, 2: 1.06, 6: 1.10, 7: 1.05, 12: 0.90}
    return bump.get(m, 1.0)


def build_rows():
    rows = []
    level = dict(BASE_UNITS)
    for month in MONTHS:
        sfac = seasonal_factor(month)
        for brand in BRANDS:
            # compound growth with noise
            level[brand] *= (1 + GROWTH[brand] + RNG.normal(0, 0.012))
            month_units_total = max(level[brand], 1000) * sfac
            month_units_total *= RNG.normal(1.0, 0.02)

            price = AVG_PRICE[brand] * RNG.normal(1.0, 0.01)

            # split across region x channel
            for region in REGIONS:
                r_w = REGION_WEIGHT[region] * RNG.normal(1.0, 0.08)
                for channel in CHANNELS:
                    c_w = CHANNEL_WEIGHT[channel]
                    if brand == "Summit Bars":
                        c_w += CHANNEL_WEIGHT_SUMMIT_SHIFT[channel]
                    c_w = max(c_w, 0.02) * RNG.normal(1.0, 0.08)

                    units = month_units_total * r_w * c_w
                    units = max(units, 0)
                    revenue = units * price

                    rows.append(
                        {
                            "date": month.to_timestamp(how="start"),
                            "brand": brand,
                            "region": region,
                            "channel": channel,
                            "units": round(units),
                            "revenue": round(revenue, 2),
                        }
                    )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = build_rows()
    df.to_csv("data/sales_data.csv", index=False)
    print(f"Wrote {len(df):,} rows to data/sales_data.csv")
    print(df.groupby("brand")["units"].sum().sort_values(ascending=False))
