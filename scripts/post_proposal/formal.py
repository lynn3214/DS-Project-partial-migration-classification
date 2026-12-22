"""Frozen v1. Run from the project root using python -m scripts.post_proposal.formal."""
import hashlib
import json
import platform
import subprocess
import sys
import warnings
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from threadpoolctl import threadpool_limits

from .evaluation.pipeline import equal_bird_weights, validate_fold
from .phase4b_helpers import redkite_surrogate_ids

ROOT = Path("reports/formal_experiments/v1")
F = ROOT / "frozen"
POST = Path("reports/post_proposal")
OLD = POST / "phase4a"
RAW = Path("data/raw")
PROTOCOL = POST / "evaluation_protocol_v1.md"
MANIFEST = ROOT / "freeze_manifest.json"
NAMES = ["Prevalence", "LR-Sex", "LR-Size", "LR-Both", "RF"]
LR = dict(penalty="l2", C=1.0, solver="lbfgs", fit_intercept=True,
          max_iter=2000, tol=1e-8, class_weight=None, random_state=204)
RF = dict(n_estimators=500, max_depth=3, min_samples_split=10, min_samples_leaf=5,
          max_features=1.0, bootstrap=True, class_weight=None, random_state=204, n_jobs=1)
CONFIG = dict(models=NAMES, logistic=LR, forest=RF, folds=3, seed=204,
              repetitions=1, draws=2000, bootstrap_seed=205, quantiles=[.025,.975],
              training="inverse frequency, normalized to mean one per train set",
              scoring="bird mean, also record mean for B", positive="Migrant",
              metrics=["BS", "baseline BS minus BS", "1 - BS / baseline BS", "LR-Both BS minus RF BS"])
SOURCES = [RAW / "Red Kite/data.csv", RAW / "American Kestrel/Localdata_pub.xlsx",
           RAW / "Eurasian Skylark/data+Hegemann+et+al+Partial+migration.xlsx"]


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")


def env():
    return dict(python=platform.python_version(), **{p:version(p) for p in
        ["numpy","scipy","scikit-learn","pandas","openpyxl","threadpoolctl","matplotlib","pytest"]})


def training_weights(ids):
    w = equal_bird_weights(ids)
    w /= w.mean()
    totals = pd.Series(w).groupby(np.asarray(ids)).sum()
    check(np.allclose(totals, len(w)/len(totals)) and np.isclose(w.sum(),len(w)), "training weights")
    return w


def sources():
    r = pd.read_csv(SOURCES[0], sep=";")
    ids = redkite_surrogate_ids(len(r))
    check(len(set(ids)) == len(r), "kite row keys")
    # Released measurements and coarse annual states can coincide for distinct birds.
    identical = r.duplicated(keep=False)
    print("Kite identical profiles: rows, profiles", identical.sum(), len(r[identical].drop_duplicates()))
    frames = []
    for t in range(15,21):
        s = r[f"state{t}"]
        check(s.dropna().isin(range(1,6)).all(), "kite state")
        frames.append(pd.DataFrame(dict(bird=ids, row=np.arange(len(r))+1, year=2000+t,
            adult=r[f"age{t}"].eq(4), season=True, original=s, y=s.map({1:1,2:0}),
            sex=r.sex.map({1:"F",2:"M"}), size=r["size"])))
    long = pd.concat(frames,ignore_index=True)
    shared = long[long.adult & long.y.notna() & long.bird.isin(np.array(ids)[identical])]
    print("Retained shared profiles: rows, birds", len(shared), shared.bird.nunique())
    yield "RedKite", "adult_alive", long, "surrogate_bird_id"
    for i, sheet, key, year, sex, size, labels in [
        (1,"Localdata_pub","band","Year","Sex","WingLength",["AssignedStrategy"]),
        (2,"raw data all post winter","ring","year","sex","Tarsus_short",["assignment_20","assignment_25"])]:
        x = pd.read_excel(SOURCES[i], sheet_name=sheet)
        check(x.date.dt.year.eq(x[year]).all(), "capture year mismatch")
        ident = x[key].astype("string").str.strip()
        check(ident.nunique()==x[key].nunique() and not x.duplicated().any(), "keys or duplicates")
        check(x.groupby(ident)[sex].nunique().max()==1, "sex varies within bird")
        pseudo = ident.map({v:f"{key[0].upper()}{n:04d}" for n,v in enumerate(ident.dropna().unique(),1)})
        for label in labels:
            y = x[label].str.lower()
            check(y.dropna().isin(["migrant","resident","unknown","undetermined"]).all(), "unexpected strategy")
            d = pd.DataFrame(dict(bird=pseudo,row=x.index+1,year=x[year],original=x[label],
                adult=x.Age.eq("Adult") if i==1 else x.year.between(2006,2009),
                season=x.SeasonSampled.eq("Spring") if i==1 else True,
                y=y.map({"migrant":1,"resident":0}),sex=x[sex].map({"F":"F","M":"M","Female":"F","Male":"M"}),
                size=pd.to_numeric(x[size],errors="raise")))
            yield ("Kestrel" if i==1 else "Skylark"), ("adult_spring" if i==1 else "rule"+label[-2:]), d, key


