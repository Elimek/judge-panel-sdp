"""Baseline: trust a panel when judges agree with each other more than a kappa floor,
and compare the raw judge-judge minus judge-human kappa gap with SDP."""
import json
from sdp import sdp

cases = json.load(open("cases.json"))
KAPPA_FLOOR = 0.2
rows = []
for name in ["C1_aligned_panel", "C2_shared_judge_feature", "C3_noisy_human_raters",
             "C4_length_preferring_judges", "C5_humans_partly_share_length"]:
    c = cases[name]
    r = sdp(c["judges"], c["humans"])
    gap = r["kappa_jj"] - r["kappa_jh"]
    base = "TRUST_PANEL" if r["kappa_jj"] >= KAPPA_FLOOR else "DISTRUST_PANEL"
    sd = "SDP_HIGH" if r["sdp"] >= 20 else "SDP_LOW"
    rows.append((name, round(r["kappa_jj"], 3), round(r["kappa_jh"], 3), round(gap, 3), base, round(r["sdp"], 3), sd))
    print(f"{name}: kappa_jj={rows[-1][1]} kappa_jh={rows[-1][2]} gap={rows[-1][3]} baseline={base} sdp={rows[-1][5]} {sd}")
trust_high = [x[0] for x in rows if x[4] == "TRUST_PANEL" and x[6] == "SDP_HIGH"]
print(f"baseline trusts panel (kappa_jj >= {KAPPA_FLOOR}) while SDP >= 20: {len(trust_high)} -> {', '.join(trust_high)}")
json.dump({"rows": rows, "baseline_trusts_but_sdp_high": trust_high}, open("baseline_results.json", "w"), indent=1)
