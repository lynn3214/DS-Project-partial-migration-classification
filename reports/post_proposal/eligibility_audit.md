# Targeted Eligibility Audit (Conditional)

## Red Kite: fourth calendar year onward

README defines age class 4 as adult >3CY. In the available table, age columns align by suffix to annual state columns (e.g., age17/state17); this is a candidate year alignment supported by matching column suffixes and README's year-specific descriptions, but is not a per-bird calendar-date crosswalk. `f` maps capture-year codes (1=2015…6=2020); state columns correspond 2015–2020. The exact relation of the individual's capture year/age origin to each state requires the publication supplement or data-level key.

Conditional screen: same-year `ageYY == 4` and state `1` or `2` (alive migrant/resident), without assuming an undocumented tag class rule. Counts by state year:

| year suffix | age=4 rows | alive labeled | migrant (state 1) | resident (state 2) | dead states 3–5 | missing state among age=4 |
|---|---:|---:|---:|---:|---:|---:|
| 2015 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2016 | 30 | 0 | 0 | 0 | 0 | 30 |
| 2017 | 51 | 29 | 16 | 13 | 1 | 21 |
| 2018 | 111 | 59 | 31 | 28 | 5 | 47 |
| 2019 | 204 | 113 | 51 | 62 | 9 | 82 |
| 2020 | 328 | 158 | 73 | 85 | 10 | 160 |

These are row-year candidates, not unique-bird counts; same row can recur across years. No individual key exists, so bird-grouped evaluation and one-bird selection cannot be implemented traceably. Fourth calendar year onward is plausible from 1CY/2CY/3CY/adult (>3CY) coding but state suffix alignment and eligibility relative to tagging remain conditional. Adult-tagged birds' actual age is not recoverable from these columns. Proposed nestling fourth-winter/adult first post-tag winter distinction cannot be applied because tagged-as-nestling/adult class is not an explicit field. 118/60/58 is not reproduced; the supplied candidate rules yield varying year-specific row counts above, and no rule justifies selecting a particular year or aggregating all years into that count.

## Kestrel and Skylark

Kestrel repeated-label distinction and Skylark 20/25 cross-tab are in `label_cross_tabs.csv`; current repeated summary counts distinct category strings, including `Undetermined`, and must not be read as definite Resident↔Migrant changes. A future correction should calculate definite-only transitions separately. Skylark 20/25 cross-tab is generated from actual rows; unknown-to-definite changes are assignment-rule changes, not model selection. Candidate inclusion flow is blocked pending adult eligibility and label timing rules for both species.

## Evaluation infrastructure

The grouped evaluation utility is tested synthetically only. It requires caller-supplied groups and indices, rejects group overlap, fits imputation/scaling within a scikit-learn pipeline on training rows, computes prevalence from training labels only, and has independent train/evaluation weights. It does not generate split indices or decide scientific eligibility.

## Phase 2B verified age and candidate counts

**README-VERIFIED:** Every `ageYY` field uses codes 1=1CY, 2=2CY, 3=3CY, 4=adult (>3CY). Therefore code 4 is a pooled adult category, not exactly fourth calendar year; it persists in later years. Inspection confirms adult-coded rows in 2015=0, 2016=30, 2017=51, 2018=111, 2019=204, 2020=328. `ageYY` and `stateYY` align by year suffix; `f` separately denotes coded capture year. The data contain no tagging-category/actual bird ID field.

**Conditional rule used (not final eligibility):** for each suffix year, age code 4 and state 1/2. The script `scripts/post_proposal/phase2b_audit.py` writes stable `RK_ROW_0001`… surrogate IDs from original immutable row order, then converts to long format. README supports one row per individual, so these IDs are deterministic row surrogates, not tracking IDs. Candidate bird-years=359 across 180 surrogate rows; earliest eligible adult state per surrogate=180, labels 120 Migrant/60 Resident. This earliest-observed-adult rule does not implement the partner's separate adult-tagged-first-post-tag winter / nestling-tagged fourth-CY winter rule because tagging class and tag date are unavailable.

The partner's 118/60/58 is **CONFLICT with this conditional candidate** (180 birds, 120/60); it remains **UNVERIFIED**, since target year and inclusion logic differ or are unspecified. Do not tune the rule to reproduce it. Candidate yearly flow in `red_kite_year_flow.csv`; long and one-per-bird records in corresponding CSVs. Strict target-winter scenario cannot be constructed absent tagging date/category crosswalk.
