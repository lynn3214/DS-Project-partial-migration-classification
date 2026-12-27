# How Reliable Are Trait-Based Predictions of Partial Migration?

**A Comparative Study Across Three Bird Systems**<br>
UCAS Data Science Capstone · Fall 2026 · Xinhui Jin and Kseniia Mamushkina

[Key findings](#key-findings) · [Quick verification](#quick-verification) · [Full reproduction](docs/REPRODUCIBILITY.md) · [Data card](docs/DATA_CARD.md) · [Model card](docs/MODEL_CARD.md) · [Contributions](docs/CONTRIBUTIONS.md) · [AI use](docs/AI_USE.md)

## Overview

In partially migratory populations, some birds migrate for the winter while others remain resident. Previous studies have linked migration strategy to individual traits such as sex and body size. These traits are relatively easy to record during routine fieldwork, whereas determining migration status often requires tracking or stable isotope analysis. How reliably can these traits predict whether an individual bird migrates or remains resident?

Sex and structural body size added little predictive information in Red Kites and American Kestrels. In Eurasian Skylarks, the gain was larger and varied with the rule used to assign migration status. Across the three studies, the evidence gives little support for relying on these traits alone to identify individual migrants.

## Research questions

1. How much do sex and structural body size improve predictions for birds held out of training, compared with the migrant proportion in the training data?
2. How consistent are the gains across the three study systems?

## Study design

We classified recorded winter status retrospectively, fitting models separately within each study and assignment rule. The kestrel and skylark studies generally measured traits after the winter being classified. Predicting a future migration would require a separate evaluation.

| Study system | Structural size | Evidence for winter status |
|---|---|---|
| Red Kite | Tarsus length centred by ringer and sex | GPS tracking |
| American Kestrel | Unflattened wing chord | Known status or a stable isotope assignment |
| Eurasian Skylark | Short tarsus length | Annual lower and upper tails of the isotope distribution |

The Skylark rules use either 20% or 25% in **each** tail. The samples overlap. All 106 shared bird-years retained the same labels, and the 25% rule added 14 birds.

- **Analysis A** uses the earliest eligible adult record for each bird.
- **Analysis B** includes all eligible bird-years. Each bird contributes equal total weight in fitting and primary scoring, regardless of follow-up length.

The baseline assigns all held-out records the weighted migrant proportion in the training fold. Our main comparison uses logistic regression with both traits (LR-Both). We also tested each trait alone and a fixed random forest with both traits.

The [primary evaluation](reports/post_proposal/evaluation_protocol_v1.md) used one three-fold partition. All records of a bird stayed together, and models shared the same folds. We resampled birds 2,000 times with predictions held fixed to estimate conditional uncertainty. The [supplement](reports/supplementary_analyses/v1/supplementary_protocol.md) examined 100 additional partitions of the same birds and classification errors at a probability threshold of 0.5.

## Key findings

### Did traits reduce probability error?

The Brier skill score (BSS) measures the relative reduction in mean squared probability error against training prevalence. In this table, positive values favour LR-Both. The last two columns average BSS across the 100 additional partitions, excluding the original.

| Study and rule | Birds | Bird-years | Original A | Original B | Mean A | Mean B |
|---|---:|---:|---:|---:|---:|---:|
| Red Kite | 180 | 359 | +0.82% | −0.02% | −0.10% | −0.50% |
| American Kestrel | 315 | 335 | −0.45% | −0.12% | +0.65% | +0.87% |
| Eurasian Skylark 20% | 78 | 106 | +13.38% | +12.63% | +9.24% | +9.16% |
| Eurasian Skylark 25% | 92 | 120 | +4.21% | +6.15% | +4.70% | +5.46% |

Under the 20% Skylark rule in Analysis A, LR-Both beat prevalence in 96 of 100 additional partitions. The original gain of 13.38% was near the upper end of that distribution. Its conditional 95% bootstrap interval ranged from +0.18% to +24.76%. All seven other original LR-Both intervals included zero. The repeated scores describe sensitivity to fold assignment and do not provide population confidence intervals.

The best predictor set varied by study. Across repeated partitions, sex alone had the highest mean BSS in Red Kites and wing chord alone in kestrels. Both traits together performed best under both Skylark rules. The fixed forest had lower mean BSS than LR-Both in all eight comparisons.

[Original scores and intervals](reports/formal_experiments/v1/run/pooled.csv) · [Split sensitivity figure](reports/supplementary_analyses/v1/figures/01_split_sensitivity.png) · [All model comparisons](reports/supplementary_analyses/v1/tables/split_sensitivity.csv)

### Which birds did the model miss?

On the original partition in Analysis A, LR-Both achieved **66.7% accuracy in Red Kites while missing all 60 residents**. In kestrels it identified only 11 of 125 migrants. Even in the strongest Skylark sample it missed 16 of 33 migrants.

| Study and rule | Migrants identified | Residents identified | Accuracy | Balanced accuracy |
|---|---:|---:|---:|---:|
| Red Kite | 120/120 | 0/60 | 66.7% | 50.0% |
| American Kestrel | 11/125 | 181/190 | 61.0% | 52.0% |
| Eurasian Skylark 20% | 17/33 | 38/45 | 70.5% | 68.0% |
| Eurasian Skylark 25% | 14/39 | 42/53 | 60.9% | 57.6% |

Balanced accuracy gives equal weight to migrant and resident recall. [Confusion matrices](reports/supplementary_analyses/v1/figures/03_confusion_matrices.png) · [Classification scores](reports/supplementary_analyses/v1/classification_metrics/v1_scores.csv)

## Interpretation and limitations

Differences in predictive performance across the three study systems may reflect both species-specific biology and methodological differences, including how body size was measured and migration status was determined. Our analyses cannot establish the underlying causal mechanisms.

Migration strategies may depend on factors beyond sex and body size, including age, physiological condition, food availability and winter weather. Relatively stable traits may fail to capture year-to-year changes in recorded migration status within individuals.

Overall, sex and structural body size alone were insufficient for reliable individual classification across the three study systems. Biological associations between traits and migration do not necessarily translate into reliable predictions for individual birds. See the [detailed limitations](reports/formal_experiments/v1/limitations.md).

## Data sources

| Study | Source dataset | Licence recorded for the source |
|---|---|---|
| Witczak et al. (2024) | [Red Kite · Zenodo](https://doi.org/10.5281/zenodo.10479283) | [CC BY 4.0](https://api.datacite.org/dois/10.5281/zenodo.10479283) |
| Ranck et al. (2023) | [American Kestrel · Dryad](https://doi.org/10.5061/dryad.dfn2z3570) | [CC0 1.0](https://api.datacite.org/dois/10.5061/dryad.dfn2z3570) |
| Hegemann et al. (2015) | [Eurasian Skylark · Dryad](https://doi.org/10.5061/dryad.b5k00) | [CC0 1.0](https://api.datacite.org/dois/10.5061/dryad.b5k00) |

We filtered records, aligned labels, constructed samples and summarised model outputs. See the [data card](docs/DATA_CARD.md) for attribution, sample definitions and handling of individual records.

## Quick verification

Run from the repository root. This route uses public aggregate tables and synthetic test cases. It requires no raw downloads.

```sh
conda create -n migration-review python=3.10.18 pip
conda activate migration-review
python -m pip install -r requirements.txt
python -m pytest -q tests/post_proposal
python -m scripts.verify_public
```

Expected results include 24 passing tests and 552 matching summary rows reconstructed from 6,000 repeated scores. The verifier also checks the two results tables above. It cannot establish individual identity, rebuild the folds or validate the original field observations.

## Full reproduction

Follow the [reproduction guide](docs/REPRODUCIBILITY.md) to retrieve the five input files, check their hashes and rebuild the frozen analysis in a separate directory. The public repository omits individual records, assignments and probabilities. Some links in historical run notes refer to these local files.

## Repository guide

| Location | Contents |
|---|---|
| [scripts/post_proposal](scripts/post_proposal/) and [tests](tests/post_proposal/) | Sample construction, modelling, scoring, checks and figures |
| [Formal v1](reports/formal_experiments/v1/results.md) | Primary results, uncertainty and [verification](reports/formal_experiments/v1/verification.md) |
| [Supplement](reports/supplementary_analyses/v1/supplementary_results.md) | Split sensitivity, errors and [verification](reports/supplementary_analyses/v1/verification.md) |
| [Research documentation](docs/) | Data and model cards, reproduction steps, contributions and AI disclosure |

[TASK.md](TASK.md) preserves the proposal stage. The [frozen protocol](reports/post_proposal/evaluation_protocol_v1.md) and the [supplementary plan](reports/supplementary_analyses/v1/supplementary_protocol.md) define the reported analyses.
