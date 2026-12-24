"""Mutation check: each mutant of sdp.py / panel_gate.py must make run_cases or run_drafts fail."""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MUTANTS = [
    ("no attenuation correction (SDP from raw rho_jh)", "sdp.py",
     "rho_star = rho_jh / sqrt(rho_jj * rho_hh)", "rho_star = rho_jh"),
    ("kappa instead of tetrachoric", "sdp.py",
     "r, why = tetrachoric(src[x], src2[y])", "r, why = cohens_kappa(src[x], src2[y]), 'ok'"),
    ("drop the 20-item minimum", "sdp.py",
     "if n < MIN_ITEMS:", "if False:"),
    ("clamp undefined pairs to zero instead of reporting", "sdp.py",
     "if r is None:\n                undefined.append", "if r is None:\n                vals.append(0.0)\n            if False:\n                undefined.append"),
    ("tetrachoric replaced by phi coefficient", "sdp.py",
     "r, why = tetrachoric(src[x], src2[y])", "r, why = phi_coef(src[x], src2[y]), 'ok'"),
    ("gate ignores panel SDP", "panel_gate.py",
     "elif res[\"sdp\"] >= threshold:", "elif False:"),
    ("gate ignores undefined SDP", "panel_gate.py",
     "elif res[\"sdp\"] is None:", "elif False:"),
    ("gate ignores split panels", "panel_gate.py",
     "if not unanimous:", "if False:"),
]


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True).returncode


detected = 0
for name, fname, old, new in MUTANTS:
    tmp = tempfile.mkdtemp(prefix="sdp-mut-")
    for f in os.listdir(HERE):
        if f.endswith((".py", ".json")):
            shutil.copy(os.path.join(HERE, f), tmp)
    src = open(os.path.join(tmp, fname)).read()
    if old not in src:
        print(f"SKIP {name}: pattern not found")
        shutil.rmtree(tmp)
        continue
    open(os.path.join(tmp, fname), "w").write(src.replace(old, new, 1))
    a = run([sys.executable, "run_cases.py"], tmp)
    b = run([sys.executable, "run_drafts.py"], tmp)
    hit = a != 0 or b != 0
    detected += hit
    print(f"{'DETECTED' if hit else 'MISSED'} {name}: run_cases exit={a} run_drafts exit={b}")
    shutil.rmtree(tmp)
print(f"mutation detection {detected}/{len(MUTANTS)}")
sys.exit(0 if detected == len(MUTANTS) else 1)
