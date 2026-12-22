# How much did the original split matter?

**Partial migration · Phase 6B · Supplement to formal v1 · 20 December 2026**

The clearest gain from sex and size was in Eurasian Skylarks under the 20% assignment rule. For the first eligible record per bird, the combined logistic model beat training prevalence in **96 of 100** new partitions. Mean Brier skill was **9.24%**, compared with **13.38%** on the original partition. The gain persisted across most splits. Its original magnitude was unusually high.

The frozen v1 comparison remains primary. We specified these two supplementary checks after reviewing v1. Both use the same birds, labels, features and model settings. They address retrospective classification of recorded winter status for previously unseen birds within each study.

## 1. Sensitivity to fold assignment

We shuffled and stratified the birds into three folds 100 times per population using seeds 1001–1100. Each bird supplied its first eligible complete adult record in **A**. We transferred those folds to all its eligible years in **B**, giving each bird equal total evaluation weight. All models shared a partition. We refitted the predictors and estimated prevalence on training folds only. Within each repetition we pooled held-out predictions once before computing scores. The original split (seed 204) was scored separately.

The Brier score (BS) averages squared probability errors. Brier skill (BSS) is 1 − model BS / training-prevalence BS. Positive skill means lower error. The table compares sex plus structural size (LR-Both) with that baseline. SD is in percentage points. “Positive” counts the 100 new partitions with BSS above zero. “v1 rank” gives the original empirical percentile among them, with half credit for ties.

| Study and unit | Birds / rows | v1 | Mean | Median | SD | 2.5th to 97.5th | Positive | v1 rank |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Red Kite A | 180 / 180 | +0.82% | -0.10% | +0.25% | 1.59 | -3.65% to +1.98% | 55 | 67 |
| Red Kite B | 180 / 359 | -0.02% | -0.50% | -0.22% | 1.31 | -3.56% to +1.07% | 45 | 54 |
| American Kestrel A | 315 / 315 | -0.45% | +0.65% | +0.91% | 1.09 | -2.27% to +1.89% | 81 | 14 |
| American Kestrel B | 315 / 335 | -0.12% | +0.87% | +1.07% | 1.10 | -2.17% to +2.14% | 85 | 15 |
| Skylark 20% A | 78 / 78 | +13.38% | +9.24% | +10.14% | 3.60 | -0.40% to +13.25% | 96 | 99 |
| Skylark 20% B | 78 / 106 | +12.63% | +9.16% | +9.65% | 3.25 | +1.17% to +13.21% | 98 | 95 |
| Skylark 25% A | 92 / 92 | +4.21% | +4.70% | +5.14% | 2.62 | -2.08% to +8.37% | 94 | 38 |
| Skylark 25% B | 92 / 120 | +6.15% | +5.46% | +6.07% | 2.72 | -1.12% to +8.89% | 94 | 51 |

![Original and repeated Brier skill for the combined model](figures/01_split_sensitivity.png)

- **Red Kite.** Both means were slightly below zero and gains changed sign frequently. There was little consistent benefit from combining these traits.
- **American Kestrel.** Both original estimates were slightly negative. Mean gains across splits were positive and below 1%. The direction of the original comparison is sensitive to the partition.
- **Eurasian Skylark.** Under the 20% rule, the original BSS reached the 99th percentile in A and the 95th in B. In A, four partitions produced no gain. The 25% rule also gave positive skill in 94 of 100 partitions for each analysis. Mean gains were smaller under 25%. The gap between the rules fell from 9.17 to 4.55 percentage points in A and from 6.48 to 3.70 in B when comparing the original estimates with the repeat means.

**What changed between the skylark rules?** All 106 shared bird-years retained their definite label. The 25% sample added 14 birds, six assigned Migrant and eight Resident. Each rule has its own training and validation sets. Differences combine eligibility, composition and fitting. They cannot identify a causal threshold effect or establish which assignment rule is biologically more accurate.

### All fixed predictors

Mean BSS across partitions is relative to training prevalence, whose own BSS is zero. The last two columns compare the fixed random forest (RF) directly with LR-Both. Positive BS differences favor RF.

