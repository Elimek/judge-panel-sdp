# judge-panel-sdp

Offline fixture that measures whether a panel of LLM judges agrees for the same reasons as the human raters, or agrees with each other while drifting away from them. It follows the shared divergence proportion (SDP) in [arXiv 2612.36354](https://arxiv.org/abs/2612.36354), "Agreement Is Not Alignment: Measuring Shared Divergence in LLM Judge Panels". It needs Python 3 and numpy.

The problem: several judges voting the same way looks like a reliable verdict. If the judges share a feature the humans do not care about, for example preferring longer answers, the panel can be unanimous and still wrong. Inter-judge agreement alone does not show this.

What the fixture does:

- Computes SDP = 100 · (1 − ρ*²), with ρ* = ρ_jh / sqrt(ρ_jj · ρ_hh), using mean tetrachoric correlations between judge pairs, judge–human pairs and human–human pairs (Sec. 3.2, Eq. 2).
- Fits the binary tetrachoric correlation as in Appendix A.1: threshold τ_r = Φ⁻¹(1 − p_r) from each rater's pass share, then solves π₁₁(ρ) = n₁₁ / n. The bivariate normal orthant probability comes from the tetrachoric series with Hermite polynomials.
- Reports an estimate as undefined, and never clamps it, when there are fewer than 20 items, a rater passes everything or nothing, a both-pass cell is empty, or an off-diagonal cell is empty. It needs at least two judges and at least two human labels per item.
- Adds a draft gate that is not part of the paper: a support draft is held for a human when the panel's SDP is high, when SDP is undefined, or when the judges split. No gate outcome approves a draft on its own.

## Run

```bash
sh self_check.sh
```

This regenerates the synthetic panels (`make_cases.py`), runs `run_cases.py` (9 synthetic panels), `run_drafts.py` (6 synthetic drafts), `mutation_check.py` (breaks one rule at a time and checks that the suite fails) and `baseline_compare.py` (trusting a panel because judges agree with each other, versus SDP).

All panels, votes, orders and amounts are synthetic.
