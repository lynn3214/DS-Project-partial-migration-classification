# Independent review of the v1 experiments

This record separates a reported review of twelve uploaded files, the original local experiment checks, the descriptive checks repeated in Phase 6A and Kseniia's methodological feedback. The researchers retained the supplied predictors, eligibility rules, folds and formal results. Joint interpretation remains open. No model was trained or tuned for this review.

## Evidence and scope

| Evidence | What it establishes |
|---|---|
| **Locally checked in Phase 6A** | File integrity, export counts, the skylark split comparison and the Red Kite retained-history comparison below. |
| **Earlier local verification** | The original project team recomputed metrics from stored predictions with a separate implementation and reran v1 in the same environment. See [verification](verification.md). |
| **Reported additional review** | A ChatGPT-assisted review of twelve uploaded protocol, code, sample and result files. The account below comes from the researchers' review summary. No external execution logs or environment lockfile were supplied for Phase 6A. |
| **Collaborator review** | Kseniia checked the meaning and availability of the kite size variable and highlighted a difference between study systems. The team agreed to retain the analysis and document the limitation. This agreement concerns that decision only. |
| **Unverified** | Physical identity behind surrogate keys, the original centering parameters, the cause of any cross-environment differences and the biological mechanisms behind study differences. |

## Numerical evidence and files

**Reported additional review.** The review counted 1,585 observation memberships, 7,925 out-of-fold probabilities, 60 pooled evaluation rows and 24 grouped splits. It reported correct training-prevalence baselines, equal-bird scoring weights and paired bird-cluster resampling, no overlap of individual keys across training and validation, and agreement within the absolute tolerance of 1e-12 when recomputing from the saved predictions.

The review reported SHA-256 matches for five uploaded frozen files. Their repository paths are listed below.

- `reports/post_proposal/evaluation_protocol_v1.md`
- `reports/formal_experiments/v1/decisions.md`
- `reports/formal_experiments/v1/frozen/samples.csv`
- `reports/formal_experiments/v1/frozen/folds.csv`
- `scripts/post_proposal/formal.py`

**Earlier local verification.** The local project checked all 23 freeze entries. The maximum absolute difference for pooled estimates and interval endpoints was 2.88e-15 or less. The same-environment replay exactly matched the stored probabilities. The local record and the additional review have different scopes.

**Locally checked in Phase 6A.** The four file counts above agree with the local exports. The 1,585 memberships include overlapping analyses and skylark rules. The 23 freeze entries and 20 post-experiment verification entries were checked against their respective SHA-256 records. Phase 6A did not repeat the fitting, baseline estimation or bootstrap computations.

## Cross-environment reproduction

**Reported additional review only.** The reviewer reported approximate reproduction of 72 logistic regression fits and 24 forest fits in another software environment. The following maximum absolute differences compare predicted probabilities.

| Model | Reported maximum absolute difference |
|---|---:|
| LR-Sex | 6.55e-10 |
| LR-Size | 1.11e-16 |
| LR-Both | 4.14e-10 |
| RF | 0.00137143 |

The reported maximum differences were approximately 0.0000463 in Brier score and 0.019 **percentage points** in Brier skill. The 1e-12 arithmetic tolerance applies to recomputing scores from the same saved probabilities. Refitting across environments changes the comparison. These external differences remain independently unconfirmed here. We have no evidence identifying a specific software or algorithmic cause.

## Skylark eligibility and fold composition

**Locally checked in Phase 6A.** All descriptive values reported in the additional review were reproduced from the frozen sample manifest. The path within the repository is `reports/formal_experiments/v1/frozen/samples.csv`. We compared the 20% and 25% rules by bird, first checking that A and every B year agreed on each bird's fold within each rule. For labels we matched B on bird and observation year and compared both the original code and binary outcome.

| Quantity | Verified count |
|---|---:|
| Shared birds | 78 of 78 under 20% and 92 under 25% |
| Shared eligible bird-years | 106 of 106 under 20% and 120 under 25% |
| Conflicting definite labels on those rows | 0 |
| Additional birds and rows at 25% | 14 birds, 14 rows, 6 migrant and 8 resident |
| Different original fold numbers | 52 of 78 |
| Different assignments after best relabeling | 49 of 78 |
| Pairs whose same-fold relationship changed | 1,347 of 3,003 (44.86%) |

Fold numbers are arbitrary. We held the 20% labels fixed and enumerated every way to rename the 25% folds. The triple gives the replacement numbers for original 25% folds 1, 2 and 3, in that order. This diagnostic leaves the stored assignments intact.

| Mapping | Birds aligned | Birds different |
|---|---:|---:|
| (1, 2, 3) | 26 | 52 |
| (1, 3, 2) | 27 | 51 |
| (2, 1, 3) | 27 | 51 |
| (2, 3, 1) | 29 | 49 |
| (3, 1, 2) | 23 | 55 |
| (3, 2, 1) | 24 | 54 |

For each unordered pair of shared birds we compared whether they were in the same fold under each rule. Of 3,003 pairs, 669 went from together to separate and 678 from separate to together. The remaining 306 were together under both rules and 1,350 separate under both. This check is invariant to fold numbering. We also obtained 1,347 disagreements from the fold contingency counts by summing same-fold pairs in each partition and subtracting twice the number together in both.

The threshold comparison changes sample eligibility, the birds available for training and the composition of validation sets. Common definite labels stayed fixed. The comparison cannot isolate an effect of label reversal or apportion the change in skill among these other differences.

## Red Kite identity and grouping

**Locally checked in Phase 6A.** We used the 359 eligible Analysis B rows for 180 Red Kite surrogate keys. For each key we sorted its records by year and compared the full sequence of tuples (year, binary label, sex, supplied size). We compared the recorded decimal values without rounding. The fold and key were excluded from the matching criteria. Each key belonged to one fold.

Exactly **48 keys formed 15 groups** with identical retained histories. Seven groups contained two keys, four contained three, three contained five and one contained seven. **Eleven groups** spanned more than one validation fold. These values match the additional review.

This comparison uses only eligible observations. The [preflight](preflight.md) used a stricter match on all released source columns and found 41 retained keys from repeated source profiles. Those counts refer to different definitions. Neither check compares complete original tracking histories or establishes that two rows describe the same physical bird.

The source README describes one individual per row. We retained this assumption and every surrogate key. The grouped design guarantees separation for the released keys. Separation of physical birds depends on the source identity assumption. Matching profiles alone establish neither duplicate identity nor individual leakage.

## Structural size across the three systems

**Source documentation checked locally.** The Red Kite README entries for `data.csv` and `size` specify one row per individual and tarsus length centered by ringer and sex means. The same README describes `predvalssize.csv` as a hypothetical prediction grid. Its uncentered presentation values cannot recover individual tarsus measurements.

**Collaborator review and decision.** Kseniia reports that neither raw individual tarsus lengths nor values centered only by ringer are available. The team retained the supplied adjusted trait. Original American Kestrel wing chord and Eurasian Skylark short tarsus retain sex-related differences in mean size. Kite centering removes those mean differences at the source reference level. Other sex-associated information, for example differences in spread, may remain. This also does not guarantee equal sex-specific means in a selected subset.

**Interpretation.** LR-Size therefore asks a different biological question in kites, where it uses adjusted size, than in the other studies, where size can also reflect mean differences between sexes. The source centering parameters cannot be independently estimated within the training folds. Fold-local scaling in v1 cannot undo that transformation. This is an upstream preprocessing limitation. The evidence does not demonstrate use of migration labels in centering or target-label leakage. Measurement, sampling and label differences also constrain any attribution of performance to species biology.
