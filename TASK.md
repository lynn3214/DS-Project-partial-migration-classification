# Partial Migration — Capstone Project Task Brief

**Project:** UCAS Data Science Capstone (two-person team)  
**Current milestone:** Proposal presentation, **18 November 2026**  
**Current phase:** Pre-experiment dataset feasibility audit  
**Status:** Proposed research design; not yet validated against raw data

## 1. Research context and proposed scope

**Working title:** *How Reliable Are Trait-Based Predictions of Partial Migration? A Comparative Study Across Three Bird Systems*

**Question:** How much out-of-sample information do simple biological traits (sex, structural size, and, where available, age or body mass) provide about an individual's *observed* migratory versus resident status? How consistently can such predictive gains be assessed across study systems with different sampling and measurement processes?

This is **retrospective, out-of-sample classification of observed migration status**, not prospective forecasting of future migration events. Migration-status labels may have been derived from GPS tracking or stable isotopes; those are not interchangeable measurements. Do not claim causal mechanisms, direct biological differences between species, or transferable generalization based solely on differences in model scores.

**The scientific contribution is not yet established.** Prior studies have already reported associations between sex, size, age, environment, and migration strategy. A potential contribution is a careful, comparable evaluation of *predictive reliability and its limits*, conditional on data suitability. Novelty must be further checked against the literature before being claimed.

## 2. Candidate study systems and primary sources

| System | Original study | Official data DOI | Proposed traits and considerations |
| --- | --- | --- | --- |
| Red kite (*Milvus milvus*) | Witczak et al. (2024) | https://doi.org/10.5281/zenodo.10479283 | Sex; tarsus length; age class, if present; potentially repeated bird-year observations; GPS-derived migration labels |
| American kestrel (*Falco sparverius*) | Ranck et al. (2023) | https://doi.org/10.5061/dryad.dfn2z3570 | Sex; wing length; body mass if present; isotope-based winter strategy labels; adult sample may preclude useful age contrast |
| Eurasian skylark (*Alauda arvensis*) | Hegemann et al. (2015) | https://doi.org/10.5061/dryad.b5k00 | Sex; tarsus/wing length; body mass and age if present; isotope-based assignments, possible uncertain labels and repeat records |

These are **candidates**, not approved modeling datasets. Study descriptions, file inventories, field names, observation counts, license terms, and label definitions must be verified against the primary files and original publications. Do not import numbers from papers as if they were counts in the downloaded analysis tables.

## 3. Responsibilities and immediate purpose

The biology collaborator leads scientific motivation, interpretation of the original ecological studies, and biological validity of traits/labels. The technical collaborator leads dataset access and structure audit, reproducibility, and the proposed evaluation design. Scientific interpretation, final scope, and research decisions are shared.

**Immediate objective:** Produce an evidence-based answer to whether each dataset could support the proposed task, **without conducting predictive experiments**. The audit informs the team discussion and the November 18 proposal; it is not a substitute for biological review.

## 4. Audit checklist, per dataset

1. **Provenance and access:** DOI landing page, exact files, publication/metadata links, version/date, licenses and redistribution restrictions, actual download status, checksums if files are obtained.
2. **Structure:** file formats, sheet/table names, row counts, column names and types, field units/definitions, README/codebook details, and relationships between tables.
3. **Observation unit and independence:** distinguish individual bird, bird-year, bird-season, capture/measurement, and repeated measurements; verify existence/meaning of bird IDs and year/season; count unique birds and records only when validated.
4. **Outcome:** locate migrant/resident/unknown status or reconstructability; verify coding, biological assignment method, uncertainty/thresholds, missing labels, and risk of selection bias after dropping unknowns. **Do not invent or redefine labels.**
5. **Candidate predictors:** locate sex, tarsus/wing length, age, body mass; inspect missingness, coding, units, and potential proxy variables; flag measurements taken after the migration event or with unknown timing.
6. **Leakage and comparability:** status-assignment variables (e.g. isotope values) must not be used as predictors; flag reused birds across folds, post-outcome information, group/time confounding, non-independent observations, and differences in label or trait meaning across systems.
7. **Feasible validation:** assess whether individual-grouped CV is structurally possible, whether classes and independent groups are sufficient for meaningful folds, and whether temporal holdout or label-threshold sensitivity analyses appear possible. **Do not create permanent splits or evaluate models in this phase.**
8. **Ethics:** check license, attribution, and risks from publishing sensitive animal locations or otherwise restricted raw data.