def select(x, system, rule):
    kite = system=="RedKite"
    d = x.copy()
    flow = []
    def stage(name, bad):
        nonlocal d
        before = len(d)
        d = d.loc[~bad.reindex(d.index)].copy()
        flow.append(dict(system=system,rule=rule,stage=name,excluded=before-len(d),
                         remaining=len(d),birds=d.bird.nunique(),migrant=d.y.eq(1).sum(),resident=d.y.eq(0).sum()))
    stage("source slots", pd.Series(False,index=x.index))
    stage("adult study scope", ~x.adult)
    stage("season", ~x.season)
    stage("invalid ID or year", x.bird.isna()|x.bird.eq("")|~x.year.between(2000,2021))
    if kite:
        stage("dead known phenotype", x.original.isin([3,4]))
        stage("dead unknown phenotype", x.original.eq(5))
    stage("missing state" if kite else "uncertain assignment", x.y.isna())
    stage("invalid sex", ~x.sex.isin(["M","F"]))
    stage("invalid size", ~np.isfinite(x["size"]) | (x["size"].le(0) & (not kite)))
    check(not d.duplicated(["bird","year"]).any(), "duplicate eligible bird-year")
    stage("duplicate conflicts", pd.Series(False,index=x.index))
    d = d.sort_values(["bird","year"]).drop(columns=["adult","season"])
    d["y"] = d.y.astype(int)
    d["obs"] = system+"-"+d.bird+"-"+d.year.astype(str)
    b = d.copy()
    stage("later eligible years removed for A", d.bird.duplicated())
    check(sum(f["excluded"] for f in flow)+len(d)==len(x), "flow")
    check(d.bird.is_unique and set(d.bird)==set(b.bird) and b.obs.is_unique and
          d.year.tolist()==b.groupby("bird").year.min().tolist(), "earliest selection")
    return d.copy(), b, flow


def splits(a,b):
    sk = StratifiedKFold(3,shuffle=True,random_state=204)
    for f,(_,v) in enumerate(sk.split(a,a.y),1):
        a.loc[a.index[v],"fold"] = f
    a["fold"] = a.fold.astype(int)
    b["fold"] = b.bird.map(a.set_index("bird").fold)
    def feasible(d):
        return all(len(v.bird.unique())>=10 and v.groupby("y").bird.nunique().reindex([0,1],fill_value=0).min()>=5
                   and d.loc[d.fold!=f,"y"].nunique()==2 for f,v in d.groupby("fold"))
    check(feasible(a), "A infeasible")
    fallback = not feasible(b)
    if fallback:
        cv = StratifiedGroupKFold(3,shuffle=True,random_state=204)
        for f,(_,v) in enumerate(cv.split(b,b.y,b.bird),1):
            b.loc[b.index[v],"fold"] = f
    check(feasible(b), "B infeasible")
    return fallback


