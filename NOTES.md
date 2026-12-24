# NOTES

- Source: arXiv 2612.36354, submitted 22 Dec 2026, listed on Hugging Face Daily Papers. Results reported in the paper are the authors' numbers and were not retested here.
- This fixture is an independent simplification. It implements the binary SDP only; the ordinal (polychoric) version is not implemented. The bivariate normal probability uses the tetrachoric series instead of numerical quadrature. No model is called; judge and human votes are synthetic.
- The draft gate (high SDP, undefined SDP or split judges lead to human review) is an addition for support drafts, not a claim from the paper. The thresholds SDP ≥ 20 and kappa ≥ 0.2 are fixture choices.
- Local result: 9/9 panels and 6/6 drafts pass. The baseline that trusts a panel when inter-judge kappa ≥ 0.2 trusts all 5 panels with a defined estimate; 2 of them (C2, C4) have SDP ≥ 20.
- Mutation check: 8/8 mutants detected.
