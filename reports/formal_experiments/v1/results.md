# Trait-based classification of partial migration | Verified results v1

**Sex and structural size together gave the largest reduction in probability error in the Eurasian Skylark sample under the 20% rule. The gain shrank under the 25% rule and did not recur consistently in Red Kites or American Kestrels.** The two skylark populations overlap. They represent one study system.

[Protocol](../../post_proposal/evaluation_protocol_v1.md) · [Verification](verification.md) · [Independent review](independent_review.md) · [Samples and exclusions](tables/01_samples.csv) · [All pooled estimates](run/pooled.csv) · [Limitations](limitations.md)

## What was estimated

Within each study and label definition, the target was the recorded migration status of a bird absent from training. A uses its earliest complete eligible adult record. B uses all such years and gives each bird equal total weight in fitting and primary scoring. A and B share validation birds by fold. Each used one three-fold pass per population. All five configurations used identical records within each analysis. The reference probability was the training fold's weighted migrant proportion.

BS measures mean squared error of migrant probabilities. Smaller values are better. ΔBS is baseline BS minus model BS. Brier skill score (BSS) is ΔBS divided by baseline BS, expressed here as a percentage. A skill of 13% means 13% less squared probability error relative to prevalence. It does not measure the fraction of birds classified correctly. Compute both scores from the pooled out-of-fold predictions. All reported intervals are paired bird-bootstrap percentiles (2.5th and 97.5th, 2,000 draws), conditional on those fixed predictions.

## RQ1 | How much do the traits add?

### Combined logistic regression against prevalence

| Population | Unit | Birds / records | Baseline BS | LR-Both BS | ΔBS [limits] | BSS [limits] |
|---|---|---:|---:|---:|---:|---:|
| Red Kite | A | 180 / 180 | 0.22222 | 0.22040 | +0.00182 [-0.00797, +0.01139] | +0.82% [-3.64%, +5.02%] | 
 | Red Kite | B | 180 / 359 | 0.24656 | 0.24660 | -0.00004 [-0.00834, +0.00838] | -0.02% [-3.36%, +3.39%] | 
 | American Kestrel | A | 315 / 315 | 0.23938 | 0.24047 | -0.00109 [-0.00800, +0.00630] | -0.45% [-3.34%, +2.63%] | 
 | American Kestrel | B | 315 / 335 | 0.23996 | 0.24025 | -0.00029 [-0.00766, +0.00757] | -0.12% [-3.19%, +3.08%] | 
 | Skylark 20% | A | 78 / 78 | 0.24408 | 0.21143 | +0.03265 [+0.00043, +0.06104] | +13.38% [+0.18%, +24.76%] | 
 | Skylark 20% | B | 78 / 106 | 0.24692 | 0.21573 | +0.03120 [-0.00273, +0.06151] | +12.63% [-1.16%, +24.60%] | 
 | Skylark 25% | A | 92 / 92 | 0.24426 | 0.23399 | +0.01027 [-0.01769, +0.03662] | +4.21% [-7.19%, +14.78%] | 
 | Skylark 25% | B | 92 / 120 | 0.24587 | 0.23075 | +0.01512 [-0.01264, +0.04126] | +6.15% [-5.19%, +16.63%] |

The endpoints use unrounded scores. Some differences of displayed BS values therefore differ by one final digit. Only skylark 20% A has a main LR-Both interval wholly above zero, and its lower bound is close to zero. The interval for B under the same rule includes a small deterioration. A and B reuse birds, so similar estimates do not provide independent replication.

### Which traits contributed?

| Population | Unit | LR-Sex BSS | LR-Size BSS | LR-Both BSS | RF BSS |
|---|---|---:|---:|---:|---:|
| Red Kite | A | +0.96% | -0.38% | +0.82% | -1.05% | 
 | Red Kite | B | +0.87% | -0.82% | -0.02% | -0.32% | 
 | American Kestrel | A | -0.22% | +0.83% | -0.45% | -1.35% | 
 | American Kestrel | B | -0.14% | +1.07% | -0.12% | -0.84% | 
 | Skylark 20% | A | +0.93% | +4.59% | +13.38% | +2.54% | 
 | Skylark 20% | B | -1.96% | +7.02% | +12.63% | -6.80% | 
 | Skylark 25% | A | -1.20% | +1.52% | +4.21% | -13.70% | 
 | Skylark 25% | B | -0.67% | +5.34% | +6.15% | -15.05% |