def stats(d):
    return dict(records=len(d),birds=d.bird.nunique(),migrant=d.y.sum(),resident=d.y.eq(0).sum(),
                repeated=d.bird.duplicated(keep=False).groupby(d.bird).max().sum(),
                changed=d.groupby("bird").y.nunique().gt(1).sum())


def describe_kite(d):
    g = d.groupby("bird").y
    bird = g.agg(["first","last","size","mean","nunique"])
    for key,by in [("annual",d.year),("sequence",np.where(d.bird.duplicated(),"subsequent","first"))]:
        pd.crosstab(by,d.y).rename(columns={0:"resident",1:"migrant"}).to_csv(F/f"kite_{key}.csv")
    pd.crosstab([bird["first"],bird["last"],bird["nunique"]],bird["size"]).to_csv(F/"kite_histories.csv")
    print("Kite", bird.groupby("first").agg({"size":["count","mean","sum"],"nunique":"sum"}))
    print("prevalences",bird["first"].mean(),bird["mean"].mean(),d.y.mean())
    print(pd.crosstab(bird["first"],bird["last"]),pd.crosstab(d.year,d.y))
    print(pd.crosstab(bird["first"],bird["size"]))


def prepare():
    check(not MANIFEST.exists(), "v1 already frozen")
    F.mkdir(parents=True,exist_ok=True)
    ref = pd.read_csv(OLD/"candidate_summary.csv")
    oldfold = pd.read_csv(OLD/"fold_feasibility_provisional.csv")
    check(len(oldfold)==96 and oldfold.group_overlap.eq(0).all(), "historical diagnostics")
    for p in SOURCES:
        check(sha(p) in set(ref.sha256), "input checksum "+str(p))
    flows, summaries, folds, samples, weights = [],[],[],[],[]
    sky = {}
    for system,rule,x,key in sources():
        a,b,flow = select(x,system,rule)
        flows.extend(flow)
        fallback = splits(a,b)
        print(system,rule, "fallback",fallback)
        if system=="RedKite":
            describe_kite(b)
        if system=="Skylark":
            sky[rule] = b.set_index("obs")
        for unit,d,oldunit in [("A",a,"one_bird"),("B",b,"bird_year")]:
            prev = pd.read_csv(OLD/f"{system}_{rule}_{oldunit}.csv")
            check(set(zip(prev._source_row,prev.iloc[:,2],prev.y))==set(zip(d.row,d.year,d.y))
                  and len(prev)==len(d), "prior sample mismatch")
            check(np.allclose(prev.iloc[:,-1].sort_values(),d["size"].sort_values()),"size mismatch")
            row = dict(system=system,rule=rule,analysis=unit)
            d = d.assign(**row, bird_weight=equal_bird_weights(d.bird),record_weight=1)
            check(d.groupby("bird").fold.nunique().eq(1).all() and set(d.fold)=={1,2,3},"fold mapping")
            summaries.append(dict(**row,**stats(d)))
            samples.append(d)
            for f in (1,2,3):
                t,v = d[d.fold!=f],d[d.fold==f]
                validate_fold(np.flatnonzero(d.fold!=f),np.flatnonzero(d.fold==f),d.bird)
                w = training_weights(t.bird)
                weights.append(t[["system","rule","analysis","obs"]].assign(held_out=f,train_weight=w))
                folds.append(dict(**row,fold=f,fallback=fallback,overlap=len(set(t.bird)&set(v.bird)),
                    train_n=len(t),train_birds=t.bird.nunique(),train_M=t.y.sum(),train_R=t.y.eq(0).sum(),
                    valid_n=len(v),valid_birds=v.bird.nunique(),valid_M=v.y.sum(),valid_R=v.y.eq(0).sum(),
                    birds_M=v[v.y==1].bird.nunique(),birds_R=v[v.y==0].bird.nunique()))
    left,right=sky["rule20"],sky["rule25"]
    check(left.index.isin(right.index).all() and left.y.eq(right.loc[left.index,"y"]).all(),"threshold mismatch")
    extra=right.loc[~right.index.isin(left.index)]
    print("Skylark common, new, new birds, new M, shared birds with different fold",
          len(left),len(extra),len(set(right.bird)-set(left.bird)),extra.y.sum(),
          left[left.fold!=right.loc[left.index,"fold"]].bird.nunique())
    for name,data in [("samples",pd.concat(samples)),("training_weights",pd.concat(weights)),
                      ("flow",pd.DataFrame(flows)),("summary",pd.DataFrame(summaries)),("folds",pd.DataFrame(folds))]:
        data.to_csv(F/f"{name}.csv",index=False)
    dump(F/"config.json", CONFIG)
    print(pd.DataFrame(summaries).to_string(index=False))
    print(pd.DataFrame(folds).min(numeric_only=True))
    print(pd.DataFrame(flows).query("system=='RedKite'").to_string(index=False))


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def freeze():
    check(not MANIFEST.exists(), "v1 already frozen")
    paths = [*SOURCES, RAW/"Red Kite/README.csv", RAW/"American Kestrel/README.md",
             PROTOCOL, ROOT/"decisions.md", ROOT/"preflight.md", *F.glob("*"),
             Path(__file__).relative_to(Path.cwd()), Path("scripts/post_proposal/phase4b_helpers.py"),
             Path("scripts/post_proposal/evaluation/pipeline.py"), *Path("tests/post_proposal").glob("test*.py")]
    def git(*args):
        p = subprocess.run(["git",*args],capture_output=True,text=True)
        return (p.stdout if p.returncode==0 else p.stderr).strip()
    files = {str(p):sha(p) for p in paths}
    dump(MANIFEST,dict(version="v1", frozen_utc=timestamp(), files=files, environment=env(),
                       commit=git("rev-parse","HEAD"),status=git("status","--short")))
    print(guard()["frozen_utc"],len(files),"hashes verified")


