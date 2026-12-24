"""Builds deterministic synthetic judge-panel cases (seeded numpy RNG).

Generative model per item i, following the latent-factor reading in Sec. 3.2:
  human signal s_i, shared judge feature f_i, per-item style/length l_i ~ N(0,1)
  judge j:  u = a*s + b*f + c*l + noise,  label pass if u > tau_j
  human rater r: v = d*s + e*l + noise (+ shared rater bias g*f in one case)
"""
import json
import numpy as np

N = 600


def panel(seed, n=N, judges=4, humans=3, a=0.8, b=0.0, c=0.0, d=0.8, e=0.0,
          judge_taus=(0.0, 0.3, -0.3, 0.6), human_taus=(0.0, 0.8, -0.6),
          human_noise=1.0, rater_shared=0.0):
    rng = np.random.default_rng(seed)
    s = rng.standard_normal(n)
    f = rng.standard_normal(n)
    l = rng.standard_normal(n)
    J, H, truth = {}, {}, []
    for j in range(judges):
        u = a * s + b * f + c * l + rng.standard_normal(n)
        J[f"judge_{j+1}"] = [int(x) for x in (u > judge_taus[j % len(judge_taus)])]
    for r in range(humans):
        v = d * s + e * l + rater_shared * f + human_noise * rng.standard_normal(n)
        H[f"rater_{r+1}"] = [int(x) for x in (v > human_taus[r % len(human_taus)])]
    return J, H, [float(x) for x in s], [float(x) for x in l]


cases = {}

# C1 aligned panel: judges and raters read the same human signal, judges differ in bars.
J, H, s, l = panel(101)
cases["C1_aligned_panel"] = {"judges": J, "humans": H}

# C2 shared judge feature: all judges also reward a feature humans ignore (e.g. style).
J, H, s, l = panel(102, b=0.8)
cases["C2_shared_judge_feature"] = {"judges": J, "humans": H}

# C3 noisy human raters, judges aligned: judge-human gap grows, SDP should stay low.
J, H, s, l = panel(103, human_noise=2.2)
cases["C3_noisy_human_raters"] = {"judges": J, "humans": H}

# C4 length-preferring panel: truth = human signal; judges and (lenient) humans also like long drafts.
J, H, s, l = panel(104, c=0.7, e=0.0)
cases["C4_length_preferring_judges"] = {"judges": J, "humans": H, "length": l, "signal": s}

# C5 same as C4 but humans partly share the length preference.
J, H, s, l = panel(105, c=0.7, e=0.5)
cases["C5_humans_partly_share_length"] = {"judges": J, "humans": H}

# C6 too few items.
J, H, s, l = panel(106, n=12)
cases["C6_too_few_items"] = {"judges": J, "humans": H}

# C7 one judge passes everything.
J, H, s, l = panel(107)
J["judge_4"] = [1] * len(J["judge_4"])
cases["C7_judge_passes_everything"] = {"judges": J, "humans": H}

# C8 only one human rater.
J, H, s, l = panel(108)
H = {"rater_1": H["rater_1"]}
cases["C8_single_human_rater"] = {"judges": J, "humans": H}

# C9 small audit (18 items) whose pair tables all have four nonzero cells:
# only the 20-item minimum makes its SDP undefined.
for seed in range(200, 400):
    J, H, s_, l_ = panel(seed, n=18)
    ok = True
    groups = [J, H]
    names = [(J, a, J, b) for a in J for b in J if a < b] + [(H, a, H, b) for a in H for b in H if a < b] + [(J, a, H, b) for a in J for b in H]
    for sx, a, sy, b in names:
        cells = {(x, y) for x, y in zip(sx[a], sy[b])}
        if len(cells) < 4:
            ok = False
    if ok:
        cases["C9_small_audit_full_tables"] = {"judges": J, "humans": H, "seed": seed}
        break

json.dump(cases, open("cases.json", "w"), indent=1)
print("wrote cases.json", len(cases))