| Study and unit | LR-Sex | LR-Size | LR-Both | RF | Mean BS(LR-Both) − BS(RF) | RF wins / 100 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Red Kite A | +1.22% | -1.39% | -0.10% | -5.39% | -0.01174 | 5 |
| Red Kite B | +0.64% | -1.13% | -0.50% | -3.75% | -0.00801 | 10 |
| American Kestrel A | +0.28% | +1.31% | +0.65% | -1.82% | -0.00591 | 6 |
| American Kestrel B | +0.39% | +1.52% | +0.87% | -1.87% | -0.00657 | 6 |
| Skylark 20% A | -1.50% | +2.08% | +9.24% | +3.12% | -0.01494 | 6 |
| Skylark 20% B | -2.50% | +4.62% | +9.16% | +0.80% | -0.02056 | 4 |
| Skylark 25% A | -2.40% | +2.95% | +4.70% | -4.32% | -0.02204 | 0 |
| Skylark 25% B | -2.33% | +5.10% | +5.46% | -4.08% | -0.02344 | 0 |

The forest had higher mean squared probability error than LR-Both in every row. In Red Kites sex alone had a higher mean BSS than the combined model. In kestrels wing length alone had a higher mean BSS. These comparisons describe the fixed candidates. We kept LR-Both as the focal model.

## 2. What did a probability cutoff of 0.5 classify correctly?

We read the stored v1 held-out probabilities directly. A migrant probability of at least 0.5 predicts Migrant. The same cutoff applies to the training-fold prevalence. It predicted Migrant for every kite and Resident for the other studies in the original and repeated analyses. Its balanced accuracy was therefore 50% throughout. Accuracy counts correct decisions with the stated weights. Balanced accuracy (BA) averages migrant and resident recall equally. Differences (Δ) are model minus baseline in percentage points, computed before rounding.

### Original v1 predictions, one bird at a time

| Study | Baseline correct | LR-Both correct | Migrants correct | Residents correct | Missed migrants | Missed residents |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Red Kite | 120/180 | 120/180 | 120/120 | 0/60 | 0 | 60 |
| American Kestrel | 190/315 | 192/315 | 11/125 | 181/190 | 114 | 9 |
| Skylark 20% | 45/78 | 55/78 | 17/33 | 38/45 | 16 | 7 |
| Skylark 25% | 53/92 | 56/92 | 14/39 | 42/53 | 25 | 11 |

![Observed and predicted study labels for the first eligible record](figures/03_confusion_matrices.png)

For Skylark 20% the model correctly classified ten more birds overall than the baseline. It identified 17 migrants and misclassified seven residents. It still missed 16 of the 33 assigned migrants. The kite model predicted Migrant for all 180 birds. Its 66.67% accuracy masks zero resident recall. The kestrel model correctly identified only 11 of 125 migrants.

### Original v1 accuracy and class recall

| Study and unit | Baseline accuracy | Accuracy | Δ accuracy | BA | Δ BA | Migrant recall | Resident recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Red Kite A | 66.67% | 66.67% | 0.00 | 50.00% | 0.00 | 100.00% | 0.00% |
| Red Kite B | 56.62% | 56.62% | 0.00 | 50.22% | +0.22 | 98.53% | 1.92% |
| American Kestrel A | 60.32% | 60.95% | +0.63 | 52.03% | +2.03 | 8.80% | 95.26% |
| American Kestrel B | 60.05% | 60.05% | 0.00 | 51.46% | +1.46 | 8.74% | 94.19% |
| Skylark 20% A | 57.69% | 70.51% | +12.82 | 67.98% | +17.98 | 51.52% | 84.44% |
| Skylark 20% B | 57.26% | 71.58% | +14.32 | 69.67% | +19.67 | 56.50% | 82.84% |
| Skylark 25% A | 57.61% | 60.87% | +3.26 | 57.57% | +7.57 | 35.90% | 79.25% |
| Skylark 25% B | 57.25% | 63.77% | +6.52 | 60.85% | +10.85 | 40.68% | 81.01% |

B accuracy averages each bird's fraction of correctly classified years. B recalls use inverse observation counts within each class, with each observation carrying 1 divided by that bird's total eligible years. A multi-year bird can contribute to both classes. Only A gives a simple count of correctly classified birds.

### Sensitivity of classification to the partition

The table gives mean LR-Both rates, mean paired gains and the 2.5th to 97.5th percentiles of the gains in percentage points. W / T / L counts wins, ties and losses against training prevalence across the 100 new partitions. A gap within 1e−12 on the fraction scale counts as a tie.

