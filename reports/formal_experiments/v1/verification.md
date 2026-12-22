# Independent numerical verification | PASS

The full experiment and a second run in a fresh directory each completed 120 combinations under the same frozen v1 manifest. Numerical verification uses a separate implementation in [verify_v1.py](../../../scripts/post_proposal/verify_v1.py). It does not import training code or the runner's metric functions. This is independent recomputation from the stored outputs by the same project team. The repeat fit tests determinism of the original implementation.

## Provenance and execution

The local manifest was written at 2026-12-19 03:43:40.904654 UTC. The primary run began at 03:43:47.841310 and ended at 03:43:57.722313 UTC. The replay ran from 03:44:04.784485 through 03:44:14.520378 UTC. Both logs reference SHA-256 `6e5630dafc18f7fb23e68dd11fe09ef6169c7afad8376acb289b097bba1026bd`. All 23 frozen hashes and the package versions passed the runner's checks. The manifest records the local Git error because this working directory had no accessible Git repository. These timestamps document local ordering, without independent time certification.

The initial test suite passed 10 tests in 1.99 s. The extended pre-freeze run passed 15 in 3.47 s. A post-run check passed 15 in 3.44 s. The cases include synthetic repeated birds, a hand-computed weighted loss and bootstrap with duplicate draws, normalization, training-only scaling and encoding, validation-label changes, class and overlap failures, invalid or incomplete inputs, earliest eligible selection, and deterministic probability and fold checks. The separate delivery check also rejected a deliberately altered checksum in a temporary copy before output creation or prediction. No frozen file was edited.

## Reconciliation

| Check | Evidence | Status |
|---|---|---|
| Source reconstruction | CSV dictionary reader and openpyxl cells reproduced 920 B records across the four definitions, including source keys, years, original labels, targets, sex and size. Selecting minimum years recovered all 665 A memberships and aligned folds. | PASS |
| Counts and exclusion flows | All eight rows match sample and flow endpoints. Sequential exclusions sum to source slots. Repeated threshold populations and A/B overlap prevent summing memberships as unique animals. | PASS |
| Individual separation | All 24 splits had no shared bird key, both classes on each side, at least 26 validation birds and at least 11 migrant and 15 resident contributors. No fallback. | PASS |
| Coverage | Each of 1,585 observation memberships has one probability for each of five models. All 7,925 entries match the frozen keys, targets, evaluation weights and folds. All are finite and in range. | PASS |
| Training | All 3,170 training weights match the per-bird normalization. Mean of per-bird training label means reproduced each prevalence to 2.78 × 10⁻¹⁶. | PASS |
| Fits | Per run, 24 baselines, 72 logistic fits and 24 forests. Logistic fits used 4–16 iterations. No failed fits, fit warnings, invalid predictions or discarded combinations. | PASS |
| Fold diagnostics | All 180 rows match with maximum absolute error 3.20 × 10⁻¹⁶ or less. Supplementary rescoring adds 60 rows to the 120 primary combinations. | PASS |
| Pooled scores and intervals | All 60 rows, including both B scoring modes, match to 2.88 × 10⁻¹⁵ or less. All BSS draws were defined. | PASS |
| Clean replay | Maximum absolute difference was zero for the 7,925 predictions, 180 fold rows, 60 pooled rows and 24 iteration rows. | PASS |

The verifier computes weighted row losses from the saved probabilities. It derives BSS as the absolute improvement divided by the baseline loss. RF gain is the paired LR-Both loss minus forest loss. In place of summing sampled cluster blocks, the independent bootstrap samples sorted bird indices with replacement and counts each bird's multiplicity. It expands these counts over the associated rows, multiplies by the evaluation weights and applies matrix multiplication to all five losses. Identical draws apply to all models and both B scoring modes. It checks every percentile endpoint and undefined-ratio count. The 120,000 defined BSS entries are 60 score rows times 2,000 replicates, with shared draws. Absolute tolerance is 10⁻¹² and relative tolerance is zero. Different timestamps are expected.

## What this establishes

There were no material numerical discrepancies. The single preflight concern about matching kite profiles and its treatment are preserved in [preflight](preflight.md). No post-freeze scientific correction or amendment was needed. A documentation link check during assembly found this report pending. The final delivery check covers links and numerical tables.

**NOT VERIFIED** by these checks are the identity of the original tracked kites beyond released row keys, independent reconstruction of isotope assignments or upstream tarsus adjustments, external replication, performance under alternative folds, or uncertainty from repeated model fitting. These limits do not change the numerical status. See [limitations](limitations.md).

[Verification rows](tables/07_verification.csv) · [Recomputed scores](independent_metrics.csv) · [Verification hashes](verification.json) · [Original run](run/run.json) · [Replay](replay/run.json) · [Commands](README.md)
