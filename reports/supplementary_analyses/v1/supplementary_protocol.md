# Phase 6B | Supplementary evaluation plan

This supplement was specified after viewing the original formal v1 findings. Kseniia proposed repeated grouped validation and descriptive classification metrics. The [frozen v1 analysis](../../post_proposal/evaluation_protocol_v1.md) remains primary. The original assignments, fitted probabilities, definitions and conditional intervals stay unchanged. The two questions below address sensitivity and interpretation of those same predictions.

## S1. Sensitivity to fold assignment

- Use the eight frozen A/B samples in their stored order. Keep all five fixed models, inputs, eligibility criteria, training-fold transformations and evaluation weights from v1. The LR-Both contrast against training prevalence is the focus. Report all models. Separate the two skylark populations.
- Use 100 new split seeds, consecutive integers 1001 through 1100. Seed 204 is the separate v1 reference, excluded from the 100. For each population shuffle and stratify A by y with three folds. Assign all years of each B bird to its A fold. Check the 204 reconstruction against v1 without fitting. An infeasible seed stops the analysis for review, without substitution. Since B includes the exact A records, it retains A's class contributors.
- Within each configuration, require no shared bird key across training and validation, both classes in each partition, at least ten validation birds with at least five distinct contributors per class, and one out-of-fold probability per observation and model. In each repetition the models use the same cases and folds. Verify complete validation coverage and finite probabilities. Failures must be recorded. No seed selection, tuning or calibration.
- Refit all four predictive models per split with the frozen v1 implementation. Model random states stay at 204, including the 500-tree forest with one job. Only fold assignment varies. Estimate prevalence using training labels and training weights on that split. Use unit weights for A. For B, use inverse bird frequency normalized to mean one in the training data. B evaluation gives each bird total weight one, with supplementary unit weight per record on the same probabilities.
- Pool all held-out records within a repetition. Compute BS, absolute improvement (prevalence BS minus model BS), BSS (improvement divided by prevalence BS), and the RF comparison (LR-Both BS minus RF BS). A zero denominator gives undefined skill. Never pool across repetitions or average fold ratios.

## S2. Classification at a fixed threshold

Score the original v1 OOF export directly, with no reference refit. Apply the same definitions within every S1 repetition. Label a prediction Migrant if its unrounded migrant probability is at least 0.5 and Resident otherwise. Threshold the fold-specific prevalence in exactly the same way. Apply this rule even when the baseline predicts one class only. No threshold optimization.

For every population, unit, model and scoring weight, report the four weighted confusion cells plus raw counts. Migrant is positive. Accuracy equals weighted correct mass divided by total weight. Migrant recall uses weighted true positives divided by weighted observed migrants. Resident recall uses weighted true negatives divided by weighted observed residents. Balanced accuracy is the unweighted mean of these two recalls. Compare accuracy and balanced accuracy with their matched prevalence baselines by subtraction. Report differences as percentage points in prose. Store fractions in CSV.

A accuracy describes one record per bird. Primary B accuracy averages each bird's proportion of correctly classified observed years. Its class recalls use the same 1/n weights within each observed class. B record accuracy describes the proportion of bird-years correct. Variable labels across years preclude a single permanent bird classification.

## Reporting and checks

Summarize the 100 per-repetition pooled values using the mean, median, sample standard deviation and linear 2.5th and 97.5th percentiles. Give the fraction of positive gains, including BSS above zero, and the original result's empirical percentile (100 times the share below plus half the share tied, using 1e-12 absolute tolerance). For baseline comparisons treat differences within 1e-12 of zero as ties. For BSS report the strict positive count. Retain the original formal reference alongside each distribution. Do not refit or bootstrap the v1 reference. Do not nest bootstraps within the repetitions.

These are descriptive split-sensitivity ranges conditional on the same birds. They are neither confidence intervals nor independent replications. The original bootstrap holds probabilities fixed and addresses a different source of uncertainty. The skylark threshold contrast still combines eligibility and training/validation composition. Group separation is conditional on source identities. Red Kite tarsus remains the released sex- and ringer-centered measure.

Check frozen inputs before and after, reproduce the reference pooled scores, independently reconstruct assignments and training baselines, validate OOF coverage, recompute the scores and summary percentiles from saved outputs, and test deterministic recovery on a prespecified new split (1001). Any audit refit is excluded from the 100 summaries.
