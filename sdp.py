"""Shared Judge Divergence Percentage (SDP) for binary judge panels.

Reference: arXiv 2612.36354 "Agreement Is Not Alignment: Measuring Shared
Divergence in LLM Judge Panels" (submitted 22 Dec 2026). Eq. (2):
    SDP = 100 * (1 - rho*^2),   rho* = rho_jh / sqrt(rho_jj * rho_hh)
where rho_jj, rho_jh, rho_hh are mean tetrachoric correlations over
judge-judge, judge-human and human-human pairs (Sec. 3.2).

This is an independent, dependency-free re-implementation of the binary case
only (Appendix A.1): thresholds from marginal pass shares,
tau_r = Phi^-1(1 - p_r); rho solves pi_11(rho) = n_11 / n by bisection, with the
bivariate orthant probability from the tetrachoric series
(Pearson 1900). Undefined estimates are reported as undefined, never clamped.
Ordinal (polychoric) SDP is not implemented.
"""
import math
from math import erf, sqrt, pi

MIN_ITEMS = 20
SERIES_TOL = 1e-13
SERIES_MAX = 400


def phi(x):
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))


def inv_phi(p):
    if not 0.0 < p < 1.0:
        raise ValueError("inv_phi needs 0 < p < 1")
    lo, hi = -40.0, 40.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def binorm_cdf(h, k, rho):
    """P(X <= h, Y <= k) for standard bivariate normal, via tetrachoric series."""
    base = phi(h) * phi(k)
    if rho == 0:
        return base
    dens = math.exp(-(h * h + k * k) / 2.0) / (2.0 * pi)
    # Hermite polynomials He_{-1} = 1 (used as the running previous term)
    total = 0.0
    rho_pow = rho
    fact = 1.0
    # series: sum_{n>=0} rho^{n+1}/(n+1)! * He_n(h) * He_n(k)
    he_n_h, he_nm1_h = 1.0, 0.0
    he_n_k, he_nm1_k = 1.0, 0.0
    n = 0
    while n < SERIES_MAX:
        term = rho_pow / fact * he_n_h * he_n_k
        total += term
        if abs(term) < SERIES_TOL and n > 5:
            break
        # advance Hermite: He_{n+1}(x) = x He_n(x) - n He_{n-1}(x)
        he_next_h = h * he_n_h - n * he_nm1_h
        he_next_k = k * he_n_k - n * he_nm1_k
        he_nm1_h, he_n_h = he_n_h, he_next_h
        he_nm1_k, he_n_k = he_n_k, he_next_k
        n += 1
        fact *= (n + 1)
        rho_pow *= rho
    return base + dens * total


def p_both_pass(tau_r, tau_s, rho):
    """P(u_r > tau_r, u_s > tau_s)."""
    return binorm_cdf(-tau_r, -tau_s, rho)


