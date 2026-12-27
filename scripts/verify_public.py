"""Reconcile public v1 aggregates and README results. No downloads or model fits."""
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd

from .post_proposal import formal
from .post_proposal.phase6b_score import summarize

V = Path("reports/formal_experiments/v1")
S = Path("reports/supplementary_analyses/v1")
INDEX = ["system", "rule", "analysis", "weight", "model"]
LABELS = {
    "adult_alive": "Red Kite",
    "adult_spring": "American Kestrel",
    "rule20": "Eurasian Skylark 20%",
    "rule25": "Eurasian Skylark 25%",
}
ATOL = 1e-12


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def load(path):
    return pd.read_csv(path, float_precision="round_trip")


def equal(a, b, label):
    np.testing.assert_allclose(a, b, rtol=0, atol=ATOL, err_msg=label)


def check_manifests():
    paths = [V/"freeze_manifest.json", V/"verification.json",
             S/"supplement_manifest.json", S/"verification.json"]
    private = {V/"frozen/samples.csv", V/"frozen/training_weights.csv",
               V/"run/oof.csv", V/"replay/oof.csv", S/"repeated_cv/assignments.csv.gz"}
    public = set()
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        if path == paths[0]:
            require(data["environment"] == formal.env(), "Use Python 3.10.18 and requirements.txt")
        if path.name == "verification.json":
            require(data["status"] == "PASS", f"Archived status in {path}")
        for name, expected in data["files"].items():
            entry = Path(name)
            if entry in private or Path("data/raw") in entry.parents:
                continue
            require(not entry.is_absolute() and ".." not in entry.parts, f"Invalid path {name}")
            require(entry.is_file(), f"Missing public file {name}")
            require(hashlib.sha256(entry.read_bytes()).hexdigest() == expected,
                    f"Checksum mismatch for {name}. Check line endings and revision.")
            public.add(entry)
    print(f"PASS  Environment and {len(public)} unique public files in four manifests")


def check_scores(frame, seeds):
    key = INDEX + ["seed"]
    baseline_key = [col for col in key if col != "model"]
    require(not frame.duplicated(key).any(), "Duplicate model score")
    require(len(frame) == 60 * len(seeds) and set(frame.seed) == seeds, "Seed coverage")
    require(frame.groupby(INDEX).seed.nunique().eq(len(seeds)).all(), "Incomplete series")
    base = frame.loc[frame.model == "Prevalence", baseline_key + ["bs"]]
    aligned = frame.merge(base, on=baseline_key, how="left", validate="many_to_one",
                          suffixes=("", "_base"))
    require(aligned.bs_base.gt(0).all(), "Missing or zero baseline")
    equal(aligned.delta, aligned.bs_base - aligned.bs, "Absolute gain")
    equal(aligned.bss, 1 - aligned.bs / aligned.bs_base, "BSS")
    equal(frame.migrant_recall, frame.tp / (frame.tp + frame.fn), "Migrant recall")
    equal(frame.resident_recall, frame.tn / (frame.tn + frame.fp), "Resident recall")
    equal(frame.balanced_accuracy, (frame.migrant_recall + frame.resident_recall) / 2,
          "Balanced accuracy")
    equal(frame.accuracy, (frame.tp + frame.tn) / (frame.tp + frame.tn + frame.fp + frame.fn),
          "Accuracy")
    equal(frame.records, frame.raw_tn + frame.raw_tp + frame.raw_fn + frame.raw_fp, "Counts")


def compare(left, right, keys):
    pd.testing.assert_frame_equal(left.set_index(keys).sort_index(),
                                  right.set_index(keys).sort_index(), rtol=0, atol=ATOL)


def check_readme(original, sensitivity):
    # Look up each Markdown table by its header, then compare the actual displayed values.
    lines = Path("README.md").read_text(encoding="utf-8").splitlines()

    def rows(header):
        i = next(i for i, line in enumerate(lines) if line.startswith("| " + header))
        result = []
        for line in lines[i+2:]:
            if not line.startswith("|"):
                break
            result.append([cell.strip().replace("−", "-") for cell in line.strip("|").split("|")])
        require(len(result) == 4, f"Expected four study rows for {header}")
        return result

    skills = rows("Study and rule | Birds")
    errors = rows("Study and rule | Migrants")
    focus = original.query("weight == 'bird' and model == 'LR-Both'").set_index(["rule", "analysis"])
    means = sensitivity.query("weight == 'bird' and model == 'LR-Both' and metric == 'bss'")
    means = means.set_index(["rule", "analysis"])
    for i, (rule, name) in enumerate(LABELS.items()):
        a, b = (focus.loc[(rule, unit)] for unit in "AB")
        values = [a.bss, b.bss] + [means.loc[(rule, unit), "mean"] for unit in "AB"]
        expected = [name, str(int(a.birds)), str(int(b.records))] + [f"{v:+.2%}" for v in values]
        require(skills[i] == expected, f"README BSS row for {name} differs from {expected}")
        expected = [name, f"{a.raw_tp:.0f}/{a.raw_tp+a.raw_fn:.0f}",
                    f"{a.raw_tn:.0f}/{a.raw_tn+a.raw_fp:.0f}",
                    f"{a.accuracy:.1%}", f"{a.balanced_accuracy:.1%}"]
        require(errors[i] == expected, f"README error row for {name} differs from {expected}")
    require(means.loc[("rule20", "A"), "positive"] == 96, "Skylark positive runs")
    print("PASS  Eight README results rows and Skylark 20% A positive-run count")


def main():
    check_manifests()
    original = load(S/"classification_metrics/v1_scores.csv")
    repeats = load(S/"repeated_cv/scores.csv")
    check_scores(original, {204})
    check_scores(repeats, set(range(1001, 1101)))
    pooled = load(V/"run/pooled.csv")
    compare(pooled, load(V/"replay/pooled.csv"), INDEX)
    cols = INDEX + ["bs", "bss", "delta", "birds", "records"]
    compare(pooled[cols], original[cols], INDEX)
    cm = load(S/"classification_metrics/v1_confusion.csv")
    compare(cm, original[cm.columns], INDEX)
    print("PASS  60 original scores, archived replay, confusion cells and 6,000 repeated scores")
    calculated = summarize(repeats, original)
    require(len(calculated) == 552, "Summary coverage")
    compare(calculated, load(S/"tables/split_sensitivity.csv"), INDEX + ["metric"])
    print("PASS  552 summary rows recalculated with the project summariser")
    for path, n in [(V/"frozen/folds.csv", 24), (S/"repeated_cv/fold_checks.csv", 2400)]:
        frame = load(path)
        require(len(frame) == n and frame.overlap.eq(0).all(), f"Fold diagnostics in {path}")
    print("PASS  Zero overlap reported in 24 original and 2,400 supplementary fold checks")
    check_readme(original, calculated)
    print("PASS  Public aggregate checks only. Individual records and model fits were not checked.")


if __name__ == "__main__":
    main()
