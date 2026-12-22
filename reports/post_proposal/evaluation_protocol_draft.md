# Draft Evaluation Protocol — Not Frozen

## Status

- **AGREED:** Frozen RQ1 asks whether sex and structural size improve out-of-sample classification beyond a prevalence baseline; RQ2 asks consistency of gains across separately analyzed systems. Candidate units are one eligible record per bird and all eligible adult bird-years grouped by bird.
- **PROVISIONAL:** Compare training-prevalence baseline with logistic regression sex-only, size-only, and combined models; report Brier Score and baseline-relative Brier Skill Score.
- **PENDING SCIENTIFIC CONFIRMATION:** Eligibility, outcome timing, unknown-label handling, weight estimand, candidate predictors and fold design.
- **BLOCKED:** Red Kite target-winter selection and ID-level grouped validation until tagging metadata/ID crosswalk is resolved.

## Candidate data and labels

Red Kite conditional candidates use age code 4 (README: adult >3CY) plus same-year state 1/2; this is not confirmed as the tag-relative target rule. Kestrel `AssignedStrategy` and Skylark `assignment_20`/`assignment_25` are isotope-derived labels; exclude unknown/undetermined from conditional binary candidates while retaining exclusions. Keep Skylark rules separate.

## Candidate predictors

Sex plus system-specific size: Red Kite centered tarsus `size`; Kestrel wing `WingLength`; Skylark `Tarsus_short`. Units, measurement timing, and comparability need source/bio review. Do not use isotope or assignment columns as predictors.

## Validation and metrics

Use bird-independent evaluation for one-record-per-bird data and bird-grouped validation for repeated records. No fold policy is selected. Preprocessing must fit on training folds only. Baseline prevalence is training labels only. Report pooled out-of-fold Brier Skill Score on identical evaluation rows; do not average fold skill ratios without justification. Compare record-weighted and equal-bird-weighted evaluation as alternatives; training weights are separate.

## Uncertainty and robustness

Consider uncertainty intervals that resample birds, not rows, after the evaluation unit is agreed. Skylark 20% versus 25% assignment is a label robustness analysis with separate target sets and unknown counts.

## Before formal experiments

Researchers must approve Red Kite target winters/ID, adult eligibility in all systems, unknown label strategy, predictor measurement timing, grouping/fold design, and training/evaluation weighting. This draft is not a final protocol.