def guard():
    m = json.loads(MANIFEST.read_text())
    for name,digest in m["files"].items():
        check(sha(name)==digest, "freeze mismatch "+name)
    check(env()==m["environment"] and CONFIG==json.loads((F/"config.json").read_text()),"version mismatch")
    return m


def predict(t,v,w):
    check(set(t.y)==set(v.y)=={0,1}, "both classes required")
    check(not set(t.bird)&set(v.bird), "group overlap")
    for d in (t,v):
        check(d.sex.isin(["F","M"]).all() and np.isfinite(d["size"]).all(), "invalid predictors")
    enc = OneHotEncoder(handle_unknown="ignore",sparse_output=False).fit(t[["sex"]])
    scale = StandardScaler().fit(t[["size"]])
    def features(d):
        sex = enc.transform(d[["sex"]])
        size = scale.transform(d[["size"]])
        return [sex,size,np.c_[sex,size],np.c_[sex,d["size"]]]
    preds = [np.full(len(v),np.average(t.y,weights=w))]
    iters = []
    for j,(x,z) in enumerate(zip(features(t),features(v))):
        model = RandomForestClassifier(**RF) if j==3 else LogisticRegression(**LR)
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            model.fit(x,t.y,sample_weight=w)
        if j<3:
            iters.append(int(model.n_iter_[0]))
            check(iters[-1]<LR["max_iter"], "iteration limit")
        preds.append(model.predict_proba(z)[:,1])
    p = np.column_stack(preds)
    check(np.isfinite(p).all() and ((p>=0)&(p<=1)).all(), "invalid probability")
    return p,iters


def metric_matrix(bs):
    base = bs[...,0:1]
    skill = 1-np.divide(bs,base,out=np.full_like(bs,np.nan),where=base!=0)
    return dict(bs=bs,delta=base-bs,bss=skill,rf_gain=bs[...,3]-bs[...,4])


def paired(d,p,mode,draws=None):
    # Resample cluster totals together with their denominators.
    idx,ids = pd.factorize(d.bird,sort=True)
    w = d[mode+"_weight"].to_numpy()
    loss = (p-d.y.to_numpy()[:,None])**2
    blocks = np.zeros((len(ids),6))
    np.add.at(blocks,idx,np.c_[loss*w[:,None],w])
    total = blocks.sum(axis=0)
    observed = metric_matrix(total[:5]/total[5])
    if draws is None:
        draws = np.random.default_rng(205).integers(len(ids),size=(2000,len(ids)))
    reps = blocks[draws].sum(axis=1)
    return observed,metric_matrix(reps[:,:5]/reps[:,5,None])


