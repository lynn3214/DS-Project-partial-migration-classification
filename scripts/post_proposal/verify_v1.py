"""Independent v1 reconciliation. Does not import the training or scoring implementation."""
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook

ROOT = Path("reports/formal_experiments/v1")
FROZEN, RUN, TABLES = ROOT/"frozen", ROOT/"run", ROOT/"tables"
KEY = ["system", "rule", "analysis"]
INDEX = KEY + ["fold", "weight", "model"]
MODELS = ["Prevalence", "LR-Sex", "LR-Size", "LR-Both", "RF"]
TOL = 1e-12


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(test, name):
    if not test:
        raise ValueError(name)


def read(path):
    return pd.read_csv(path, float_precision="round_trip")


def compare(left, right):
    pd.testing.assert_frame_equal(left, right, check_exact=False, rtol=0, atol=TOL, check_dtype=False)
    diff = (left.select_dtypes("number") - right.select_dtypes("number")).abs()
    return float(diff.fillna(0).to_numpy().max(initial=0))


def from_files():
    """Reconstruct B directly by cell and key. Assign aliases before any exclusions."""
    raw = Path("data/raw")
    with (raw/"Red Kite/data.csv").open(newline="") as source:
        for row, item in enumerate(csv.DictReader(source, delimiter=";"), 1):
            for year in range(2015, 2021):
                suffix = str(year)[2:]
                state = item["state"+suffix]
                if item["age"+suffix]=="4" and state in ("1", "2"):
                    yield ("RedKite","adult_alive",row,year,f"RK_ROW_{row:04d}",float(item["size"]),
                           {"1":"F","2":"M"}[item["sex"]],state+".0",int(state=="1"))
    for kestrel in (True, False):
        file, sheet, identity = (("American Kestrel/Localdata_pub.xlsx","Localdata_pub","band") if kestrel else
            ("Eurasian Skylark/data+Hegemann+et+al+Partial+migration.xlsx","raw data all post winter","ring"))
        book = load_workbook(raw/file, read_only=True, data_only=True)
        try:
            cells = book[sheet].values
            header = next(cells)
            aliases = {}
            for row, values in enumerate(cells, 1):
                item = dict(zip(header, values))
                if item[identity] is None:
                    continue
                key = str(item[identity]).strip()
                alias = aliases.setdefault(key, f"{identity[0].upper()}{len(aliases)+1:04d}")
                if kestrel:
                    if item["Age"]!="Adult" or item["SeasonSampled"]!="Spring":
                        continue
                    name, year, sex, size = "Kestrel", item["Year"], item["Sex"], item["WingLength"]
                    rules = [("adult_spring","AssignedStrategy")]
                else:
                    name, year, sex, size = "Skylark", item["year"], item["sex"], item["Tarsus_short"]
                    rules = [("rule20","assignment_20"), ("rule25","assignment_25")]
                if size in (None,"NA","") or sex is None or year is None:
                    continue
                require(item["date"].year==year and float(size)>0, "source date or length")
                for rule, label in rules:
                    text = item[label]
                    if str(text).lower() in ("migrant","resident"):
                        yield (name,rule,row,year,alias,float(size),sex[0],text,int(text.lower()=="migrant"))
        finally:
            book.close()


def reconcile_sources(data, summary, flow):
    cols = ["system","rule","row","year","bird","size","sex","original","y"]
    raw = pd.DataFrame(from_files(), columns=cols)
    b = data.query("analysis=='B'")
    sort = cols[:4]
    error = compare(raw.sort_values(sort).reset_index(drop=True), b[cols].sort_values(sort).reset_index(drop=True))
    require(not b.duplicated(["system","rule","bird","year"]).any(), "duplicate bird-year")
    earliest = b.sort_values("year").drop_duplicates(["system","rule","bird"])
    a = data.query("analysis=='A'")
    keep = cols+["obs","fold"]
    compare(a[keep].sort_values(sort).reset_index(drop=True),earliest[keep].sort_values(sort).reset_index(drop=True))
    require(len(summary)==8 and not summary.duplicated(KEY).any(), "summary keys")
    for key, part in data.groupby(KEY):
        actual = summary.set_index(KEY).loc[key]
        group = part.groupby("bird").y
        counts = [len(part),group.ngroups,part.y.sum(),(1-part.y).sum(),(group.size()>1).sum(),
                  (group.nunique()>1).sum()]
        require(counts==actual.tolist(), f"summary {key}")
        steps = flow.groupby(KEY[:2]).get_group(key[:2])
        require((steps.remaining+steps.excluded.cumsum()).eq(steps.remaining.iloc[0]).all(), "flow arithmetic")
        end = steps.iloc[-1 if key[2]=="A" else -2]
        require(end[["remaining","birds","migrant","resident"]].tolist()==counts[:4], "flow totals")
    return error


