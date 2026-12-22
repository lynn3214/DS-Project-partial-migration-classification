# Statistical Decisions for Researcher Review

| Decision | Proposed choice | Rationale / evidence | Requires approval |
|---|---|---|---|
| Eligibility | Use researcher-agreed filters in Phase 4A candidate exports; keep candidate status until provenance sign-off | Data counts now reflect complete sex/size cases; Red Kite row surrogate remains non-original ID | Yes |
| One-record analysis | Earliest chronologically eligible complete record per bird | Ensures one contribution per bird; does not imply first post-tagging record | Confirm implementation |
| Repeated analysis | All eligible bird-years; group all records by bird | Retains temporal variation while avoiding bird overlap across folds | Confirm target interpretation |
| Training weights B | Propose equal total weight per bird; record-weighted as sensitivity | Avoid frequent birds dominating fit; not performance-selected | Yes |
| Evaluation weights B | Report record-weighted and equal-bird-weighted Brier/BSS separately | Distinguishes average record from average bird estimand | Yes |
| CV | Propose stratified grouped 5-fold, seed 204; fallback 3 folds only if fold class/group constraints fail | Deterministic diagnostics generated at 3/4/5 folds; provisional manifests | Yes |
| Uncertainty | Paired bird-cluster bootstrap of OOF losses, labeled conditional on fitted predictions | Keeps repeated rows clustered; does not include refitting/split uncertainty | Yes |
| Missing data | Complete-case Sex and size, one shared sample for all model variants | Agreed; exclusions and target-population limitation reported | Agreed framework; confirm tables |
| Skylark labels | Rule20 main; rule25 robustness, separate datasets | 25% changes definite-label/complete-case population | Yes, endorse robustness framing |
| Predictor timing/isotopes | Exclude isotope/assignment fields; confirm predictors precede target winter | Prevent direct label leakage; exact timing/construct still needs biology review | Evidence/approval needed |
