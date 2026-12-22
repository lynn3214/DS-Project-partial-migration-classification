# Presentation briefing | Partial migration

**Opening claim.** Sex and structural size reduced probability error most in the 20% skylark sample. The reduction was smaller at 25% and close to zero in the two larger studies.

## Evidence for the two research questions

- **RQ1.** For 78 skylarks under the 20% rule, first eligible adult records yielded a baseline Brier score of 0.24408 and a combined logistic score of 0.21143. The reduction was 0.03265, giving +13.38% skill [ +0.18%, +24.76% ]. Across 106 records for those same birds, equal-bird skill was +12.63% [ −1.16%, +24.60% ]. Intervals are conditional on the saved predictions.
- **RQ2.** Combined skill in A and B was +0.82% and −0.02% for 180 Red Kite histories, −0.45% and −0.12% for 315 American Kestrels. A strong improvement across all three systems is unsupported. Both analyses classify labels for unseen birds.
- **Robustness.** Skylark 25% gave +4.21% and +6.15% with intervals spanning zero. Fourteen birds entered. All 106 common records retained their definite labels. Even after optimal fold renaming, 49 of 78 shared birds differed in assignment. Of 3,003 pairs, 1,347 were held out together under only one rule. Both training and validation populations changed alongside eligibility.
- **Meaning of size.** Kseniia flagged that Red Kite tarsus was centered by ringer and sex. Kestrel wing chord and skylark short tarsus retain sex-related mean differences. LR-Size has a different interpretation in kites. Centering can leave other sex-associated information. The original adjustment cannot be repeated within folds and does not establish target-label leakage.
- **Model choice.** RF trailed LR-Both in all eight primary comparisons. In skylark 25% B the paired gain was −0.05213 [−0.07980, −0.02517] in Brier units. One shallow forest cannot rule out nonlinear biology.
- **Repeated years.** Kite migrant share was 120/180 on first records and 51/179 on later records. Of 109 repeated birds, 36 had both labels. Equal-bird scoring asks about an average bird. Record scoring gives more influence to birds observed more often. It reuses identical probabilities.

## Suggested visual sequence

1. Open with [cross-system skill and intervals](figures/01_cross_system.svg). Define zero and explain that positive values mean lower squared probability error.
2. Use [skylark eligibility](figures/04_threshold.svg) to qualify the strongest finding. Include both sample sizes.
3. Answer the proposal question with [RF versus LR-Both](figures/05_rf_vs_lr.svg). Here the horizontal scale is absolute Brier improvement.
4. Keep [kite composition](figures/06_kite_composition.svg), [analysis units](figures/02_analysis_units.svg) and [scoring weights](figures/03_weighting.svg) available for discussion.

## Likely instructor questions

**Is 13.38% an accuracy gain?** It is relative reduction in mean squared probability error against training prevalence. No classification cutoff was used.

**Why can the same birds give a different answer in B?** B includes later labels and measurements, changes training contributions and evaluates all eligible years. The number of independent birds stays fixed within each rule.

**Could repeated kite profiles cross folds?** Each surrogate key stays together. Of 15 groups of identical retained histories covering 48 keys, 11 span folds. Similar records alone cannot establish duplicate birds. We rely on the source convention of one individual per row.

**Could the 20% result be fragile?** Yes. Its lower limit in A is close to zero. B spans zero. The wider eligibility rule gives smaller estimates. Only one grouped split assignment per rule was evaluated.

**Why avoid forecasting or biological claims?** Two systems generally measured traits after winter and used isotope assignments. Kites have GPS labels and previously adjusted tarsus values. Complete cases and differential follow-up limit generalization. The records cannot establish causation, universal trait effects or the absence of biological relationships.

**What is independently verified?** Separate code recovered source records, probabilities for the baseline, all scores and intervals. An identical-environment replay reproduced all probabilities. This is numerical validation of the pipeline. There is no external population validation.

[Full evidence](results.md) · [Limitations](limitations.md) · [Checks](verification.md) · [Additional review](independent_review.md)
