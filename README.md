# Summit Bars — Smart Check Dashboard

A marketing-share dashboard for Summit Foods: Python data pipeline + a
self-contained HTML/JS frontend (Chart.js). Built for leadership to open
and understand at a glance — no server, no install, just open the HTML file.

## What's in here

```
generate_data.py           # STEP 1 — creates data/sales_data.csv
                            # Currently generates SYNTHETIC/PLACEHOLDER data.
                            # Swap this for your real sales export (see below).
analyze.py                  # STEP 2 — reads sales_data.csv, computes every
                            # KPI/chart series, writes data/dashboard_data.json
build_dashboard.py          # STEP 3 — stamps dashboard_data.json into
                            # dashboard_template.html -> final HTML file
dashboard_template.html     # the frontend: HTML/CSS/JS, Chart.js from CDN
data/sales_data.csv          # generated sample data
data/dashboard_data.json     # computed KPIs/series consumed by the frontend
Summit_SmartCheck_Dashboard.html   # <-- OPEN THIS FILE. The finished dashboard.
```

## Quick start (using the included sample data)

The dashboard is already built. Just open:

    Summit_SmartCheck_Dashboard.html

in any browser. It needs an internet connection once, to pull Chart.js and
the fonts from a CDN — everything else is self-contained in the one file.

## Using your real sales data

1. Replace the contents of `data/sales_data.csv` with your actual export.
   Required columns (same names, any order):

   | column   | type                  | example        |
   |----------|-----------------------|-----------------|
   | date     | date (any parseable)  | 2026-08-01      |
   | brand    | text                  | Summit Bars     |
   | region   | text                  | Northeast       |
   | channel  | text                  | Grocery         |
   | units    | number                | 42000           |
   | revenue  | number                | 98700.50        |

   One row per brand/region/channel/month combination (or finer granularity
   — `analyze.py` aggregates up to month automatically).

2. In `analyze.py`, set `BRAND = "Summit Bars"` to match the exact brand
   name string used in your data (already set correctly if you keep the
   sample naming).

3. Rerun the pipeline:

   ```bash
   python3 analyze.py
   python3 build_dashboard.py
   ```

4. Open the newly-built `Summit_SmartCheck_Dashboard.html`.

You do not need to touch `generate_data.py` or the frontend template at all
once you're on real data — `generate_data.py` is only there to produce the
placeholder dataset and can be deleted or ignored.

## What the dashboard shows

- **Hero KPIs** — current category share, share change vs. last month and
  vs. 12 months ago, units sold, revenue, and category rank.
- **Category share trend (24 mo)** — Summit's share line vs. every tracked
  competitor, with Summit highlighted.
- **Latest-month leaderboard** — full brand ranking with share, units,
  MoM share change, and revenue.
- **Where Summit is winning** — regional mix of Summit's own sales, and a
  channel-mix index comparing Summit's distribution to the category average
  (surfaces over/under-indexed channels, e.g. e-commerce or gym/specialty).
- **Unit volume trend** — raw monthly units by brand.

## Notes on the sample data

`generate_data.py` produces clearly-labeled synthetic data (a "SAMPLE DATA"
badge shows in the dashboard header whenever `is_sample_data: true` is set
in the JSON). The story it tells — Summit steadily gaining share and
overtaking the category leader — mirrors the brief, but the numbers
themselves are fabricated for demo purposes. Don't present them as real
figures. Swap in your actual sales export before showing this to leadership.