def tetrachoric(a, b):
    """Tetrachoric correlation of two binary label lists (1 = pass).

    Returns (rho or None, reason). Undefined rules follow Appendix A.1 of the
    paper where they apply to the binary case.
    """
    n = len(a)
    if n != len(b):
        raise ValueError("label lists differ in length")
    if n < MIN_ITEMS:
        return None, f"fewer than {MIN_ITEMS} items"
    n11 = sum(1 for x, y in zip(a, b) if x == 1 and y == 1)
    n10 = sum(1 for x, y in zip(a, b) if x == 1 and y == 0)
    n01 = sum(1 for x, y in zip(a, b) if x == 0 and y == 1)
    n00 = n - n11 - n10 - n01
    pa = (n11 + n10) / n
    pb = (n11 + n01) / n
    if pa in (0.0, 1.0) or pb in (0.0, 1.0):
        return None, "pass rate 0 or 1"
    if n11 == 0:
        return None, "empty both-pass cell"
    if n10 == 0 or n01 == 0:
        return None, "one empty off-diagonal cell"
    if n00 == 0:
        return None, "empty both-fail cell"
    tau_a = inv_phi(1 - pa)
    tau_b = inv_phi(1 - pb)
    target = n11 / n
    lo, hi = -0.999, 0.999
    if target <= p_both_pass(tau_a, tau_b, lo):
        return lo, "at lower bound"
    if target >= p_both_pass(tau_a, tau_b, hi):
        return hi, "at upper bound"
    for _ in range(100):
        mid = (lo + hi) / 2
        if p_both_pass(tau_a, tau_b, mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2, "ok"


def phi_coef(a, b):
    """Phi (Matthews) coefficient of two binary label lists; used only as a mutant."""
    n = len(a)
    n11 = sum(1 for x, y in zip(a, b) if x == 1 and y == 1)
    n10 = sum(1 for x, y in zip(a, b) if x == 1 and y == 0)
    n01 = sum(1 for x, y in zip(a, b) if x == 0 and y == 1)
    n00 = n - n11 - n10 - n01
    den = sqrt((n11 + n10) * (n01 + n00) * (n11 + n01) * (n10 + n00))
    return None if den == 0 else (n11 * n00 - n10 * n01) / den


def cohens_kappa(a, b):
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    pa = sum(a) / n
    pb = sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    if pe == 1:
        return None
    return (po - pe) / (1 - pe)


def sdp(judges, humans):
    """judges, humans: dict name -> list of 0/1 labels, same items in same order.

    Returns dict with SDP, rho_jj, rho_jh, rho_hh, kappa averages, undefined pairs.
    """
    jn, hn = list(judges), list(humans)
    if len(jn) < 2 or len(hn) < 2:
        return {"sdp": None, "reason": "SDP needs at least two judges and two human labels per item"}
    undefined = []

    def mean_rho(pairs, tag):
        vals = []
        for x, y in pairs:
            src = judges if x in judges else humans
            src2 = judges if y in judges else humans
            r, why = tetrachoric(src[x], src2[y])
            if r is None:
                undefined.append(f"{tag}:{x}|{y}:{why}")
            else:
                vals.append(r)
        return (sum(vals) / len(vals)) if vals else None, len(vals)

    def mean_kappa(pairs):
        vals = []
        for x, y, sx, sy in pairs:
            k = cohens_kappa(sx[x], sy[y])
            if k is not None:
                vals.append(k)
        return (sum(vals) / len(vals)) if vals else None

    jj = [(jn[i], jn[k]) for i in range(len(jn)) for k in range(i + 1, len(jn))]
    hh = [(hn[i], hn[k]) for i in range(len(hn)) for k in range(i + 1, len(hn))]
    jh = [(j, h) for j in jn for h in hn]
    rho_jj, n_jj = mean_rho(jj, "jj")
    rho_hh, n_hh = mean_rho(hh, "hh")
    rho_jh, n_jh = mean_rho(jh, "jh")
    k_jj = mean_kappa([(x, y, judges, judges) for x, y in jj])
    k_hh = mean_kappa([(x, y, humans, humans) for x, y in hh])
    k_jh = mean_kappa([(x, y, judges, humans) for x, y in jh])
    out = {
        "rho_jj": rho_jj, "rho_jh": rho_jh, "rho_hh": rho_hh,
        "pairs_used": {"jj": n_jj, "jh": n_jh, "hh": n_hh},
        "kappa_jj": k_jj, "kappa_jh": k_jh, "kappa_hh": k_hh,
        "undefined": undefined,
    }
    if undefined or None in (rho_jj, rho_hh, rho_jh):
        out.update(sdp=None, reason="undefined tetrachoric pair(s)")
        return out
    if rho_jj <= 0 or rho_hh <= 0:
        out.update(sdp=None, reason="non-positive within-group correlation")
        return out
    rho_star = rho_jh / sqrt(rho_jj * rho_hh)
    out.update(rho_star=rho_star, sdp=100.0 * (1.0 - rho_star ** 2), reason="ok")
    return out