![Brier skill by model for earliest and all eligible observations](figures/01_cross_system.png)

- **Red Kite.** Sex slightly improved both point estimates (ΔBS about 0.00214 each). Adjusted tarsus alone worsened both. Combining the traits beat size alone but fell short of sex alone in A and B. The combined gain nearly disappeared in B. These scores give little practical reason to replace prevalence for this target.
- **American Kestrel.** Wing length alone gave small positive gains (ΔBS 0.00198 in A and 0.00256 in B). Sex alone scored below prevalence. LR-Both trailed both single-trait models in A. In B it narrowly exceeded sex alone while trailing wing length and prevalence. The sample has the most independent birds, yet the combined result remains close to zero.
- **Eurasian Skylark, 20%.** Sex alone went from a small positive estimate in A to a negative one in B. Short tarsus alone improved both. LR-Both improved on each single trait in both analyses, with absolute gains over prevalence of about 0.03. This is the most promising reduction in error for this particular assignment and sample. Its size is uncertain.
- **Eurasian Skylark, 25%.** Sex alone fell below prevalence and short tarsus alone improved on it in A and B. Both main combined estimates exceeded either single-trait estimate, by only 0.81 percentage points of skill over size in B. Both combined intervals span zero.

Every main single-trait interval spans zero. Comparisons between logistic variants describe their point estimates. We did not estimate intervals for those pairwise differences. No minimum useful gain or decision cost was set. Practical benefit in an operational setting remains unestablished. See [A](tables/02_A.csv) and [B](tables/03_B_bird.csv) for the individual intervals.

## RQ2 | How consistent are gains across systems?

For LR-Both, estimates for the two larger populations ranged from −0.45% to +0.82%. Skylark point estimates ranged from +4.21% to +13.38%. The strongest result came from 78 birds, compared with 180 kite histories and 315 kestrel bands. The observed magnitude varied across systems. No formal difference between populations was tested. The records differ in label construction, timing, sampling and size measurement. These comparisons provide no basis for a species-level causal explanation.

**Size has a different interpretation in Red Kites.** As Kseniia highlighted, the kite source centered tarsus by ringer and sex. LR-Size uses an adjusted measurement, whereas original kestrel wing chord and skylark short tarsus retain sex-related mean size variation. Centering removes mean differences at the source reference level but may leave other information associated with sex. The source means cannot be estimated afresh within training folds. This upstream preprocessing limits comparability. We found no evidence that migration labels entered this adjustment. The team retained all v1 analyses unchanged.

[Figure 2](figures/02_analysis_units.svg) compares A and B. Aligned folds reduce one source of variation, while the training cases, fitting weights and evaluation targets still differ. Additional years measure performance across observed adult years of unseen birds. They do not measure forecasting of the next winter.

### What changes when more years are retained?

| Population | A migrant / resident | Later migrant / resident | B migrant / resident | Repeated birds | Birds with both labels |
|---|---:|---:|---:|---:|---:|
| Red Kite | 120 / 60 | 51 / 128 | 171 / 188 | 109 | 36 |
| American Kestrel | 125 / 190 | 9 / 11 | 134 / 201 | 18 | 4 |
| Skylark 20% | 33 / 45 | 18 / 10 | 51 / 55 | 20 | 9 |
| Skylark 25% | 39 / 53 | 18 / 10 | 57 / 63 | 20 | 9 |

In kites, 66.7% of first observations and 28.5% of later observations were migrant. Of 36 histories with both labels, 34 went from migrant to resident, one from resident to migrant and one returned to migrant after a change. Initially resident birds contributed 2.25 records on average against 1.87 for initially migrant birds. Together, varying labels and unequal follow-up help explain why the B migrant share is 56.62% with equal bird weights and 47.63% with equal record weights. These data cannot distinguish age effects from differential observation or other explanations. See [descriptive evidence](preflight.md) and [Figure 6](figures/06_kite_composition.svg).

Repeated years reveal variation within birds and unequal follow-up while preserving the broad cross-system finding. Stable traits alone have limited scope to distinguish years for a given bird. Some measurements can also vary by year. Outcomes remain dependent and follow-up may be selective. Changes in isotope assignments can also reflect measurement or assignment uncertainty.

