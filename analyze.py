"""
analyze.py
----------
Reads data/sales_data.csv and computes every metric the dashboard needs,
then writes data/dashboard_data.json. Keeping this as a separate step from
the HTML build means you can swap in real sales data (same column schema:
date, brand, region, channel, units, revenue) and rerun without touching
any frontend code.
"""

import json
from datetime import datetime

import pandas as pd

BRAND = "Summit Bars"


def pct(a, b):
    return None if b == 0 else round((a - b) / b * 100, 1)


def main():
    df = pd.read_csv("data/sales_data.csv", parse_dates=["date"])
    df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()

    months = sorted(df["month"].unique())
    latest, prior = months[-1], months[-2]
    latest_yr_ago = months[-13] if len(months) >= 13 else None

    # ---- Monthly units by brand + share -------------------------------
    monthly = df.groupby(["month", "brand"])["units"].sum().unstack().fillna(0)
    monthly_rev = df.groupby(["month", "brand"])["revenue"].sum().unstack().fillna(0)
    share = monthly.div(monthly.sum(axis=1), axis=0) * 100

    share_series = {
        brand: [
            {"month": m.strftime("%Y-%m"), "share": round(share.loc[m, brand], 1)}
            for m in months
        ]
        for brand in monthly.columns
    }
    units_series = {
        brand: [
            {"month": m.strftime("%Y-%m"), "units": int(monthly.loc[m, brand])}
            for m in months
        ]
        for brand in monthly.columns
    }
    revenue_series = {
        brand: [
            {"month": m.strftime("%Y-%m"), "revenue": round(monthly_rev.loc[m, brand], 0)}
            for m in months
        ]
        for brand in monthly.columns
    }

    # ---- Headline KPIs (Summit, latest month) --------------------------
    summit_units_latest = monthly.loc[latest, BRAND]
    summit_units_prior = monthly.loc[prior, BRAND]
    summit_units_yoy = monthly.loc[latest_yr_ago, BRAND] if latest_yr_ago is not None else None

    summit_share_latest = share.loc[latest, BRAND]
    summit_share_first = share.loc[months[0], BRAND]
    summit_share_yoy = share.loc[latest_yr_ago, BRAND] if latest_yr_ago is not None else None

    summit_rev_latest = monthly_rev.loc[latest, BRAND]
    summit_rev_prior = monthly_rev.loc[prior, BRAND]

    # rank now vs 12 months ago
    rank_latest = share.loc[latest].rank(ascending=False)[BRAND]
    rank_yr_ago = share.loc[latest_yr_ago].rank(ascending=False)[BRAND] if latest_yr_ago is not None else None

    # month Summit first took #1
    became_leader_month = None
    became_leader_month_key = None
    ranks_over_time = share.rank(axis=1, ascending=False)
    leader_months = ranks_over_time.index[ranks_over_time[BRAND] == 1]
    if len(leader_months):
        became_leader_month = leader_months[0].strftime("%B %Y")
        became_leader_month_key = leader_months[0].strftime("%Y-%m")

    # runner-up (the brand Summit overtook) at the moment of crossover
    overtook_brand = None
    if became_leader_month_key is not None:
        prior_leader_idx = months.index(leader_months[0]) - 1
        if prior_leader_idx >= 0:
            prior_month = months[prior_leader_idx]
            overtook_brand = share.loc[prior_month].drop(BRAND).idxmax()

    kpis = {
        "brand": BRAND,
        "latest_month": latest.strftime("%B %Y"),
        "share_latest": round(summit_share_latest, 1),
        "share_mom_delta_pts": round(summit_share_latest - share.loc[prior, BRAND], 1),
        "share_yoy_delta_pts": (
            round(summit_share_latest - summit_share_yoy, 1) if summit_share_yoy is not None else None
        ),
        "share_since_start_pts": round(summit_share_latest - summit_share_first, 1),
        "units_latest": int(summit_units_latest),
        "units_mom_pct": pct(summit_units_latest, summit_units_prior),
        "units_yoy_pct": pct(summit_units_latest, summit_units_yoy) if summit_units_yoy is not None else None,
        "revenue_latest": round(summit_rev_latest, 0),
        "revenue_mom_pct": pct(summit_rev_latest, summit_rev_prior),
        "rank_latest": int(rank_latest),
        "rank_yr_ago": int(rank_yr_ago) if rank_yr_ago is not None else None,
        "became_category_leader": became_leader_month,
        "became_category_leader_key": became_leader_month_key,
        "overtook_brand": overtook_brand,
        "n_brands": monthly.shape[1],
    }

    # ---- Latest-month brand leaderboard ---------------------------------
    leaderboard = []
    for brand in monthly.columns:
        leaderboard.append(
            {
                "brand": brand,
                "share": round(share.loc[latest, brand], 1),
                "share_mom_delta_pts": round(share.loc[latest, brand] - share.loc[prior, brand], 1),
                "units": int(monthly.loc[latest, brand]),
                "revenue": round(monthly_rev.loc[latest, brand], 0),
                "is_summit": brand == BRAND,
            }
        )
    leaderboard.sort(key=lambda r: r["share"], reverse=True)

    # ---- Summit region + channel breakdown (latest 3 months) -----------
    recent_months = months[-3:]
    recent = df[(df["brand"] == BRAND) & (df["month"].isin(recent_months))]

    region_breakdown = (
        recent.groupby("region")["units"].sum().sort_values(ascending=False)
    )
    region_breakdown = [
        {"region": r, "units": int(u), "pct": round(u / region_breakdown.sum() * 100, 1)}
        for r, u in region_breakdown.items()
    ]

    channel_breakdown = (
        recent.groupby("channel")["units"].sum().sort_values(ascending=False)
    )
    channel_breakdown = [
        {"channel": c, "units": int(u), "pct": round(u / channel_breakdown.sum() * 100, 1)}
        for c, u in channel_breakdown.items()
    ]

    # channel mix shift: Summit's e-commerce/gym push vs category avg
    cat_recent = df[df["month"].isin(recent_months)]
    cat_channel = cat_recent.groupby("channel")["units"].sum()
    cat_channel_pct = (cat_channel / cat_channel.sum() * 100).round(1)
    channel_index = [
        {
            "channel": row["channel"],
            "summit_pct": row["pct"],
            "category_pct": float(cat_channel_pct.get(row["channel"], 0)),
        }
        for row in channel_breakdown
    ]

    payload = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "is_sample_data": True,
        "kpis": kpis,
        "share_series": share_series,
        "units_series": units_series,
        "revenue_series": revenue_series,
        "leaderboard": leaderboard,
        "region_breakdown": region_breakdown,
        "channel_breakdown": channel_breakdown,
        "channel_index": channel_index,
        "months": [m.strftime("%Y-%m") for m in months],
        "brands": list(monthly.columns),
    }

    with open("data/dashboard_data.json", "w") as f:
        json.dump(payload, f, indent=2)

    print("Wrote data/dashboard_data.json")
    print(json.dumps(kpis, indent=2))


if __name__ == "__main__":
    main()
