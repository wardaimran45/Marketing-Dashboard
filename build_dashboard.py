"""
build_dashboard.py
-------------------
Reads data/dashboard_data.json (produced by analyze.py) and stamps it into
dashboard_template.html, producing a single self-contained HTML file the
frontend needs (Chart.js is pulled from a CDN at view time; everything else
is inline). Open the output directly in a browser -- no server required.
"""

import json

with open("data/dashboard_data.json") as f:
    data = json.load(f)

with open("dashboard_template.html") as f:
    template = f.read()

final_html = template.replace("__DASHBOARD_DATA__", json.dumps(data))

out_path = "Summit_SmartCheck_Dashboard.html"
with open(out_path, "w") as f:
    f.write(final_html)

print(f"Built {out_path} ({len(final_html):,} bytes)")
