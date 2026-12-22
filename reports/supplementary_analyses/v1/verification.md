# Phase 6B verification record

**PASS · 20 December 2026**. All 100 planned repetitions ran. There were no failed or substituted seeds. The analysis used the existing nussem1 environment and local frozen inputs. The software checks below were performed within the project. They do not constitute external validation by another research group.

## Design integrity

The supplementary plan, fit code, assignments, fold checks and original formal v1 files were fingerprinted before the supplementary fits. The local lock records 08:43:53 UTC. The 100-seed run started at 08:45:51 UTC and finished at 08:51:55 UTC with six workers. These are local timestamps. The team already knew the original results when it specified the supplement.

- The formal guard matched all 23 freeze entries and 20 earlier verification entries. These sets overlap. The supplement also checks the saved original v1 tree. The seed 204 assignments were recovered exactly. Its stored out-of-fold predictions supplied the reference scores.
- Each of four study populations had 101 distinct partitions including v1, even after allowing permutations of the three fold names. Within each population the A and B analyses shared the same bird assignments. The two skylark rules were split separately.
- All 2,400 new validation folds had zero overlap of bird keys between training and validation. The smallest validation set had 26 birds. Every validation fold included at least 11 migrant contributors and 15 resident contributors. A bird can contribute both labels in B. The Red Kite key depends on the one-history-per-row convention.
- There were 2,400 training-prevalence calculations and 9,600 predictive fits, comprising 7,200 logistic fits and 2,400 random forests. Logistic fits used 3–18 iterations. Each three-fold repetition produced one held-out probability per record and model. There were 7,925 reference probabilities and 792,500 new probabilities, all finite and between zero and one. None equaled 0.5.
- The 1,585 analysis rows in each repetition include overlapping units and rules. They must never be presented as 1,585 unique birds.

## Reconstruction and numerical checks

A separate implementation reconstructed shuffled class allocation, A-to-B membership and training prevalence from the frozen rows. For B, each training bird contributed its mean observed response once. The verifier counted predicted classes with integer-coded cells, recalculated weighted and raw confusion counts, and computed Brier losses and classification measures from saved probabilities. It used separate arithmetic for split summaries and quantiles.

| Comparison | Maximum absolute difference |
|---|---:|
| Evaluation weights | 0 |
| Fold training prevalence | 4.44 × 10⁻¹⁶ |
| Reference scores | 2.84 × 10⁻¹⁵ |
| Repeated scores | 7.20 × 10⁻¹⁵ |
| Summary values | 1.42 × 10⁻¹⁴ |
| Absolute tolerance | 1.00 × 10⁻¹² |

All 60 reference rows, 6,000 repeated score rows, 60 reference confusion rows and 552 distribution summaries passed. Each reported distribution has 100 finite values. The RF comparison is defined only on RF rows. The eight metric-specific tables agree with the corresponding rows of the complete summary.

A deterministic replay of seed 1001 used the original fitting routine. All 7,925 probabilities matched exactly, as did the iteration counts. This replay was excluded from the distributions. The separate scoring implementation did not independently reimplement the estimators. The post-proposal test suite passed all 24 tests.

## Interpretation

These checks establish reproducibility and arithmetic consistency under the frozen sample definitions. The repeated partitions reuse the same outcomes and observations. Uncertainty about label accuracy, eligibility, upstream kite centering, physical bird identity and other populations remains. Neither a split percentile nor a win count provides a significance test.

The [full report](supplementary_results.md), [diagnostics](repeated_cv/fold_checks.csv) and [score summaries](tables/split_sensitivity.csv) are available alongside this document. The project stores the exact commands, file hashes, split assignments, model outputs and replay record separately.