| Study and unit | Accuracy | Δ | Δ range | W / T / L | BA | Δ | Δ range | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Red Kite A | 66.39% | -0.27 | -1.67 to +0.56 | 12 / 54 / 34 | 49.91% | -0.09 | -1.25 to +0.83 | 18 / 50 / 32 |
| Red Kite B | 53.59% | -3.03 | -5.83 to +0.25 | 3 / 0 / 97 | 49.52% | -0.48 | -3.17 to +2.56 | 36 / 0 / 64 |
| American Kestrel A | 61.00% | +0.69 | -1.27 to +2.71 | 75 / 6 / 19 | 52.08% | +2.08 | -0.10 to +4.09 | 97 / 0 / 3 |
| American Kestrel B | 60.86% | +0.81 | -1.69 to +2.76 | 77 / 2 / 21 | 52.60% | +2.60 | +0.42 to +4.38 | 99 / 0 / 1 |
| Skylark 20% A | 65.69% | +8.00 | 0.00 to +12.82 | 95 / 5 / 0 | 63.33% | +13.33 | +5.40 to +18.38 | 100 / 0 / 0 |
| Skylark 20% B | 64.88% | +7.61 | +0.19 to +11.86 | 97 / 0 / 3 | 62.82% | +12.82 | +5.23 to +17.37 | 100 / 0 / 0 |
| Skylark 25% A | 60.92% | +3.32 | -2.74 to +8.70 | 87 / 4 / 9 | 57.87% | +7.87 | +1.84 to +13.82 | 100 / 0 / 0 |
| Skylark 25% B | 61.32% | +4.08 | -1.19 to +8.44 | 95 / 0 / 5 | 58.65% | +8.65 | +3.64 to +13.42 | 100 / 0 / 0 |

![Paired gains in accuracy and balanced accuracy](figures/02_classification_gains.png)

Under both skylark assignment rules, BA exceeded 50% in every repetition in A and B. In the 20% sample, the original B accuracy and BA each exceeded all 100 repeated values. Accuracy, BA and BSS answer different questions. A probability can move closer to the label without crossing 0.5, and a correct decision can still have a large probability error.

### Does equal weight per year change the picture?

The following B means use the same predictions twice. Bird weighting gives each bird equal influence. Record weighting gives additional influence to birds with more observed years.

| Study | Bird BSS | Record BSS | Bird accuracy | Record accuracy | Bird BA | Record BA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Red Kite | -0.50% | -0.58% | 53.59% | 48.45% | 49.52% | 49.94% |
| American Kestrel | +0.87% | +1.06% | 60.86% | 61.03% | 52.60% | 52.82% |
| Skylark 20% | +9.16% | +10.07% | 64.88% | 61.99% | 62.82% | 61.51% |
| Skylark 25% | +5.46% | +8.30% | 61.32% | 60.48% | 58.65% | 59.73% |

For Skylark 25% the mean BSS rose from 5.46% to 8.30% with equal weight per year. This change in the target average illustrates why the primary B analysis keeps equal weight per bird.

## 3. Limits and reporting decision

- Keep the v1 results and paired bird-bootstrap intervals in the main analysis. Those intervals hold predictions fixed. The new percentiles describe variation from refitting on different partitions of the same birds. They provide no population confidence limits, independent replications or test of significance.
- Show the 100-split distribution beside the original point. Pair accuracy with BA and class-specific counts. Keep 0.5 as a descriptive cutoff. We did not optimize it or establish costs for classification errors.
- The kite outcome uses live GPS-derived states. Kestrel and skylark labels are isotope assignments. Size uses a sex- and ringer-centered kite tarsus, kestrel wing chord and skylark short tarsus. The original kite centering cannot be repeated within folds. Kite group separation relies on one source history per bird. New partitions leave these limitations intact.
- The defensible claim is limited to these eligible samples and their recorded labels. Biological differences between species, future migration and performance in other populations remain open.

For the full precision values see the [original predictions summarized by model](classification_metrics/v1_scores.csv), [confusion counts](classification_metrics/v1_confusion.csv), [per-repetition scores](repeated_cv/scores.csv) and [all split summaries](tables/split_sensitivity.csv). See the [supplementary plan](supplementary_protocol.md) and [verification](verification.md).
