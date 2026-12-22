# Post-Proposal Scientific Data Audit

Status: **PARTIAL**. Reproducible descriptive outputs exist; scientifically eligible adult samples and fold diagnostics remain blocked where definitions/IDs are inadequate. No model fitting, metrics, or final splits were produced.

## Sources and reproducibility

Inputs: Red Kite `data.csv` and `README.csv`; Kestrel `Localdata_pub.xlsx` and `README.md`; Skylark workbook three sheets. Earlier semantic report records publication evidence. Run `conda run -n nussem1 python scripts/post_proposal/run_audit.py`. Outputs in this directory are descriptive; `earliest_raw_record_per_id_NOT_ADULT_FILTERED` is a placeholder only and must never be treated as an eligible sample. Repeat-level IDs are in `internal_repeated_observations_with_ids.csv`; share aggregate summaries instead.

## Verified sample facts

- Red Kite: 381 rows, no explicit ID. README claims one row per individual. `state15`–`state20` combine migrant/resident/dead/unknown phenotype. Annual missing values cannot be recoded as unknown phenotype. Proposed adult 118/60/58 is **UNVERIFIED**: eligibility and annual alignment rule were not sufficiently specified, and no ID validates independent birds.
- Kestrel: 391 records, 361 band values, 30 additional rows beyond one per band; 26 repeated bands (18 with one distinct label, 7 with two, 1 with three distinct `AssignedStrategy` values). Labels: Resident 225, Migrant 139, Undetermined 27. Binary-labeled records=364. Sex complete; WingLength missing 21. README defines row as band/date sample and assignment fields as isotope/bootstrap strategy assignments. This is not independent tracking truth.
- Skylark: 186 post-winter records, 129 rings; 41 repeated rings (21 with one distinct `assignment_20` value, 16 with two, 4 with three distinct values including missing categories as represented). `assignment_20`: resident 56, migrant 51, unknown 79; `assignment_25`: resident 64, migrant 57, unknown 65. Binary rows 107 and 121 respectively. Tarsus_short missing 1; sex complete. 20%/25% refer to isotope distribution-tail assignment rules, not model sampling fractions. Source methods and Dryad usage notes cited in `semantic_audit.md`.

## Red Kite eligibility audit

The source table has age columns but lacks an explicit tagging-year field separate from coded `f`; README maps `f` codes to capture calendar years and age columns to annual ages. Methodology says birds were tagged as nestlings or breeding adults; exact row-level tagging class/timing cannot be reconstructed from the supplied table alone. Nestling fourth-winter and adult first-winter rules are therefore candidate assumptions, not verified eligibility rules. Death, transmitter failure, study-end and missing annual states can cause differential availability. No 118/60/58 reproduction was attempted by tuning conditions. Stepwise inclusion flow is blocked pending a documented target winter and row identity crosswalk.

## Candidate units and predictors

| System | One eligible bird | Bird-year | Main limitation |
|---|---|---|---|
| Red Kite | Not currently constructible | Not currently constructible | No ID; adult state alignment and mortality eligibility unresolved |
| Kestrel | In principle, after prespecified adult/sample rule | In principle, grouping by band | Repeated samples, isotope-derived outcome, WingLength missingness, exact strategy provenance |
| Skylark | In principle, after choosing year/sample | In principle, grouping by ring | Repeated winter assignments, unknown labels, sheet overlap, timing |

Red Kite adjusted tarsus is documented; Kestrel wing-length exists but has 21 missing values; Skylark tarsus exists with one missing. Their measurement constructs are not established as comparable. Timing relative to target winter remains incomplete. Avoid isotope/assignment-derived predictors and future survival/follow-up variables.

## Evaluation feasibility

No folds or split indices were produced. Kestrel and Skylark have candidate grouping columns, but valid eligible populations and exact target construction are not frozen. Red Kite unseen-bird grouping cannot be verified with an explicit ID. Stratified grouped partitions, fold class coverage and small-fold stability must be checked after team defines valid samples. Grouped separation prevents bird overlap but does not resolve within-bird dependence, unequal row weighting, temporal confounding, or selection/survival bias. Record-weighted scores would give frequent birds greater influence; bird-weighted scoring requires an explicit aggregation estimand.

## Verification and limitations

Executed successfully: `conda run -n nussem1 python scripts/post_proposal/run_audit.py`. Earlier `conda run -n nussem1 python -c ...` inspections verified band/ring counts, label frequencies, predictor missingness, and repeat label diversity. A separate exploratory command failed due to an undefined variable in its Red Kite diagnostic expression; it did not change data or outputs. No raw file changes detected as part of this script (read-only). No folds/models/results created. The reports do not verify repository licenses/versions or the exact Kestrel label threshold; obtain repository metadata and full methods/supplement before protocol freeze.

## Phase 2B corrections

README `age15`–`age20` explicitly codes 4 as the combined adult category (>3CY), not exactly 4CY. Data show code 4 persists longitudinally; state-year columns align by suffix. A conditional same-year age4 plus alive state (1 migrant/2 resident) produces 359 bird-years from 180 deterministic row-surrogate birds. Earliest qualifying observed adult state per surrogate yields 180 records (120 migrant, 60 resident). This is **not** the partner's proposed tag-relative rule, because tagging category/date is absent. Therefore 118/60/58 is not reproduced; discrepancy is documented rather than forced.

Red Kite surrogate IDs are stable from original row order and explicitly not original biological identifiers. README's individual-row claim supports conditional identity only; no tracking ID allows independent deduplication or external validation. Kestrel repeated records: 26 repeated bands partition as 7 with definite Resident↔Migrant labels, 1 Resident↔Undetermined, 18 stable definite labels; categories count birds, not transitions, with chronological order by date. Skylark cross-tab: 51 migrant→migrant, 56 resident→resident, among unknown-at-20% rows 6 become migrant and 8 resident at 25%, 65 remain unknown; no definite conflicts.

Generated by `scripts/post_proposal/phase2b_audit.py`. Real-data split feasibility remains blocked for the partner's target rule; no folds generated. Synthetic tests pass (5/5); this pipeline verification is separate from scientific candidate validation.
