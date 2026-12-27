# Reproducing the partial migration analyses

[Project overview](../README.md) · [Data card](DATA_CARD.md) · [Model card](MODEL_CARD.md) · [Primary protocol](../reports/post_proposal/evaluation_protocol_v1.md) · [Supplementary protocol](../reports/supplementary_analyses/v1/supplementary_protocol.md)

## Choose a check

| Goal | Requirements | What the check establishes |
|---|---|---|
| Check the published results | Public repository, Python and pinned dependencies | Agreement among aggregate files, recorded fold diagnostics, model summaries and the README |
| Reconstruct the frozen inputs | Five source files, a separate working directory and the same environment | Agreement of samples, folds, training weights and other inputs with 23 frozen entries |
| Reproduce the analyses | Successful input reconstruction and local processing time | A fresh formal run, a deterministic replay, 100 additional partitions and checks against the archived numerical outputs |

## Verification status

The original team’s [formal verification](../reports/formal_experiments/v1/verification.md) and [supplementary verification](../reports/supplementary_analyses/v1/verification.md) document the original runs. A subsequent Windows 10 audit used Python 3.10.18 with all eight pinned dependencies. The 24 synthetic tests, formal delivery check and supplementary audit passed on a private copy. The supplementary audit checked 7,925 original and 792,500 repeated saved predictions. Its maximum absolute discrepancy was 1.42 × 10⁻¹⁴ against a tolerance of 10⁻¹². The public verifier also passed on the v1.1 documentation candidate.

In a separate Windows reconstruction from local source copies, the 14 non-generated entries matched directly. The nine regenerated inputs differed only in CRLF versus LF line endings. After converting those nine files to LF in the isolated copy, all 23 entries passed the original checksum guard. The Windows checks did not refit the research models.

## 1. Public verification

Start in the repository root. The commands below use Conda for isolation. An equivalent virtual environment with the exact interpreter and packages also works. The four historical manifests check byte-level identity. Preserve original line endings when extracting the release or cloning on Windows.

```sh
conda create -n migration-review python=3.10.18 pip
conda activate migration-review
python -m pip install -r requirements.txt
python -m pytest -q tests/post_proposal
python -m scripts.verify_public
```

Expected results for this release include 24 passing tests and a final public-check PASS. The [verifier](../scripts/verify_public.py) checks the environment, hashes of 76 distinct public files, 60 original scores, the corresponding replay, 6,000 supplementary scores and 552 summaries. It checks zero overlap as **reported** in 24 original and 2,400 additional fold diagnostics. It also compares the README’s BSS and classification tables with the archived CSVs.

The verifier uses the project’s summary function and aggregate scores. It cannot inspect individual assignments, recompute Brier loss from individual predictions or independently establish field labels. A checksum mismatch calls for checking versions and line endings. Keep the original manifests intact.

## 2. Obtain the source files privately

Use the source landing pages and follow their access instructions. Sign in through the provider if requested. Keep credentials out of the repository. Download the original file bytes without opening and saving the workbooks. Place the five files at these exact relative paths.

