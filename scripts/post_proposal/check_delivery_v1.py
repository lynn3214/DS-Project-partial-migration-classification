"""Read-only release checks, including a deliberately invalid temporary manifest."""
import json
import re
import struct
import tempfile
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

import pandas as pd

from . import formal

ROOT = Path("reports/formal_experiments/v1")


def check(ok, text):
    if not ok:
        raise ValueError(text)


def negative_test():
    with tempfile.TemporaryDirectory() as folder:
        fake = Path(folder)/"manifest.json"
        record = json.loads(formal.MANIFEST.read_text())
        first = next(iter(record["files"]))
        record["files"][first] = "0"*64
        fake.write_text(json.dumps(record))
        with patch.object(formal,"MANIFEST",fake), patch.object(formal,"ROOT",Path(folder)), patch.object(formal,"predict") as fit:
            try:
                formal.run("control")
            except ValueError as problem:
                check(str(problem)=="freeze mismatch "+first, "wrong rejection")
            else:
                raise RuntimeError("modified digest accepted")
            fit.assert_not_called()
            check(not (Path(folder)/"control").exists(), "unexpected output")
    print("PASS temporary checksum mismatch rejected before output creation or prediction")


def check_text():
    text=(ROOT/"results.md").read_text()
    lines=[[s.strip() for s in line.strip().strip("|").split("|")] for line in text.splitlines()
           if re.match(r"^\s*\| (Red Kite|American Kestrel|Skylark)",line)]
    d=pd.read_csv(ROOT/"run/pooled.csv",float_precision="round_trip").set_index(["rule","analysis","weight","model"])
    summary=pd.read_csv(ROOT/"frozen/summary.csv").set_index(["rule","analysis"])
    def interval(row,key,fmt):
        return f"{row[key]:{fmt}} [{row[key+'_lo']:{fmt}}, {row[key+'_hi']:{fmt}}]"
    labels={"adult_alive":"Red Kite","adult_spring":"American Kestrel","rule20":"Skylark 20%","rule25":"Skylark 25%"}
    target=[]
    for rule,label in labels.items():
        a,b=summary.loc[(rule,"A")],summary.loc[(rule,"B")]
        target.append([label,f"{a.migrant} / {a.resident}",f"{b.migrant-a.migrant} / {b.resident-a.resident}",
                       f"{b.migrant} / {b.resident}",str(b.repeated),str(b.changed)])
        for unit in "AB":
            def row(model="LR-Both",mode="bird"):
                return d.loc[(rule,unit,mode,model)]
            lr,rf=row(),row("RF")
            target.append([label,unit,f"{lr.birds} / {lr.records}",f"{row('Prevalence').bs:.5f}",f"{lr.bs:.5f}",
                           interval(lr,"delta","+.5f"),interval(lr,"bss","+.2%")])
            target.append([label,unit]+[f"{row(m).bss:+.2%}" for m in ["LR-Sex","LR-Size","LR-Both","RF"]])
            target.append([label,unit,f"{rf.bs:.5f}",interval(rf,"rf_gain","+.5f")])
            if unit=="B":
                target.append([label,interval(lr,"bss","+.2%"),interval(row(mode="record"),"bss","+.2%"),
                               f"{row('LR-Size').bss:+.2%}",f"{row('LR-Size','record').bss:+.2%}"])
    check(sorted(target)==sorted(lines),f"report discrepancies {[r for r in target if r not in lines]}")
    for file in ROOT.glob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)",file.read_text()):
            if not link.startswith(("http","#")):
                check((file.parent/link.split("#")[0]).exists(),f"broken link {file} {link}")
    print("PASS",len(lines),"numerical Markdown rows and local links")


def check_descriptive():
    b=pd.read_csv(ROOT/"frozen/samples.csv").query("analysis=='B'").sort_values(["bird","year"])
    sky=[b[b.rule==rule].set_index("obs") for rule in ("rule20","rule25")]
    low,high=sky
    common=high.loc[low.index]
    extra=high.loc[~high.index.isin(low.index)]
    check(len(common)==106 and common.y.equals(low.y) and len(extra)==14 and extra.y.sum()==6 and
          len(set(high.bird)-set(low.bird))==14 and low.loc[low.fold!=common.fold,"bird"].nunique()==52,
          "skylark overlap")
    k=b[b.system=="RedKite"]
    histories=k.groupby("bird").y
    start,end=histories.first(),histories.last()
    check((start-end).value_counts().to_dict()=={0:145,1:34,-1:1} and
          histories.size().value_counts().to_dict()=={1:71,2:58,3:32,4:19} and
          len(k[k.bird.duplicated()])==179 and k[k.bird.duplicated()].y.sum()==51 and
          round(histories.mean().mean()*100,2)==56.62 and round(k.y.mean()*100,2)==47.63,"kite composition")
    print("PASS skylark overlap, kite history and composition")


def main():
    formal.guard()
    negative_test()
    verified=json.loads((ROOT/"verification.json").read_text())
    check(verified["status"]=="PASS","independent status")
    for name,sha in verified["files"].items():
        check(formal.sha(name)==sha,name)
    check_descriptive()
    check_text()
    for n in range(1,7):
        files=list((ROOT/"figures").glob(f"{n:02d}_*.svg"))
        check(len(files)==1,"figure count")
        svg=ElementTree.parse(files[0])
        check(len(svg.findall(".//{http://www.w3.org/2000/svg}text"))>8,"editable text")
        with files[0].with_suffix(".png").open("rb") as handle:
            header=handle.read(24)
            check(header.startswith(b"\x89PNG") and struct.unpack(">II",header[16:24])==(3840,2160),"PNG size")
    print("PASS six SVG and PNG pairs, frozen and verified hashes")


if __name__=="__main__":
    main()
