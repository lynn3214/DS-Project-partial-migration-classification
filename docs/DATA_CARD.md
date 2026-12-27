# Data card

**How Reliable Are Trait-Based Predictions of Partial Migration?**<br>
UCAS Data Science · Fall 2026 · Formal v1 and supplementary analyses

[Project overview](../README.md) · [Frozen definitions](../reports/post_proposal/evaluation_protocol_v1.md) · [Sample flow](../reports/formal_experiments/v1/frozen/flow.csv) · [Input manifest](../reports/formal_experiments/v1/freeze_manifest.json)

## What the records represent

Each eligible record links an adult bird, an observation year, sex, a structural size measurement and a recorded migration status. The outcome describes a winter in the source study. The year of capture can differ from the calendar year in which that winter began. We kept the studies separate because their measurements and methods of assigning status differ.

## Sources and attribution

| Study | Original data and licence | Paper | Input used |
|---|---|---|---|
| Red Kite (*Milvus milvus*) | Witczak, Kormann, Schaub, Oppel & Grüebler (2024). [Sex and size shape the ontogeny of partial migration](https://doi.org/10.5281/zenodo.10479283), Zenodo, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | [Witczak et al.](https://doi.org/10.1111/1365-2656.14051) | Annual age and state fields in `data.csv`, with `README.csv` |
| American Kestrel (*Falco sparverius*) | Ranck, Garsvo, Schwartz, Reynard, Kohn & Heath (2023). [Sex, body size, and winter weather explain migration strategies in a partial migrant population of American Kestrels](https://doi.org/10.5061/dryad.dfn2z3570), Dryad v2, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | [Ranck et al.](https://doi.org/10.1093/ornithology/ukad019) | `Localdata_pub` worksheet and source README |
| Eurasian Skylark (*Alauda arvensis*) | Hegemann, Marra & Tieleman (2015). [Causes and consequences of partial migration in a passerine bird](https://doi.org/10.5061/dryad.b5k00), Dryad v1, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | [Hegemann et al.](https://doi.org/10.1086/682667) | `raw data all post winter` worksheet |

The licences refer to the source datasets. The project reshaped annual records, filtered eligible observations, harmonised status codes, assigned local keys and folds, and calculated weights and aggregate statistics. The [source inventory](../reports/source_manifest.md) records file identities from an earlier audit. The [project overview](../README.md#data-sources) links the subsequent rights metadata.

## Eligibility and labels

We required a valid bird key and year, a definite label, recorded sex and a finite size value. Absolute lengths had to be positive. The pipeline stops on duplicate eligible bird-years. All models use the same complete cases within an analysis. We used the published status fields directly, with migrant coded 1 and resident 0.

- **Red Kite.** The source contains 381 histories with six annual slots each for 2015–2020. We retained the adult age class beyond the third calendar year, with live GPS-derived states 1 or 2. Of 724 adult slots, 340 lacked a state and 25 recorded death. The remaining 359 observations entered Analysis B. The supplied `size` is tarsus length in mm centred by ringer and sex. Negative values are valid deviations. Raw lengths and the centring means needed for a within-fold reconstruction were unavailable.
- **American Kestrel.** From 391 records, sequential exclusions removed 10 summer records, 27 undetermined outcomes and 19 missing wing measurements. We used adult spring records and definitive `AssignedStrategy` labels. The study combined known status with talon isotope inference. The workbook describes an 80% bootstrap criterion for assignment. This concerns label construction. We used unflattened wing chord (`WingLength`, mm) and retained the recorded 118 mm value under the same eligibility rule.
- **Eurasian Skylark.** Adult eligibility follows the post-winter breeding sample from 2006–2009. We used short tarsus length (`Tarsus_short`, mm). The published `assignment_20` and `assignment_25` fields reflect the lower and upper tails of annual claw isotope distributions. Of 186 records, the rules respectively excluded 79 and 65 unknown assignments, followed by one missing measurement in each sample. The percentages denote tail widths. They do not specify the fraction of migrants.

## Analysis units and sample sizes

Analysis A uses one earliest eligible complete adult record per bird. This record need not describe the bird’s first adult winter. Analysis B includes all eligible bird-years and gives each bird the same total weight. Longer follow-up can reflect selective survival or recapture.

| Study and rule | A birds | A migrants | A residents | B bird-years | B migrants | B residents | Birds with multiple years | Birds with both labels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Red Kite | 180 | 120 | 60 | 359 | 171 | 188 | 109 | 36 |
| American Kestrel | 315 | 125 | 190 | 335 | 134 | 201 | 18 | 4 |
| Eurasian Skylark 20% | 78 | 33 | 45 | 106 | 51 | 55 | 20 | 9 |
| Eurasian Skylark 25% | 92 | 39 | 53 | 120 | 57 | 63 | 20 | 9 |

Counts are unweighted. [Source table](../reports/formal_experiments/v1/tables/01_samples.csv). All 106 shared Skylark bird-years retained the same definite labels. The 25% rule added 14 records from 14 additional birds. Adding the two Skylark samples would double-count birds. Recorded changes in status alone cannot establish behavioural switching.

## Timing, independence and interpretation

Kite measurements preceded migration according to the study review. Kestrel and skylark measurements generally followed the winter being classified. Individual dates relative to migration could not be confirmed for every record. Restricting the analysis to adult structural size reduces some timing concerns, although feather wear and moult may affect wing chord. Post-winter mass could reflect the outcome, and comparable age information was limited. The models used only sex and size. They excluded identifiers, year, age, survival, mass, isotope measurements and assignment probabilities.

Band or ring codes define kestrel and skylark groups. Each kite source row provides one surrogate bird key. Among 180 eligible kite keys, 48 shared retained histories across 15 groups, of which 11 spanned folds. Matching histories alone cannot establish duplication. The grouping guarantee applies to recorded keys. Physical independence depends on the source convention of one bird per row. See the [identity review](../reports/formal_experiments/v1/limitations.md).

## Ethics, privacy and access

This secondary analysis used existing research records. Public results report aggregates. Keep original identifiers, capture locations, individual trajectories, linked fold assignments and individual predictions in a private workspace. Avoid publishing combinations of fields that could identify a location or a bird. Obtain originals via the dataset links above and follow the [reproduction guide](REPRODUCIBILITY.md). Preserve source attribution when redistributing permitted derivatives.
