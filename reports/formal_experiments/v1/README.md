# Partial migration | Formal experiments v1

Start with [verified findings](results.md), [presentation briefing](presentation_findings.md) and [limits](limitations.md). All outputs are local. Keep sample keys and predictions internal. Charts and aggregate tables omit source bands, rings and locations.

The [additional review](independent_review.md) distinguishes earlier numerical verification, external review claims, two local descriptive checks and Kseniia's feedback on adjusted tarsus. The [documentation record](documentation_revision.md) traces the Phase 6A edits. The frozen design and numerical outputs are unchanged.

## Evidence map

- [Frozen protocol](../../post_proposal/evaluation_protocol_v1.md), [decisions](decisions.md), [preflight](preflight.md) and [manifest](freeze_manifest.json) document the design before fitting. The earlier candidate is preserved separately.
- [Samples](frozen/samples.csv) identify each bird, source row, year, original label, outcome, features, fold and evaluation weights. [Flow](frozen/flow.csv), [counts](frozen/summary.csv), [folds](frozen/folds.csv), [training weights](frozen/training_weights.csv) and [settings](frozen/config.json) fix the comparison. Kite annual, sequence and history counts are under `frozen/`.
- [OOF probabilities](run/oof.csv), [fold diagnostics](run/fold_metrics.csv), [pooled scores and limits](run/pooled.csv), [iterations](run/iterations.csv) and [run status](run/run.json) are the original exports. The matching second run is under `replay/`. [Verification](verification.md) explains the separate calculations.
- Tables cover [samples and sequential exclusions](tables/01_samples.csv), [A](tables/02_A.csv), [B by bird](tables/03_B_bird.csv), [B by record](tables/04_B_record.csv), [skylark populations](tables/05_skylark.csv), [RF versus LR-Both](tables/06_rf.csv) and [independent checks](tables/07_verification.csv).
- The [figure directory](figures/) contains six editable SVGs with corresponding 3840 × 2160 PNGs at 300 dpi. [Presentation notes](presentation_findings.md) give their intended reading order.

The prediction key is system, rule, analysis, obs and model. The observation key may recur across A and B and across skylark rules. Group on bird within a system and rule. Fold zero in summary tables denotes pooling. The two B weight rows share the same fitted probabilities. The columns bs, delta, bss and rf_gain are on their original scales. Multiply bss by 100 for percentage display. Suffixes _lo and _hi give conditional percentile limits. RF gain is populated only on RF rows. Zero-valued baseline delta and skill are definitional when BS is positive.

## Commands and environment

Run from the project root. All Python commands used the existing nussem1 environment through Conda. The manifest pins Python 3.10.18, numpy 2.2.6, scipy 1.15.2, scikit-learn 1.7.1, pandas 2.3.1, openpyxl 3.1.5, threadpoolctl 3.6.0, matplotlib 3.10.5 and pytest 8.4.2. No downloads are needed.

The historical preparation and freeze commands below belong to the original sequence. Preparation was repeated after checking shared kite profiles. The final preparation matched all eight Phase 4A samples and rechecked the 96 earlier diagnostic rows. The test suite was extended before freezing. Both preparation and freeze refuse to overwrite v1.

```sh
conda run -n nussem1 python -m pytest -q tests/post_proposal
conda run -n nussem1 python -c "from scripts.post_proposal.formal import prepare; prepare()"
conda run -n nussem1 python -m pytest -q tests/post_proposal
conda run -n nussem1 python -m scripts.post_proposal.formal freeze
conda run -n nussem1 python -m scripts.post_proposal.formal run run
conda run -n nussem1 python -m scripts.post_proposal.formal run replay
conda run -n nussem1 python -m scripts.post_proposal.verify_v1
conda run -n nussem1 python -m scripts.post_proposal.figures_v1
conda run -n nussem1 python -m pytest -q tests/post_proposal
conda run -n nussem1 python -m scripts.post_proposal.check_delivery_v1
```

For a read-only check of the existing delivery, run the last command. To redo the independent arithmetic and tables from saved outputs, run verify_v1. It reads both run directories and replaces only the derived verification records and seven CSV tables. The figure command checks the verified file hashes before regenerating charts.

## Refit safely in a clean working directory

The runner checks all frozen hashes and package versions before fitting and after scoring. It refuses existing output directories. The following shell sequence reuses the source, scripts and tests through local symlinks, copies the frozen evidence and reports, and leaves the original runs in place. Run this from the original project root. Preserve the complete original workspace for comparison.

```sh
origin="$PWD"
work=$(mktemp -d)
dest=reports/formal_experiments/v1
mkdir -p "$work/$dest" "$work/reports/post_proposal"
ln -s "$origin/data" "$work/data"
ln -s "$origin/scripts" "$work/scripts"
ln -s "$origin/tests" "$work/tests"
ln -s "$origin/reports/semantic_audit.md" "$work/reports/semantic_audit.md"
cp reports/post_proposal/evaluation_protocol_v1.md "$work/reports/post_proposal/"
cp -R "$dest/frozen" "$dest/freeze_manifest.json" "$dest"/*.md "$work/$dest/"
(
  set -e
  cd "$work"
  conda run -n nussem1 python -m scripts.post_proposal.formal run run
  conda run -n nussem1 python -m scripts.post_proposal.formal run replay
  conda run -n nussem1 python -m scripts.post_proposal.verify_v1
  conda run -n nussem1 python -m scripts.post_proposal.figures_v1
  conda run -n nussem1 python -m scripts.post_proposal.check_delivery_v1
)
```

The reproduced run logs have new timestamps. Compare numerical columns to the archived versions with absolute tolerance 1e-12 and zero relative tolerance. The reporting scripts are downstream of the protocol freeze. A change to any frozen scientific input or implementation requires a separate version and an explanation.
