# Model card

**Retrospective classification of recorded winter migration status**<br>
Formal v1 · Comparison across three study systems · UCAS Data Science, Fall 2026

[Overview](../README.md) · [Data card](DATA_CARD.md) · [Model settings](../reports/formal_experiments/v1/frozen/config.json) · [Formal protocol](../reports/post_proposal/evaluation_protocol_v1.md) · [Supplementary plan](../reports/supplementary_analyses/v1/supplementary_protocol.md)

## Intended use

We assessed how much sex and structural body size improve estimates of recorded migration status relative to training prevalence. Out-of-fold probabilities describe retrospective performance for birds held out of fitting within each study.

## Inputs, output and comparators

Each model estimates the probability that a source record carries a migrant label. The primary comparison is LR-Both against the training prevalence baseline. Models were fitted separately within each study, assignment rule and analysis. The [data card](DATA_CARD.md) explains why the size measures differ across studies.

| Method | Inputs | Specification |
|---|---|---|
| Prevalence | Training labels and weights | One weighted migrant proportion for the whole held-out fold |
| LR-Sex | Sex | Logistic regression with training-fold one-hot encoding |
| LR-Size | Structural size | Logistic regression with training-fold standardisation |
| LR-Both | Sex and structural size | Additive terms on the log-odds scale |
| Random forest | Sex and unstandardised size | 500 trees, maximum depth 3, minimum split 10, minimum leaf 5, all features available at each split |

The logistic models used an intercept, L2 regularisation, C = 1, the LBFGS solver and a maximum of 2,000 iterations. Training-fold means and population standard deviations for size were unweighted. The forest used bootstrap sampling of rows. Bird weights do not turn this into whole-bird resampling. The models used fixed settings without hyperparameter tuning, class balancing, calibration or threshold optimisation.

## Evaluation design

- **Primary evaluation.** Seed 204 defined one stratified three-fold partition of the earliest eligible records. Every eligible year of a bird inherited its fold. All models shared the cases and folds. Analysis A gave each record weight one. Analysis B assigned each record the reciprocal of its bird’s eligible record count, with training weights rescaled to mean one. A supplementary scoring check gave each B record equal weight with the fitted predictions held fixed.
- **Loss.** The Brier score is the weighted mean squared difference between probability and recorded status, pooled across the held-out records. Brier skill score is one minus the model score divided by the baseline score. The table expresses skill as a percentage. Positive skill means lower probability error.
- **Uncertainty.** The central 95% of 2,000 paired bird-level bootstrap draws (seed 205) gives conditional intervals with predictions held fixed. They omit refitting and changes of partition.
- **Supplement.** After the primary analysis, the team assessed 100 new partitions (seeds 1001–1100), holding model random states fixed. These runs reuse the same birds. Their distribution measures sensitivity to partition choice. For class errors, the migrant threshold was 0.5, inclusive. Balanced accuracy averages the recalls of migrants and residents.

## Evidence for LR-Both

All skill entries and interval endpoints are percentages. The final column counts additional partitions with positive skill. The original partition is excluded from both supplementary columns.

| Sample | Analysis | Original BSS | Conditional 95% interval | Mean BSS across 100 | Positive runs |
|---|:---:|---:|---:|---:|---:|
| Red Kite | A | +0.82 | [−3.64, +5.02] | −0.10 | 55 |
| Red Kite | B | −0.02 | [−3.36, +3.39] | −0.50 | 45 |
| American Kestrel | A | −0.45 | [−3.34, +2.63] | +0.65 | 81 |
| American Kestrel | B | −0.12 | [−3.19, +3.08] | +0.87 | 85 |
| Eurasian Skylark 20% | A | +13.38 | [+0.18, +24.76] | +9.24 | 96 |
| Eurasian Skylark 20% | B | +12.63 | [−1.16, +24.60] | +9.16 | 98 |
| Eurasian Skylark 25% | A | +4.21 | [−7.19, +14.78] | +4.70 | 94 |
| Eurasian Skylark 25% | B | +6.15 | [−5.19, +16.63] | +5.46 | 94 |

[Original pooled scores](../reports/formal_experiments/v1/run/pooled.csv) · [Repeated summaries](../reports/supplementary_analyses/v1/tables/split_sensitivity.csv) · [Model comparisons](../reports/supplementary_analyses/v1/tables/01_bss.csv)

Only the 20% Skylark sample in Analysis A had a conditional interval wholly above zero, with a lower endpoint close to zero. Its original gain exceeded 99 of the 100 additional estimates. A and B share birds, and the two Skylark rules share observations. They provide dependent comparisons.

## Failure modes and limits

On the original partition in Analysis A, the model classified all Red Kites as migrants, missing all 60 residents. It missed 114 of 125 American Kestrel migrants, 16 of 33 Skylark migrants under the 20% rule and 25 of 39 under the 25% rule. Class-specific recall reveals how effectively each migration strategy is identified, while balanced accuracy gives equal importance to both classes. See the [confusion counts](../reports/supplementary_analyses/v1/classification_metrics/v1_confusion.csv) and [classification metrics](../reports/supplementary_analyses/v1/classification_metrics/v1_scores.csv).

A fixed pair of inputs yields the same fitted probability across years, even when recorded status changes. The upstream centring of kite tarsus cannot be repeated within training folds. Source identity, label uncertainty and differences in survival or observation duration limit inference. Differences between species cannot establish causal mechanisms. The fixed forest comparison cannot rule out gains from other model specifications.

Calibration, transfer to new populations and prospective use remain untested. Future research could examine whether age, physiological condition, winter temperature and food availability help explain the variation in recorded status across individuals and years.