Record *both* what was confirmed and what remains unknown. Treat absent columns, ambiguous variable meanings, and failed downloads as unresolved or blocking issues, not as permission to invent assumptions.

## 5. Evidence and reporting standards

For important claims, distinguish:
- **FILE-VERIFIED:** inspected downloaded data or bundled metadata; cite file path, sheet/table and field, and the audit method.
- **SOURCE-VERIFIED:** supported by a DOI page, paper, README, or license page, but not confirmed in raw records; cite title/URL and the source's specific claim.
- **INFERRED:** a clearly labeled interpretation to verify with the biology collaborator.
- **UNRESOLVED:** unknown, inaccessible, ambiguous, or conflicting.

Use *actual measured dataset counts* when available; never substitute original-paper sample size for audit counts. Do not use model fitting or predictive scores to decide which datasets appear suitable. Do not describe file access as successful unless files were opened and inspected.

## 6. First-phase deliverables

Preferred repository layout (adjust if necessary; keep it minimal):

```text
TASK.md
reports/
  dataset_audit.md
  source_manifest.md
  unresolved_questions.md
  schema_inventory.csv
scripts/
  audit_datasets.py       # or minimal per-dataset scripts, only if needed
requirements.txt         # only if external packages are required
data/
  raw/                   # downloaded files; do not commit automatically
.gitignore               # exclude downloaded raw data / temporary artifacts as appropriate
```

Minimum content:
- **`reports/dataset_audit.md`**: per-system audit, a side-by-side feasibility matrix, major threats to validity, and a provisional recommendation (**READY FOR DESIGN / CONDITIONAL / BLOCKED**) with reasons. “Ready” means suitable to *design* an evaluation, **not** validated for modeling or scientifically comparable.
- **`reports/source_manifest.md`**: each DOI, exact download URLs where obtainable, file paths, license/version evidence, status of each download/inspection, checksums when feasible.
- **`reports/schema_inventory.csv`**: dataset, source file, sheet/table, field, dtype, unit/meaning if documented, nonmissing/missing counts, and evidentiary status; do not fabricate fields.
- **`reports/unresolved_questions.md`**: issues requiring the biology collaborator's judgment, remaining access failures, and decisions needed before freezing an evaluation protocol.
- **Minimal reproducible descriptive audit scripts** with clear commands to rerun. Use relative paths; keep downloaded originals unchanged.

If time or access constraints prevent full auditing, prioritize verified facts and clearly labeled blockers over completeness.

## 7. Explicit non-goals and guardrails

**Do not** train or compare classifiers, tune hyperparameters, compute Brier/AUROC, perform inferential hypothesis testing, manufacture labels, combine species into a pooled learning table, assign final train/test splits, or write results as though experiments have been conducted.

**Do not** edit original raw datasets; disclose restricted/sensitive ecological coordinates; install large pipelines or unrelated frameworks; create Git commits, push, or publish data unless separately authorized.

The planned (future) evaluation may consider a training-prevalence baseline, logistic regression with prespecified trait groups, optional random forest, bird-grouped cross-validation, Brier score / baseline-relative improvement, AUROC, uncertainty, and sensitivity analyses. **These are plans only** and depend on audit findings.

## 8. What counts as a successful first audit

The team can answer, with documented evidence, for **each** candidate dataset:

1. Can the source files actually be obtained and inspected, and under what terms?
2. Is the migration-status outcome well-defined and available for analysis?
3. Are bird identity, time, core traits, and the effective independent sample size sufficiently understood?
4. What would prevent a fair and reproducible out-of-sample evaluation?
5. Which biological questions must be clarified before committing to one, two, or three systems?

A credible **CONDITIONAL** or **BLOCKED** conclusion is preferable to unsupported confidence. This phase ends with an audit report and an informed team decision, not model results.
