# Phase 6A documentation record | Formal v1

The design and all numerical artifacts remain at v1. Phase 6A documented a review, checked two descriptions against the frozen sample manifest and prepared material for joint interpretation. There was no model training, tuning, new split, resampling or recalculation of formal estimates.

## Scope of the edits

- `results.md` explains what centering means for size-only interpretation, why common skylark labels can coexist with different groups and how to interpret matching kite histories. The five numerical tables retain their earlier cells.
- `limitations.md` records Kseniia's source review and the limits of inference about individual identity and eligibility.
- `presentation_findings.md` adds those qualifications to the briefing. The repository `README.md` links to both new records.
- [Independent review](independent_review.md) distinguishes the additional review of twelve uploaded files, earlier local verification, collaborator evidence and the two local checks. The agreement was to keep the adjusted kite predictor and current analyses. Broader protocol approval is not inferred.

The four revised repository documents were outside both the original freeze and the post-experiment verification checksum lists. These original records were retained unchanged. The SHA-256 values below apply to repository files. For package paths and hashes, see `PACKAGE_INVENTORY.csv` in the sharing folder.

| Repository file under `reports/formal_experiments/v1/` | Prior SHA-256 | Revised SHA-256 |
|---|---|---|
| `results.md` | `bed35bef1ce53fb8f9eaf5f3738204db9070d5397a10bd1b92ad570f8e35f375` | `5123af5975084229420bf45c3f6dbf751338e7822fbc839976ebedd6575b28db` |
| `limitations.md` | `2dbf0bce44f73854709a1bf23a9bfaf38b6c1a633546c665b4e05b541b265be7` | `4f0fe5d02774afa506e6f885c46b2204e70856ac90a80fec8a59ea4b11210467` |
| `presentation_findings.md` | `e2bde25946054b118871e497ea8780898f3e12c9a8b39a9d88b1174b5a45ee12` | `2088d7736618d5edd7e1aa18603be5737581f6e39cfb465cd266f92514e62286` |
| `README.md` | `4bc859f83bf8187d33908235fade8628bf5b3160e3e6ec17d47d62ef2119106b` | `425f439ff12d60931eeeab5bcfeb9d1aa926a4762e6a4b906e18c32e3a0d0b03` |
| `independent_review.md` | `New document` | `98391563496a95e0b462abc677fe7ac80828254941755f1302e689f3cc499e4c` |

## How to follow original references in the sharing package

The three scientific documents have package-local links in the sharing copy. One reference to the earlier source audit is given as a repository path. All formal tables, pooled data and twelve figure files are unchanged. The new PDF summarizes aggregate evidence. Raw observations, individual predictions, source keys and replay directories are excluded.

The original protocol, decisions, verification and preflight records are exact copies. **Relative links in these originals refer to the source repository.** The guide below gives their equivalents, including the files intentionally left in the repository. In the archive, paths in this list start at the package root.

| Original document | Original reference | Where to look |
|---|---|---|
| Protocol | `../formal_experiments/v1/freeze_manifest.json` | `04_methodology_and_verification/freeze_manifest.json` |
| Decisions | `../../post_proposal/evaluation_protocol_v1.md` | `04_methodology_and_verification/evaluation_protocol_v1.md` |
| Verification | `preflight.md` | Same folder as the verification record |
| Verification | `limitations.md` | `01_scientific_results/limitations.md` |
| Verification | `tables/07_verification.csv` | `02_results_tables/07_verification.csv` |
| Verification | `../../../scripts/post_proposal/verify_v1.py` | Repository only, under `scripts/post_proposal/` |
| Verification | `independent_metrics.csv`, `verification.json`, `run/run.json`, `replay/run.json`, `README.md` | Repository only, relative to `reports/formal_experiments/v1/` |
| Preflight and independent review | Frozen sample, flow and count files | Repository only, under `reports/formal_experiments/v1/frozen/`. See table 01 in the package for aggregate counts. |

Every path inside the original freeze manifest identifies a repository source. The manifest contains file names and digests, without any embedded source data. The post-experiment verification row counts refer to the original runs. The additional cross-environment differences are reported separately and have not been locally confirmed.
