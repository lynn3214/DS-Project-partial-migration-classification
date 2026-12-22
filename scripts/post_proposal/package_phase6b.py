"""Create a two-page briefing and a local, aggregate-only ZIP."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import re
import subprocess
import sys

from .phase6b import ROOT, check
from .report_phase6b import LABELS, verified_data

PDF = "Phase_6B_Briefing.pdf"
ARCHIVE = Path("deliverables/Partial_Migration_Phase6B_Supplement.zip")
FIGS = ["01_split_sensitivity", "02_classification_gains", "03_confusion_matrices"]


def briefing():
    _, dist = verified_data()
    rows = []
    for rule, label in LABELS.items():
        d = dist.loc[(rule, "A", "bird", "LR-Both")]
        ratings = [d.loc[m, s] for m in ("accuracy", "balanced_accuracy") for s in ("reference", "mean")]
        parts = [label.replace("%", r"\%")] + [f"{v*100:.2f}" + r"\%" for v in ratings]
        rows.append(" & ".join(parts) + r"\\")
    template = Path(__file__).with_name("briefing_phase6b.tex").read_text()
    with TemporaryDirectory() as work:
        tmp = Path(work)
        (tmp/"figures").symlink_to((ROOT/"figures").resolve(), target_is_directory=True)
        (tmp/"brief.tex").write_text(template.replace("REPEATEDTABLE", "\n".join(rows)))
        proc = subprocess.run(["xelatex", "-no-shell-escape", "-interaction=nonstopmode",
                               "-halt-on-error", "brief.tex"], cwd=tmp, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        log = (tmp/"brief.log").read_text()
        warnings = [s for s in log.splitlines() if "Overfull" in s or "Missing character" in s]
        check(proc.returncode == 0 and not warnings and "2 pages" in log, (warnings[:4], proc.stdout[-1200:]))
        (ROOT/PDF).write_bytes((tmp/"brief.pdf").read_bytes())
        print("PASS two pages, no overflow or missing glyphs.")


def files():
    verified_data()
    names = [PDF, "supplementary_results.md", "supplementary_protocol.md", "verification.md",
             "classification_metrics/v1_confusion.csv", "classification_metrics/v1_scores.csv",
             "repeated_cv/scores.csv", "repeated_cv/fold_checks.csv", "README_FOR_KSENIIA.md"]
    names += ["figures/" + stem + ext for stem in FIGS for ext in (".png", ".svg")]
    names += ["tables/" + p.name for p in sorted((ROOT/"tables").glob("*.csv"))]
    check(len(names) == len(set(names)) == 24, "Bundle contents")
    result = {n: (ROOT/n).read_bytes() for n in names}
    protocol = "supplementary_protocol.md"
    result[protocol] = result[protocol].replace(
        b"[frozen v1 analysis](../../post_proposal/evaluation_protocol_v1.md)",
        b"frozen v1 analysis (evaluation_protocol_v1.md in the original results package)")
    for name, data in result.items():
        if name.endswith(".md"):
            for target in re.findall(r"\]\(([^)]+)\)", data.decode()):
                check(target in names, ("Missing link", name, target))
        if name.endswith(".csv"):
            fields = set(data.splitlines()[0].decode().split(","))
            check(fields.isdisjoint({"bird", "row", "obs", "probability", "band", "ring", "year", "y",
                                     "latitude", "longitude", "size", "sex"}), ("Not aggregate", name))
        check(all(p not in data for p in [b"RK_ROW_", b"/Users/", b"seed_1001.npz"]), name)
    result["SHA256SUMS.txt"] = "".join(f"{sha256(b).hexdigest()}  {n}\n" for n, b in sorted(result.items())).encode()
    return result


def package(build):
    contents = files()
    if build:
        ARCHIVE.parent.mkdir(exist_ok=True)
        with ZipFile(ARCHIVE, "w", compression=ZIP_DEFLATED) as z:
            for n, b in contents.items():
                z.writestr(n, b)
    with ZipFile(ARCHIVE) as z:
        check(z.testzip() is None and z.namelist() == list(contents), "ZIP members")
        for n, b in contents.items():
            check(z.read(n) == b, "Archive mismatch " + n)
    print("PASS", len(contents), "members, aggregate fields, local links, CRC and exact content.",
          ARCHIVE, sha256(ARCHIVE.read_bytes()).hexdigest())


if __name__ == "__main__":
    command, = sys.argv[1:]
    if command == "pdf":
        briefing()
    elif command in ("build", "check"):
        package(command == "build")
    else:
        raise ValueError("Choose pdf, build or check")