def verify_part(key, data, long, training, diagnostics):
    require(not data.obs.duplicated().any() and data.groupby("bird").fold.nunique().eq(1).all(), "partition")
    require(set(data.fold)=={1,2,3} and set(long.model)==set(MODELS) and long.protocol.eq("v1").all(), "coverage")
    require(long.probability.between(0,1).all() and len(long)==5*len(data), "probability")
    d = data.set_index("obs").sort_index()
    ref = d.drop(columns=["row","sex","size"])
    for name in MODELS:
        actual = long[long.model==name].set_index("obs").sort_index()
        compare(ref,actual[ref.columns])
    pred = long.pivot(index="obs",columns="model",values="probability").loc[d.index,MODELS]
    require(pred.notna().all().all(), "missing predictions")
    freq = Counter(d.bird)
    ev = np.array([1/freq[g] for g in d.bird])
    np.testing.assert_allclose(ev,d.bird_weight,atol=TOL,rtol=0)
    require(d.record_weight.eq(1).all(), "record weights")
    err = 0.
    for fold in (1,2,3):
        t, v = d[d.fold!=fold], d[d.fold==fold]
        contributors = v.groupby("y").bird.nunique()
        require(set(t.bird).isdisjoint(v.bird) and v.bird.nunique()>=10 and set(t.y)==set(v.y)=={0,1}
                and min(contributors)>=5, "fold feasibility")
        info = diagnostics.loc[fold]
        nums = [len(t),t.bird.nunique(),t.y.sum(),(1-t.y).sum(),len(v),v.bird.nunique(),
                v.y.sum(),(1-v.y).sum(),contributors[1],contributors[0]]
        require(info.loc["train_n":"birds_R"].tolist()==nums and info.overlap==0 and not info.fallback, "fold report")
        weights = training[training.held_out==fold].set_index("obs").train_weight.sort_index()
        require(weights.index.equals(t.index), "training observation identities")
        count = Counter(t.bird)
        expected = [len(t)/len(count)/count[g] for g in t.bird]
        np.testing.assert_allclose(weights,expected,atol=TOL,rtol=0)
        np.testing.assert_allclose(weights.groupby(t.bird).sum(),len(t)/len(count),rtol=0,atol=TOL)
        base = t.groupby("bird").y.mean().mean()
        err = max(err, float(abs(pred.loc[v.index,"Prevalence"]-base).max()))
    require(err<=TOL, "training prevalence")
    return d, pred.to_numpy(), ev, err


def reconstruct(key, d, pred, ev):
    """Use row multiplicity matrices, separate from the runner's resampled cluster sums."""
    ids, position = np.unique(d.bird.to_numpy(), return_inverse=True)
    g = len(ids)
    generator = np.random.default_rng(205)
    mult = np.stack([np.bincount(generator.choice(g, size=g, replace=True), minlength=g)
                     for _ in range(2000)])
    loss = np.square(pred-d.y.to_numpy()[:,None])
    for mode in (["bird"] if key[2]=="A" else ["bird","record"]):
        weight = ev if mode=="bird" else np.ones(len(d))
        for fold in (0,1,2,3):
            mask = (d.fold==fold).to_numpy() if fold else np.ones(len(d),dtype=bool)
            w = weight*mask
            matrix = w[None,:] if fold else np.vstack([w,mult[:,position]*weight])
            bs = (matrix @ loss)/matrix.sum(axis=1,keepdims=True)
            for j, name in enumerate(MODELS):
                out = dict(zip(KEY,key),model=name,weight=mode,fold=fold,records=int(mask.sum()),
                           birds=d.bird[mask].nunique())
                gain = bs[:,0]-bs[:,j]
                ratios = np.divide(gain,bs[:,0],where=bs[:,0]>0,out=np.full(len(bs),np.nan))
                scores = dict(bs=bs[:,j],delta=gain,bss=ratios)
                if name=="RF":
                    scores["rf_gain"] = bs[:,3]-bs[:,4]
                for label, values in scores.items():
                    out[label] = values[0]
                    if fold==0:
                        finite = values[1:][np.isfinite(values[1:])]
                        out[label+"_lo"],out[label+"_hi"] = np.percentile(finite,[2.5,97.5]) if len(finite) else (np.nan,np.nan)
                if fold==0:
                    out["undefined_bss"] = 2000-int(np.isfinite(ratios[1:]).sum())
                yield out


