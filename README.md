# How reliably do sex and size identify partial migration?

UCAS Data Science Capstone · Xinhui and Kseniia

We asked whether sex and structural size improve the classification of migration status for birds held out of training. We compared each model with the migrant proportion in its training fold, separately within three studies. The target is a recorded winter status. These data support retrospective comparisons within the study samples.

**The largest improvement occurred in Eurasian Skylarks under the 20% assignment rule.** With one eligible observation per bird, the combined logistic model reduced squared probability error by 13.38% on the original split. It beat the baseline on 96 of 100 additional splits, with a mean reduction of 9.24%. The original estimate was near the upper end of the split distribution.

[Formal results](reports/formal_experiments/v1/results.md) · [Primary PDF](deliverables/kseniia_results_review_v1/Experimental_Results_Briefing.pdf) · [Supplementary results](reports/supplementary_analyses/v1/supplementary_results.md) · [Two-page supplement](reports/supplementary_analyses/v1/Phase_6B_Briefing.pdf)

## Study design and results

The [frozen v1 protocol](reports/post_proposal/evaluation_protocol_v1.md) specifies three-fold validation with disjoint bird keys. **A** uses the first eligible complete adult record for each bird. **B** uses all eligible adult years with equal total weight per bird. The models share folds and eligible cases. Sex-only, size-only and combined logistic regressions accompany a fixed random forest benchmark.

The table shows Brier skill scores (BSS) for the combined logistic model. BSS measures the relative reduction in mean squared probability error against training prevalence. Positive values favor the model. The final two columns give the means for the subsequent 100-partition sensitivity analysis.

| Study and assignment | Birds | Eligible bird-years | v1 A | v1 B | Repeat A | Repeat B |
|---|---:|---:|---:|---:|---:|---:|
| Red Kite | 180 | 359 | +0.82% | −0.02% | −0.10% | −0.50% |
| American Kestrel | 315 | 335 | −0.45% | −0.12% | +0.65% | +0.87% |
| Eurasian Skylark 20% | 78 | 106 | +13.38% | +12.63% | +9.24% | +9.16% |
| Eurasian Skylark 25% | 92 | 120 | +4.21% | +6.15% | +4.70% | +5.46% |

![Original Brier skill and the distribution over 100 additional bird partitions](reports/supplementary_analyses/v1/figures/01_split_sensitivity.png)

The formal analysis used a single partition and 2,000 paired bird-bootstrap draws with fixed predictions. The [supplementary plan](reports/supplementary_analyses/v1/supplementary_protocol.md) was specified after review of v1. It varies fold assignment and refits the models on the same birds. Its percentile ranges describe split sensitivity. The supplement also reports [accuracy, balanced accuracy and class counts](reports/supplementary_analyses/v1/figures/03_confusion_matrices.png) at a fixed probability cutoff of 0.5.

### Interpretation

- The two skylark samples overlap. All 106 shared bird-years kept the same definite label. The 25% rule added 14 birds and changed the composition of the folds.
- Kites have tracking-based labels. Kestrels and skylarks have isotope assignments. The released kite tarsus measurement had already been centered by ringer and sex. Separation of kite identities relies on one bird per source history.
- Sampling, measurement and outcome definitions differ across studies. The comparisons do not establish biological causes or performance in new populations. See the [review](reports/formal_experiments/v1/independent_review.md) and [limitations](reports/formal_experiments/v1/limitations.md).

## Data sources

| Study | Source dataset | Rights recorded by DataCite |
|---|---|---|
| Witczak et al. | [Sex and size shape the ontogeny of partial migration](https://doi.org/10.5281/zenodo.10479283) | [CC BY 4.0](https://api.datacite.org/dois/10.5281/zenodo.10479283) |
| Ranck et al. | [Sex, body size, and winter weather explain migration strategies in a partial migrant population of American Kestrels](https://doi.org/10.5061/dryad.dfn2z3570) | [CC0 1.0](https://api.datacite.org/dois/10.5061/dryad.dfn2z3570) |
| Hegemann et al. | [Causes and consequences of partial migration in a passerine bird](https://doi.org/10.5061/dryad.b5k00) | [CC0 1.0](https://api.datacite.org/dois/10.5061/dryad.b5k00) |

The rights entries above refer to source datasets and were checked on 22 December 2026. We filtered observations, derived analysis units and summarized predictions. The [historical source audit](reports/source_manifest.md) records the original checksums and links to the papers. [TASK.md](TASK.md) describes the initial proposal stage. The formal protocol supersedes the early design drafts.

## Reproducibility

The repository contains code, tests, verification records, figures and aggregate results. Raw downloads, individual histories, row-level weights, fold assignments, individual predictions and collaborator archives stay local. Historical manifests preserve the original paths and checksums, including references to those local files. The original experiment predates Git initialization, as recorded in its manifest.

### Run the tests without research data

Use Python 3.10.18 and the package versions in [requirements.txt](requirements.txt). Run from the repository root. Skip environment creation if the environment already exists.

```sh
conda create -n nussem1 python=3.10.18 pip
conda activate nussem1
python -m pip install -r requirements.txt
python -m pytest -q tests/post_proposal
```

### Rebuild the frozen inputs locally

Obtain the source files from the dataset links above. Match the paths and SHA-256 values in the [freeze manifest](reports/formal_experiments/v1/freeze_manifest.json). The early inventory also used the Red Kite prediction grid.

```text
data/raw/
  American Kestrel/Localdata_pub.xlsx
  American Kestrel/README.md
  Eurasian Skylark/data+Hegemann+et+al+Partial+migration.xlsx
  Red Kite/data.csv
  Red Kite/README.csv
  Red Kite/predvalssize.csv
```

The commands below create a private working directory and verify the regenerated samples and training weights against the original manifest. Run them in the activated environment from a clean checkout. The source files stay in place. This step does not fit any models.

```sh
origin="$PWD"
work=$(mktemp -d)
formal=reports/formal_experiments/v1
(
  set -e
  cd "$work"
  ln -s "$origin/data" data
  ln -s "$origin/scripts" scripts
  ln -s "$origin/tests" tests
  mkdir -p reports/post_proposal "$formal"
  cp "$origin/reports/post_proposal/evaluation_protocol_v1.md" reports/post_proposal/
  cp "$origin/$formal/decisions.md" "$origin/$formal/preflight.md" "$formal/"
  python -m scripts.post_proposal.phase4a_build
  python -c "from scripts.post_proposal.formal import prepare; prepare()"
  cp "$origin/$formal/freeze_manifest.json" "$formal/"
  python -c "from scripts.post_proposal.formal import guard; print(len(guard()['files']), 'frozen entries verified')"
)
echo "$work"
```

Keep this directory private. The [formal run guide](reports/formal_experiments/v1/README.md) and [supplement guide](reports/supplementary_analyses/v1/README.md) document the original runs and checks for a complete local workspace. Full prediction checks require the corresponding local artifacts. The [formal verification record](reports/formal_experiments/v1/verification.md) and [supplementary verification record](reports/supplementary_analyses/v1/verification.md) summarize the archived checks.
