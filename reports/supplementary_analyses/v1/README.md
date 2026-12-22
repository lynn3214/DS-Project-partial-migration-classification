# Phase 6B | Supplement to formal v1

Start with the [two-page briefing](Phase_6B_Briefing.pdf) and [full findings](supplementary_results.md). The [plan](supplementary_protocol.md) records the post-v1 decisions. See [verification](verification.md) for scope and results. The [original results](../../formal_experiments/v1/results.md) and [formal protocol](../../post_proposal/evaluation_protocol_v1.md) remain the primary record.

**For discussion** use the [aggregate ZIP](../../../deliverables/Partial_Migration_Phase6B_Supplement.zip) and its [reading guide](README_FOR_KSENIIA.md). The ZIP excludes individual keys, source files, assignments and probabilities. It includes the same report, two-page PDF, three figures in PNG and SVG, summary tables, per-seed aggregate scores, diagnostics, verification notes and a checksum list. The protocol link is converted to a file reference in the ZIP. The original project file remains locked.

## Reading the evidence

- [Original scores](classification_metrics/v1_scores.csv) and [confusion cells](classification_metrics/v1_confusion.csv) come directly from the original stored v1 out-of-fold probabilities. The key combines system, rule, analysis, scoring weight and model. [Repeated scores](repeated_cv/scores.csv) add the split seed. Bird weighting is primary in both A and B. B record weighting reuses the same probabilities.
- [Full distributions](tables/split_sensitivity.csv) add the metric to the original key. All rates, BSS and classification differences use fractions. Multiply by 100 to express a rate as a percentage or a difference in rates as percentage points. The reference percentile already uses 0–100. The pair of percentile columns describes the 100 new partitions only. The strict positive count is used for BSS. The above_zero_tol and ties_zero counts use a tolerance of 1e−12 for differences. The ties field in the pooled score files counts probabilities exactly equal to 0.5.
- [BSS](tables/01_bss.csv), [accuracy](tables/02_accuracy.csv), [balanced accuracy](tables/03_balanced_accuracy.csv), [migrant recall](tables/04_migrant_recall.csv), [resident recall](tables/05_resident_recall.csv), [accuracy gain](tables/06_delta_accuracy.csv), [balanced accuracy gain](tables/07_delta_balanced_accuracy.csv) and [RF gain](tables/08_rf_gain.csv) are exact subsets. RF gain is BS(LR-Both) minus BS(RF). The full table additionally contains Brier scores and absolute improvement against prevalence.
- [Lock](supplement_manifest.json), [fold checks](repeated_cv/fold_checks.csv), [run log](repeated_cv/run.json), [logistic iterations](repeated_cv/iterations.csv), [replay](replay_check.json) and [verification results](verification.json) record the analysis. The internal `repeated_cv/assignments.csv.gz` links aliases to folds. Each `repeated_cv/internal/seed_*.npz` holds probabilities in the frozen sample row order and the model order listed in the lock. It also holds fold numbers, the seed and iteration records. Retain these files locally.

## Commands and versions

Run from the project root. All project Python commands used the existing Conda environment `nussem1`. The locked versions are Python 3.10.18, NumPy 2.2.6, pandas 2.3.1, SciPy 1.15.2, scikit-learn 1.7.1, threadpoolctl 3.6.0, matplotlib 3.10.5, openpyxl 3.1.5 and pytest 8.4.2. The optional two-page PDF uses local XeLaTeX with Fira Sans and Libertinus Serif. No network access is required.

### Check the existing results without fitting

```sh
conda run -n nussem1 python -m pytest -q tests/post_proposal
conda run -n nussem1 python -c "from scripts.post_proposal.verify_phase6b import audit; print(audit())"
conda run -n nussem1 python -m scripts.post_proposal.package_phase6b check
```

All 24 tests passed. The independent calculation checked all 2,400 repeated validation folds, 800,425 probabilities including the reference, 6,060 metric rows and 552 summaries. The archive check verifies the v1 sources, locked plan, 100 checkpoints, analysis tables, aggregate columns, internal links and all 25 ZIP entries.

### Commands used to produce the analysis

The following are the production commands. The reference step also runs inside `phase6b_score all`. The standalone reference step allowed inspection during the repeat fits. Preparation refuses to replace an existing lock. The runner checks checkpoints before resuming and refuses to rerun a completed analysis.

```sh
conda run -n nussem1 python -m scripts.post_proposal.phase6b prepare
conda run -n nussem1 --no-capture-output python -m scripts.post_proposal.phase6b run --workers 6
conda run -n nussem1 python -m scripts.post_proposal.phase6b_score reference
conda run -n nussem1 python -m scripts.post_proposal.phase6b_score all
conda run -n nussem1 python -m scripts.post_proposal.verify_phase6b replay
conda run -n nussem1 python -m scripts.post_proposal.verify_phase6b audit
conda run -n nussem1 python -m scripts.post_proposal.figures_phase6b
conda run -n nussem1 python -m scripts.post_proposal.report_phase6b
conda run -n nussem1 python -m scripts.post_proposal.package_phase6b pdf
conda run -n nussem1 python -m scripts.post_proposal.package_phase6b build
conda run -n nussem1 python -m scripts.post_proposal.package_phase6b check
```

The deterministic replay refits seed 1001 once and is excluded from the 100 repetitions. The audit command above writes the verification record. Rendering, report generation and packaging are downstream of numerical verification. PDF pages were also visually inspected after rendering with Ghostscript.

### Refit in a separate workspace

To reproduce the scientific run, start in a fresh copy of the project with the complete verified v1 tree. Keep the scripts, tests, raw files, source reports and v1 metadata at their existing relative paths. In that copy, start the new supplement directory with only `supplementary_protocol.md`, `README_FOR_KSENIIA.md` and `verification.md` from this directory. The latter two are the archived narrative documents. Execute the production commands there. Check numerical columns against the archive at absolute tolerance 1e−12. Recheck the actual run times before distributing any new verification notes. Timestamps, PDF metadata, compressed files and their hashes may differ across runs. Never overwrite the original analysis to prepare a refit.
