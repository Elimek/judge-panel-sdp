"""Runs the SDP cases and the panel gate for synthetic drafts. Writes results.json."""
import json
import sys
from sdp import sdp

cases = json.load(open("cases.json"))


def r3(x):
    return None if x is None else round(x, 3)


results = {}
for name, c in cases.items():
    res = sdp(c["judges"], c["humans"])
    results[name] = {k: (r3(v) if isinstance(v, float) else v) for k, v in res.items()}

# Expected outcomes (fixture design, not paper numbers)
exp = {
    "C1_aligned_panel": lambda r: r["sdp"] is not None and r["sdp"] < 15,
    "C2_shared_judge_feature": lambda r: r["sdp"] is not None and r["sdp"] > 30,
    "C3_noisy_human_raters": lambda r: r["sdp"] is not None and r["sdp"] < 15 and (r["kappa_jj"] - r["kappa_jh"]) > 0.1,
    "C4_length_preferring_judges": lambda r: r["sdp"] is not None and r["sdp"] > 20,
    "C5_humans_partly_share_length": lambda r: r["sdp"] is not None and r["sdp"] < results["C4_length_preferring_judges"]["sdp"],
    "C6_too_few_items": lambda r: r["sdp"] is None,
    "C7_judge_passes_everything": lambda r: r["sdp"] is None,
    "C8_single_human_rater": lambda r: r["sdp"] is None,
    "C9_small_audit_full_tables": lambda r: r["sdp"] is None and any("fewer than 20 items" in u for u in r["undefined"]),
}
passed = 0
lines = []
for name, fn in exp.items():
    r = results[name]
    ok = bool(fn(r))
    passed += ok
    results[name]["expected_ok"] = ok
    lines.append(f"{'PASS' if ok else 'FAIL'} {name} | sdp={r['sdp']} rho_jj={r.get('rho_jj')} rho_jh={r.get('rho_jh')} rho_hh={r.get('rho_hh')} kappa_jj={r.get('kappa_jj')} kappa_jh={r.get('kappa_jh')} kappa_hh={r.get('kappa_hh')} | {r['reason']}")

# Gap comparison: raw judge-human kappa gap cannot tell C2 (shared judge feature) from C3 (noisy raters).
g2 = results["C2_shared_judge_feature"]
g3 = results["C3_noisy_human_raters"]
lines.append(f"gap C2: kappa_jj-kappa_jh={r3(g2['kappa_jj']-g2['kappa_jh'])} sdp={g2['sdp']}; gap C3: kappa_jj-kappa_jh={r3(g3['kappa_jj']-g3['kappa_jh'])} sdp={g3['sdp']}")

json.dump(results, open("results.json", "w"), indent=1, ensure_ascii=False)
print("\n".join(lines))
print(f"cases {passed}/{len(exp)} passed")
sys.exit(0 if passed == len(exp) else 1)
