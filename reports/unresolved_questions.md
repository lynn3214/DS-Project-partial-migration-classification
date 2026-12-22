# Phase 2 Unresolved Questions

## Migration ecology collaborator: priority review

1. **Outcome target:** Should this proposal predict a directly tracked annual phenotype (Red Kite), or an isotope-derived winter-strategy assignment (Kestrel/Skylark)? These are different targets and cannot be presented as equivalent observed labels.
2. **Independent unit:** Can a stable Red Kite individual key be recovered or supplied? For Skylark, should the target be one bird-winter, one sample, or longitudinal strategy history? Confirm band/ring uniqueness and recaptures.
3. **Assignment uncertainty:** For Kestrel, what exact R1/R2, bootstrap/LOOCV and `AssignedStrategy` procedures/cutoffs apply, and what does `Resident.` encode? For Skylark, verify `assignment_20/25` and ambiguous/claw-piece cases.
4. **Timing and predictors:** Confirm capture/measurement dates for sex, tarsus/wing, mass and age relative to the preceding winter and status assignment; decide whether post-outcome/follow-up variables (`d`, `int*`, age/state histories, isotope fields) are excluded.
5. **Common feature:** Is sex plus tarsus length the defensible shared comparison, given Kestrel's sex-adjusted mass `Size` and species-specific size measures? Should Kestrel be excluded from that comparison or analyzed as a separate operationalization?

## Specific outstanding checks

- **Red Kite:** Verify Zenodo 10.5281/zenodo.10479283 version/license and confirm source record/file correspondence. Retrieve or document an individual key. Resolve first-observation/entry missingness and survivorship/censoring; avoid treating blank annual state as unknown phenotype. Confirm whether prediction target is current annual state or transition to residence.
- **Kestrel:** Inspect complete article methods/supplement for isotope assignment thresholds and timing; obtain Dryad repository version/license metadata. Clarify `Resident.` versus `strategy`, `AssignedStrategy`, R1/R2 and recapture semantics. Verify if all 391 rows are 391 samples, and define grouped outcome per band.
- **Skylark:** Confirm exact mapping of 20% and 25% rules to fields in the workbook; validate ring IDs and overlap/duplicates across sheets. Confirm trait timing/units and how multiple years for one bird enter the target.

## Design decisions before Phase 2 closes

- State explicitly whether labels are observed tracking classifications or isotope-derived assignments; retain unknown/undetermined as uncertainty, not a fabricated binary class.
- If proceeding, prefer separate within-study analyses with bird-grouped evaluation. Do not create final splits during audit.
- Restrict predictors to measurements available at the chosen prediction time. Exclude isotope values, assignment probabilities, status-derived fields and future survival/follow-up variables.
- Harmonize Sex + Structural Size only after biological review of measurement construct and timing; report non-comparability where measures differ.
