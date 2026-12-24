"""Runs the panel gate on synthetic drafts."""
import json
import sys
from panel_gate import gate

cases = json.load(open("cases.json"))
drafts = json.load(open("drafts.json"))["drafts"]
ok = 0
out = []
for d in drafts:
    c = cases[d["panel"]]
    votes = {k: v[d["item"]] for k, v in c["judges"].items()}
    hv = {k: v[d["item"]] for k, v in c["humans"].items()}
    g = gate(votes, c["judges"], c["humans"])
    good = g["decision"] == d["expected"]
    ok += good
    ps = None if g["panel_sdp"] is None else round(g["panel_sdp"], 3)
    print(f"{'PASS' if good else 'FAIL'} {d['id']} panel={d['panel']} item={d['item']} judges={list(votes.values())} humans={list(hv.values())} panel_sdp={ps} -> {g['decision']} (expected {d['expected']})")
    out.append({"id": d["id"], **g, "ok": good})
json.dump(out, open("draft_results.json", "w"), indent=1)
print(f"drafts {ok}/{len(drafts)} passed")
sys.exit(0 if ok == len(drafts) else 1)