def score_rows(d,p,mode,fold,meta):
    if fold:
        bs = np.average((p-d.y.to_numpy()[:,None])**2,axis=0,weights=d[mode+"_weight"])
        estimates = metric_matrix(bs)
    else:
        estimates,boots = paired(d,p,mode)
    for j,name in enumerate(NAMES):
        row = dict(**meta,fold=fold,weight=mode,model=name,records=len(d),birds=d.bird.nunique())
        for key,val in estimates.items():
            if key=="rf_gain" and j!=4:
                continue
            row[key] = val if key=="rf_gain" else val[j]
            if not fold:
                values = boots[key] if key=="rf_gain" else boots[key][:,j]
                finite = values[np.isfinite(values)]
                if key=="bss":
                    row["undefined_bss"] = len(values)-len(finite)
                row[key+"_lo"],row[key+"_hi"] = np.quantile(finite,[.025,.975]) if len(finite) else (np.nan,np.nan)
        yield row


KEY = ["system","rule","analysis"]


def run(name):
    guard()
    out = ROOT/name
    out.mkdir(exist_ok=False)
    log = dict(started=timestamp(),manifest=sha(MANIFEST),status="RUNNING")
    dump(out/"run.json",log)
    try:
        samples = pd.read_csv(F/"samples.csv",float_precision="round_trip")
        train = pd.read_csv(F/"training_weights.csv",float_precision="round_trip")
        oof,pooled,diagnostics,iterations = [],[],[],[]
        for key,d in samples.groupby(KEY,sort=False):
            meta = dict(zip(KEY,key))
            d = d.reset_index(drop=True)
            weights = train.groupby(KEY).get_group(key)
            p = np.full((len(d),5),np.nan)
            modes = ["bird","record"] if key[-1]=="B" else ["bird"]
            for f in [1,2,3]:
                t,v = d[d.fold!=f],d[d.fold==f]
                w = weights[weights.held_out==f].set_index("obs").loc[t.obs,"train_weight"].to_numpy()
                check(np.allclose(w,training_weights(t.bird)), "weight discrepancy")
                pv,iters = predict(t,v,w)
                check(np.isnan(p[v.index]).all(), "duplicate OOF")
                p[v.index] = pv
                iterations.append(dict(**meta,fold=f,sex=iters[0],size=iters[1],both=iters[2]))
                for mode in modes:
                    diagnostics.extend(score_rows(v,pv,mode,f,meta))
            check(np.isfinite(p).all(), "incomplete OOF")
            oof.append(d.drop(columns=["sex","size","row"]).assign(protocol="v1",**dict(zip(NAMES,p.T)))
                       .melt(id_vars=[c for c in d if c not in ("sex","size","row")]+["protocol"],
                             var_name="model",value_name="probability"))
            for mode in modes:
                pooled.extend(score_rows(d,p,mode,0,meta))
        for file,data in [("oof",pd.concat(oof)),("pooled",pd.DataFrame(pooled)),
                          ("fold_metrics",pd.DataFrame(diagnostics)),("iterations",pd.DataFrame(iterations))]:
            data.to_csv(out/(file+".csv"),index=False)
        guard()
        log.update(status="PASS",ended=timestamp(),combinations=len(iterations)*5)
    except Exception as e:
        log.update(status="FAIL",error=repr(e))
        raise
    finally:
        dump(out/"run.json",log)
    print(log)


if __name__=="__main__":
    with threadpool_limits(limits=1):
        if sys.argv[1]=="prepare":
            prepare()
        elif sys.argv[1]=="freeze":
            freeze()
        elif sys.argv[1]=="run" and sys.argv[2] in ["run","replay"]:
            run(sys.argv[2])
        else:
            raise ValueError("Use prepare, freeze, run run or run replay")

