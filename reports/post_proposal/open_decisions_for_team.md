# Open Decisions for the Research Team

## 1. Red Kite adult eligibility (must decide before defining the population)

**Verified:** README says one row per individual; states are annual combinations of phenotype and mortality. `f` is capture year code and ages are annual 1CY–adult categories, but no bird ID is present. The proposed 118/60/58 count was not reproduced because its eligibility rule and row-to-calendar alignment are unspecified. **Options:** (a) use first recorded adult-year state; (b) use a specified adult follow-up state for nestling-tagged birds and a documented first adult winter for adult-tagged birds; (c) omit Red Kite until ID/date alignment is obtained. These yield potentially different populations and survival selection. Biology input: exact capture/tagging timeline and target winter definition.

## 2. One bird versus bird-year

**Kestrel evidence:** 391 samples, 361 band values, repeated samples occur; 364 records are Resident/Migrant and 27 Undetermined. Earliest raw row is not an adult-eligibility rule. **Skylark:** 186 rows, 129 rings, repeated years; 20% assignment has 107 definite rows and 79 unknown; 25% has 121 definite and 65 unknown. **Options:** one prespecified eligible sample per bird (equal bird weighting, discards within-bird information) or all eligible bird-years grouped by bird (more records, dependence and unequal weighting remain). Decide the scientific target first; group separation alone does not solve weighting or temporal dependence.

## 3. Label uncertainty and Skylark sensitivity

Hegemann methods describe 20% tails as primary assignment and 25% as alternative; 25% changes definite-label coverage. Keep unknowns visible and consider a sensitivity analysis only if agreed. For Kestrel, exact `AssignedStrategy` construction and assignment confidence need methods/supplement review. Decide whether the target is isotope-assigned strategy or independently observed migration; current evidence supports the former only.

## 4. Predictors and timing

Proposed Kestrel wing length is missing for 21/391 rows; Skylark `Tarsus_short` missing for 1/186. Red Kite `size` is corrected/centered tarsus measure. Confirm measurement timing and whether these measurements precede the target winter. Confirm that sex is coded/available comparably and no assignment procedure used proposed predictors.

## 5. Validation unit (must freeze before model training)

If the goal is unseen birds, partitions must keep every bird wholly in one side. Red Kite currently lacks a file ID; Kestrel band and Skylark ring permit candidate grouping. No diagnostic folds were generated because scientifically eligible adult samples are not established. Team must define eligible rows, label treatment, grouping key, minimum class/group requirements, and whether evaluation weights birds or records before creating folds.

## Phase 2B evidence update

- Red Kite README makes code 4 the pooled >3CY adult category, not exact 4CY. Conditional same-year adult plus alive-state screen gives 359 bird-years / 180 surrogate birds; earliest-per-surrogate gives 180 (120 migrant, 60 resident). It does not reproduce 118/60/58. Decide the intended target winter and whether row-surrogate identity is sufficient; tag category/date is not in the supplied table.
- Kestrel repeated birds partition into 7 definite R↔M change birds, 1 resident↔undetermined bird, and 18 stable definite-label birds (26 total repeated bands). These are isotope-assignment category changes, not verified behavior switches.
- Skylark crosstab: 51 M/M, 56 R/R, 6 unknown→M, 8 unknown→R, 65 unknown/unknown; no definite conflicts. The 25% rule only converts 14 unknown records to definite labels in this table.
- Adult-eligible samples for Kestrel/Skylark remain unverified. Therefore no diagnostic folds should be generated until adult eligibility and outcome timing are agreed.
