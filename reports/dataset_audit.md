# Phase 1 Structural Feasibility Audit

Audit scope: local structural inspection only. No modeling, predictive evaluation, or splits. Generated inventory: `reports/schema_inventory.csv` (165 field rows). Counts below come from opening the local files in `nussem1` with pandas; no paper sample sizes are substituted.

## Evidence levels

- **FILE-VERIFIED**: parsed local file/sheet; row/column counts and missingness are in `schema_inventory.csv`.
- **SOURCE/README-VERIFIED**: meaning stated in bundled documentation.
- **UNRESOLVED**: biological interpretation not established by available documentation.

## Red kite (*Milvus milvus*)

**FILE-VERIFIED:** `data/raw/Red Kite/data.csv`, semicolon-delimited, 381 × 22; `predvalssize.csv`, semicolon-delimited, 100 × 3. README.csv is semicolon-separated documentation with `Dataset`/`Description` content, not an analysis table; it says `data.csv` rows are individuals and `predvalssize.csv` contains hypothetical prediction values. `data.csv` columns are year-indexed `state15`–`state20`, `age15`–`age20`, `int15`–`int20`, and `sex`, `size`, `f`, `d`. It has no explicit bird ID. README describes `size` as centered tarsus length in mm, `sex` codes 1=female/2=male, state codes (1 alive migrant, 2 alive resident, 3 dead migrant, 4 dead resident, 5 dead unknown phenotype), and age codes. Those definitions are documented, but raw state fields mix survival and migration and do not supply a simple per-year observed label. Individual grouping cannot be independently verified by ID; row-as-individual is README-claimed. `f`/`d` and intervals may encode follow-up/survival information and are not established as safe predictors.

**Readiness: CONDITIONAL.** Structure and README meanings are available; individual identity linkage, label timing/uncertainty, predictor timing and survival-related leakage require study-method validation. Prediction-input table is derived/hypothetical and not bird observations.

## American kestrel (*Falco sparverius*)

**FILE-VERIFIED:** `Localdata_pub.xlsx` opens with sheets `READ ME` (1 × 29) and `Localdata_pub` (391 × 31). The main table has 391 records; candidate identity/time columns `band`, `date`, `Year`, `SeasonSampled`; candidate biological fields `Sex`, `BirdMass`, `WingLength`, `Age`; assignment-related fields `R1`, `R2`, `strategy`, `R1..LOOCV.`, `R2..LOOCV.`, `AssignedStrategy`; isotopes `dO`, `dD`; and `Size`, `Anomaly`. Main-sheet missing counts include `LabID` 138, `WingLength` 21, `dD` 2, `dO` 133, `DateWashed`/`DateEquilibrated`/`DateEncapsulated` 216 each, `SampleMass` 157, and `Notes` 348; all fields and exact counts are in inventory. README says a row is an individual sample indexed by USGS band code and capture date, explains `band`, `BoxID`, `newOrRecap`, isotope/assignment families and describes `Size` as sex-adjusted mass. It does not establish whether repeated band-date records are independent, exact outcome mapping/threshold, nor measurement timing relative to status.

**Readiness: CONDITIONAL.** Candidate ID, date and outcome-related columns are present; repeated birds need grouping by `band`. Label coding/uncertainty and whether traits precede status assignment remain to be verified. Exclude isotope and assignment-derived variables from trait predictors.

## Eurasian skylark (*Alauda arvensis*)

**FILE-VERIFIED:** Workbook has `raw data all post winter` (186 × 37), `birds with pre-winter data` (52 × 29), and `assortative mating` (17 × 14). Candidate fields in the post-winter sheet include `ring`, `date`, `year`, `repeated(unknown included)`, `repeated`, `assignment_20`, `assignment_25`, `sex`, `BM`, `Wing`, `Tarsus_short`, age-related fields. Pre-winter and pair sheets are separate analytic subsets/contexts; row overlap and relationships are not assumed. Missingness is inventoried per field. `ring` and `year` are candidate grouping/time fields, but ID semantics and label definitions are not verified from bundled docs available in this audit. `assignment_*` are evidently assignment-related by name; do not treat as outcome codes or predictors until README/paper confirms definitions.

**Readiness: CONDITIONAL.** Rich candidate fields and time exist, but label thresholds, repeats, sheet relationships, bird-level independence and trait timing require source-method verification.

## Readiness matrix

| System | Tables opened | Candidate ID/time | Candidate label | Provisional status |
|---|---|---|---|---|
| Red kite | 381×22 source table; 100×3 prediction input | No ID field; README says rows are individuals | `state15`–`state20` combine phenotype and survival | CONDITIONAL |
| American kestrel | 391×31 main sheet; 1×29 documentation sheet | `band`, `date`, `Year` (README supports band/date sample identity) | `strategy`, `AssignedStrategy` and R1/R2 family | CONDITIONAL |
| Eurasian skylark | 186×37, 52×29, 17×14 | `ring`, `year` candidates | `assignment_20`, `assignment_25` candidates | CONDITIONAL |

## Cross-system risks

Label construction differs or is unresolved across systems; GPS/state coding and isotope assignment are not interchangeable. Repeated records can leak bird identity unless validated IDs drive grouping. Assignment/isotope fields and post-outcome data risk leakage. No validated counts of independent birds or comparable label distributions are asserted. Precise spatial fields should not be republished. No dataset is READY FOR DESIGN until label definitions, valid independent IDs and predictor timing are confirmed.

## Reproducibility

Environment verified: pandas 2.3.1, openpyxl 3.1.5. Run:

```bash
conda run -n nussem1 python scripts/audit_datasets.py --raw-dir data/raw --output reports/schema_inventory.csv --errors reports/audit_errors.txt
```

The script treats README files as documentation, selects CSV delimiter per file, inventories all Excel sheets, and logs errors per file. It does not change source files, infer labels, model, or split.

## Phase 2 semantic update

Semantic definitions, validated local field frequencies, publication methods, and remaining biological uncertainties are documented in [semantic_audit.md](semantic_audit.md). The earlier Phase 1 readiness text is superseded where it described labels/IDs as entirely unverified: Red Kite README and publication define state codes; Kestrel README supports band/date sample identification and strategy-field families; Skylark Dryad/paper confirm isotope-derived labels and 20%/25% thresholds. None is READY FOR DESIGN because stable ID/target/timing and label semantics are not sufficiently harmonized or fully verifiable for the proposed comparison. All three remain CONDITIONAL for separate, carefully specified designs.