In kite B, 48 surrogate keys formed 15 groups with identical retained sequences of year, label, sex and supplied size. Eleven groups spanned folds. Each key remained in a single fold. These matches do not establish shared physical identity or identical original tracking histories. Bird-level separation depends on the source convention of one individual per row. See the [identity check](independent_review.md).

### Which population receives equal weight in B?

| Population | LR-Both bird BSS [limits] | LR-Both record BSS [limits] | Size bird BSS | Size record BSS |
|---|---:|---:|---:|---:|
| Red Kite | -0.02% [-3.36%, +3.39%] | -0.46% [-3.89%, +2.88%] | -0.82% | -1.01% | 
 | American Kestrel | -0.12% [-3.19%, +3.08%] | -0.09% [-3.23%, +3.23%] | +1.07% | +1.18% | 
 | Skylark 20% | +12.63% [-1.16%, +24.60%] | +13.96% [+1.94%, +25.28%] | +7.02% | +11.56% | 
 | Skylark 25% | +6.15% [-5.19%, +16.63%] | +7.69% [-2.12%, +17.16%] | +5.34% | +8.84% |

Rescoring the same predictions gives greater influence to frequently observed birds. The largest movement for size alone was in skylark 20% (+7.02% to +11.56%). For that rule, the LR-Both record interval lies above zero while the primary bird interval crosses it. For 25%, the record-weighted size estimate exceeds LR-Both, reversing their point ordering. No training weights changed. The primary conclusion remains tied to equal birds. See [record scoring](tables/04_B_record.csv) and [Figure 3](figures/03_weighting.svg).

### How much depends on skylark assignment?

All 106 shared complete bird-years have the same definite label. The 25% definition adds 14 observations from 14 new birds (six migrant, eight resident). Among 78 shared birds, 52 have a different fold number. Even the best of six ways to rename the folds leaves 49 birds assigned differently. Across 3,003 pairs of shared birds, 1,347 (44.86%) changed whether they were held out together. See the [fold comparison](independent_review.md).

LR-Both skill fell from 13.38% to 4.21% in A and from 12.63% to 6.15% in B. The direction persists, while the magnitude is sensitive to a comparison in which eligibility, training populations and validation composition all change. We cannot separate these influences or attribute the difference to label reversals. No paired threshold-effect interval was estimated. See [Table 5](tables/05_skylark.csv) and [Figure 4](figures/04_threshold.svg).

## Nonlinear benchmark | Did the prespecified forest help?

| Population | Unit | RF BS | LR-Both BS − RF BS [limits] |
|---|---|---:|---:|
| Red Kite | A | 0.22457 | -0.00416 [-0.01536, +0.00771] | 
 | Red Kite | B | 0.24735 | -0.00074 [-0.01269, +0.01128] | 
 | American Kestrel | A | 0.24261 | -0.00215 [-0.01131, +0.00704] | 
 | American Kestrel | B | 0.24197 | -0.00172 [-0.01028, +0.00700] | 
 | Skylark 20% | A | 0.23787 | -0.02644 [-0.05834, +0.00081] | 
 | Skylark 20% | B | 0.26370 | -0.04797 [-0.07964, -0.01957] | 
 | Skylark 25% | A | 0.27773 | -0.04374 [-0.07090, -0.01757] | 
 | Skylark 25% | B | 0.28287 | -0.05213 [-0.07980, -0.02517] |

The fixed forest had higher error than LR-Both in all eight main comparisons. Three paired intervals lie entirely below zero (skylark 20% B and 25% A and B). In 20% A the forest improved on prevalence but trailed LR-Both. The weakest main baseline-relative result was RF in 25% B at −15.05% skill. A supplementary exception occurs in record-weighted kite B, where the RF advantage was +0.00035 [−0.01321, +0.01333]. The specified forest offers no consistent added value with these two features. Few independent birds and fixed complexity limit what this comparison reveals about other nonlinear relationships or biological interactions. See [Table 6](tables/06_rf.csv) and [Figure 5](figures/05_rf_vs_lr.svg).

## Scope of inference

Evidence concerns retrospective classification of study-specific observed or assigned labels. Kite labels are GPS-derived and the supplied size already incorporates sex and observer adjustments. The other studies use isotope assignments and generally measured traits after winter. Missing observations, uncertain outcomes and selection into follow-up restrict the target population. The intervals exclude model refitting and split variation and incompletely capture overlapping training sets. No multiplicity adjustment, significance claim or external validation is implied. See [the limitations summary](limitations.md) before quoting these results.