| Dataset | Paths under the repository root |
|---|---|
| [Red Kite, Zenodo record 10479283](https://doi.org/10.5281/zenodo.10479283) | `data/raw/Red Kite/data.csv` and `data/raw/Red Kite/README.csv` |
| [American Kestrel, Dryad v2](https://doi.org/10.5061/dryad.dfn2z3570) | `data/raw/American Kestrel/Localdata_pub.xlsx` and `data/raw/American Kestrel/README.md` |
| [Eurasian Skylark, Dryad v1](https://doi.org/10.5061/dryad.b5k00) | `data/raw/Eurasian Skylark/data+Hegemann+et+al+Partial+migration.xlsx` |

The Skylark provider may display spaces in the filename. Rename the local copy to use the literal plus signs shown above. The early source inventory lists a Red Kite prediction grid. The [formal freeze manifest](../reports/formal_experiments/v1/freeze_manifest.json) requires only the five files above.

## 3. Reconstruct and validate the inputs

Use Bash on Linux, macOS or WSL. The commands below use Bash syntax. For byte-level comparisons, prefer a native Linux or macOS interpreter with LF-preserving files. Windows Python can write CRLF even under Git Bash. If a hash differs, compare line endings separately and record any discrepancy. A normalised comparison alone is insufficient. If CRLF is the only difference, convert only the regenerated files in the isolated copy to LF and rerun the original guard without changing its manifest. Activate the environment from step 1. Run this block from the original repository root, keeping the same shell open for subsequent blocks. It checks the five original files, creates a fresh private directory and copies only the scripts, tests and documents needed for the analysis. The source data are linked. The preparation step writes derived files only inside the new directory.

```bash
origin="$PWD"
work=$(mktemp -d)
formal=reports/formal_experiments/v1
supp=reports/supplementary_analyses/v1
printf 'Private working directory: %s\n' "$work"
(
  set -eu
  test -n "$work" && test -d "$work" || exit 1
  python - <<'PY'
from pathlib import Path
from hashlib import sha256
import json
files = json.loads(Path("reports/formal_experiments/v1/freeze_manifest.json").read_text())["files"]
raw = {p: h for p, h in files.items() if p.startswith("data/raw/")}
if len(raw) != 5:
    raise ValueError("Unexpected raw file count")
for name, expected in raw.items():
    if sha256(Path(name).read_bytes()).hexdigest() != expected:
        raise ValueError("Check original file and version for " + name)
print("5 source files verified")
PY
  cd "$work"
  ln -s "$origin/data" data
  cp -R "$origin/scripts" "$origin/tests" .
  mkdir -p reports/post_proposal "$formal" "$supp"
  cp "$origin/reports/post_proposal/evaluation_protocol_v1.md" reports/post_proposal/
  cp "$origin/reports/semantic_audit.md" reports/
  cp "$origin/$formal/"*.md "$formal/"
  cp "$origin/$supp/supplementary_protocol.md" "$supp/"
  python -m scripts.post_proposal.phase4a_build
  python -c "from scripts.post_proposal.formal import prepare; prepare()"
  cp "$origin/$formal/freeze_manifest.json" "$formal/"
  python -c "from scripts.post_proposal.formal import guard; print(len(guard()['files']), 'frozen entries verified')"
)
```

Continue only after seeing **23 frozen entries verified**. The historical freeze predates repository initialisation. Its Git status records that fact. Use the preserved manifest as the reference. Record the submission commit separately. The public tree already contains output directories and a supplement lock, so the production commands below must run in the fresh workspace.

## 4. Reproduce the original evaluation

The following commands fit the original models and their replay in the private directory. The verification step reconstructs labels and recomputes metrics using a separate implementation. The final command checks local links and figures in the reconstructed tree.

```bash
(
  set -eu
  cd "${work:?Finish step 3 first}"
  python -m scripts.post_proposal.formal run run
  python -m scripts.post_proposal.formal run replay
  python -m scripts.post_proposal.verify_v1
  python -m scripts.post_proposal.figures_v1
  python -m scripts.post_proposal.check_delivery_v1
)
```

Check for 60 pooled score rows and a successful verification record before proceeding. The primary split uses seed 204. The conditional bird bootstrap uses seed 205 and 2,000 draws.

## 5. Reproduce the supplementary analyses

The first command creates a new supplementary lock from the verified working copy. The next command refits the original specifications on seeds 1001–1100. Adjust the worker count from 1 to 8 according to local capacity. The replay checks seed 1001 again and contributes no additional score row.

```bash
(
  set -eu
  cd "${work:?Finish steps 3 and 4 first}"
  python -m scripts.post_proposal.phase6b prepare
  python -m scripts.post_proposal.phase6b run --workers 2
  python -m scripts.post_proposal.phase6b_score all
  python -m scripts.post_proposal.verify_phase6b replay
  python -m scripts.post_proposal.verify_phase6b audit
  python -m scripts.post_proposal.figures_phase6b
)
```

The historical briefing ZIP and `README_FOR_KSENIIA.md` are collaboration materials. The numerical workflow above does not require them. Keep private predictions, assignments and checkpoints out of the public release.

## 6. Compare fresh and archived outputs

From the same shell, compare matching rows and numeric columns at absolute tolerance 1e−12 and zero relative tolerance. The command checks original pooled results, classification errors, all repeated scores and the summary distributions. New timestamps, archive metadata and hashes of regenerated logs can differ.

```bash
python - "${origin:?}" "${work:?}" <<'PY'
from pathlib import Path
import sys
import pandas as pd
archive, fresh = map(Path, sys.argv[1:])
formal = "reports/formal_experiments/v1"
supp = "reports/supplementary_analyses/v1"
for file in [
    f"{formal}/run/pooled.csv",
    f"{supp}/classification_metrics/v1_scores.csv",
    f"{supp}/classification_metrics/v1_confusion.csv",
    f"{supp}/repeated_cv/scores.csv",
    f"{supp}/tables/split_sensitivity.csv",
]:
    def read(root):
        return pd.read_csv(root / file, float_precision="round_trip")
    pd.testing.assert_frame_equal(read(archive), read(fresh), check_exact=False, atol=1e-12, rtol=0)
    print("PASS", file)
PY
```

Retain the working directory privately if a discrepancy needs investigation. Check the environment, source hashes, split seeds and row order before interpreting differences. Preserve the archived output files.
