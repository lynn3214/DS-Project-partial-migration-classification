# Phase 4A Experiment Readiness Report

## Candidate construction status

The deterministic builder `scripts/post_proposal/phase4a_build.py` now applies sequential eligibility, definite-label, ID/year, sex, size and duplicate filters; writes flow tables; exports minimum-field complete-case samples; verifies Analysis A uniqueness and Analysis B bird-year uniqueness; and emits provisional 3/4/5-fold stratified group diagnostics with overlap assertions. Source hashes are included in candidate summaries. Raw locations are not exported.

| Dataset / rule | Analysis B records / birds / M / R | Analysis A records / birds / M / R | Repeated birds B | Complete-case exclusions |
|---|---|---|---:|---|
| Red Kite adult state | 359 / 180 / 171 / 188 | 180 / 180 / 120 / 60 | 109 | 365 of 724 adult-status rows excluded (dead/unknown/missing states and incomplete covariates; detailed flow CSV) |
| Kestrel adult spring | 335 / 315 / 134 / 201 | 315 / 315 / 125 / 190 | 18 | 46 of 381 adult-spring rows (27 uncertain + 19 incomplete wing) |
| Skylark rule20 | 106 / 78 / 51 / 55 | 78 / 78 / 33 / 45 | 20 | 80 of 186 (79 unknown + 1 missing tarsus) |
| Skylark rule25 | 120 / 92 / 57 / 63 | 92 / 92 / 39 / 53 | 20 | 66 of 186 (65 unknown + 1 missing tarsus) |

Counts are regenerated from local files. Red Kite repeat count reflects adult years for surrogate birds, not independently verified tracking IDs. Kestrel/Sky A label totals differ from B because earliest eligible record is selected after complete-case filtering.

## Fold feasibility

`fold_feasibility_provisional.csv` contains deterministic StratifiedGroupKFold diagnostics for 3, 4 and 5 folds, seed 204, for each candidate. The script asserts zero bird overlap and writes train/validation row, bird and class counts. These are diagnostic splits, **not frozen**. Review the file for fold-level small class counts before approval. No real predictive model or score was generated.

## Before formal experiments

Approve the exact predictor timing interpretation, the proposed 5-fold versus 3-fold choice after reviewing class counts, training/evaluation weighting, repeat-CV policy, uncertainty procedure, logistic regression settings, and separate Skylark rule comparison. Freeze source/candidate/fold manifests only after approval. Do not treat candidate exports as final science datasets yet.