def main():
    mf = ROOT/"freeze_manifest.json"
    manifest = json.loads(mf.read_text())
    for path, sha in manifest["files"].items():
        require(digest(path)==sha, "hash mismatch "+path)
    for folder in (RUN, ROOT/"replay"):
        log = json.loads((folder/"run.json").read_text())
        require(log["manifest"]==digest(mf) and log["status"]=="PASS" and log["combinations"]==120, "run status")
        require(datetime.fromisoformat(manifest["frozen_utc"]) < datetime.fromisoformat(log["started"])
                < datetime.fromisoformat(log["ended"]), "local chronology")
    replay = {}
    for name in ["iterations","oof","fold_metrics","pooled"]:
        replay[name] = compare(read(RUN/f"{name}.csv"), read(ROOT/"replay"/f"{name}.csv"))
    data, summary, flow, weights, diag = [read(FROZEN/f"{s}.csv") for s in
                                          ("samples","summary","flow","training_weights","folds")]
    source_error = reconcile_sources(data, summary, flow)
    oof, pooled, folds, it = [read(RUN/f"{s}.csv") for s in ("oof","pooled","fold_metrics","iterations")]
    require(len(oof)==5*len(data) and len(weights)==2*len(data) and len(diag)==len(it)==24, "row counts")
    require(it.set_index(KEY+["fold"]).sort_index().index.equals(diag.set_index(KEY+["fold"]).sort_index().index),
            "iteration keys")
    require(it[["sex","size","both"]].isin(range(1,2000)).all().all(), "convergence")
    results, errors = [], []
    for key, part in data.groupby(KEY):
        d, pred, ev, err = verify_part(key,part,oof.groupby(KEY).get_group(key),weights.groupby(KEY).get_group(key),
                                       diag.groupby(KEY).get_group(key).set_index("fold"))
        errors.append(err)
        results.extend(reconstruct(key,d,pred,ev))
    recomputed = pd.DataFrame(results)
    diffs = {}
    for name, expected in [("pooled",pooled),("fold",folds)]:
        ref = expected.set_index(INDEX).sort_index()
        test = recomputed[recomputed.fold.eq(0)==(name=="pooled")].set_index(INDEX).sort_index()
        require(ref.index.is_unique and len(ref)==(60 if name=="pooled" else 180), "score coverage")
        diffs[name] = compare(ref, test[ref.columns])
    require(pooled.undefined_bss.sum()==0, "undefined ratios require manual reporting")
    checks = [
        ("Frozen SHA-256 values and both run logs",len(manifest["files"]),None),
        ("Raw source keys, labels and predictors for B",int(data.analysis.eq("B").sum()),source_error),
        ("Earliest eligible A rows and inherited folds",int(data.analysis.eq("A").sum()),None),
        ("Sample counts and sequential flow totals",len(summary),None),
        ("Grouped folds, class minima and zero overlap",len(diag),None),
        ("OOF identity, matching labels, weights and bounds",len(oof),None),
        ("Normalized training weights",len(weights),None),
        ("Weighted training prevalence",len(diag),max(errors)),
        ("Logistic fits below iteration limit",3*len(it),None),
        ("Fold BS, delta, BSS and RF comparison",len(folds),diffs["fold"]),
        ("Pooled metrics and 2000-draw paired percentile limits",len(pooled),diffs["pooled"]),
        ("Defined BSS replicates across model and weight rows",len(pooled)*2000,None)]
    checks += [("Clean replay "+key,len(read(RUN/(key+".csv"))),value) for key,value in replay.items()]
    table = pd.DataFrame(checks, columns=["check","count","max_abs_difference"]).assign(status="PASS")
    TABLES.mkdir(exist_ok=True)
    recomputed.to_csv(ROOT/"independent_metrics.csv",index=False)
    exclusions = flow.pivot(index=KEY[:2],columns="stage",values="excluded").fillna(0).astype(int)
    exclusions = exclusions.reindex(columns=list(flow.stage.unique())).drop(columns="source slots")
    exclusions = exclusions.join(flow[flow.stage.eq("source slots")].set_index(KEY[:2]).remaining.rename("source_slots"))
    sample = summary.merge(exclusions.reset_index(),on=KEY[:2],validate="many_to_one")
    sample.loc[sample.analysis.eq("B"),"later eligible years removed for A"] = 0
    require((sample.source_slots-sample[exclusions.columns[:-1]].sum(axis=1)).equals(sample.records), "exclusions")
    paired = pooled.query("model=='RF'").merge(
        pooled.query("model=='LR-Both'")[KEY+["weight","bs"]].rename(columns={"bs":"lr_both_bs"}),
        on=KEY+["weight"],validate="one_to_one")
    for name,frame in [("01_samples",sample),("02_A",pooled.query("analysis=='A'")),
                       ("03_B_bird",pooled.query("analysis=='B' and weight=='bird'")),
                       ("04_B_record",pooled.query("weight=='record'")),
                       ("05_skylark",pooled.query("system=='Skylark'")),("06_rf",paired),("07_verification",table)]:
        path = TABLES/f"{name}.csv"
        frame.to_csv(path,index=False)
        compare(frame.reset_index(drop=True),read(path))
    tracked = [mf,Path("scripts/post_proposal/verify_v1.py"),ROOT/"independent_metrics.csv",
               *TABLES.glob("*.csv"),*RUN.glob("*.csv"),RUN/"run.json",
               *(ROOT/"replay").glob("*.csv"),ROOT/"replay/run.json"]
    (ROOT/"verification.json").write_text(json.dumps(dict(status="PASS",tolerance=TOL,absolute_error=diffs,
        replay=replay,files={str(p):digest(p) for p in tracked}),indent=2,sort_keys=True)+"\n")
    print(table.to_string(index=False))


if __name__=="__main__":
    main()
