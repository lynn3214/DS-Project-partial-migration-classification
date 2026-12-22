"""Reconstruct folds, classification and skill using independent arithmetic on saved OOF data."""
import csv
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

import numpy as np
import pandas as pd

BASE=Path("reports/formal_experiments/v1")
OUT=Path("reports/supplementary_analyses/v1")
CV=OUT/"repeated_cv"
TABLES=OUT/"tables"
CLASS=OUT/"classification_metrics"
NAMES=["Prevalence","LR-Sex","LR-Size","LR-Both","RF"]
SEEDS=range(1001,1101)
TOL=1e-12


def sha(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()


def require(ok,why):
    if not ok:
        raise ValueError(why)


def records(file):
    with file.open(newline="") as inp:
        return list(csv.DictReader(inp))


def key(r):
    return (r["system"],r["rule"],r["analysis"])


def load_maps():
    for path in [BASE/"freeze_manifest.json", BASE/"verification.json",OUT/"supplement_manifest.json"]:
        for p,correct in json.loads(path.read_text())["files"].items():
            require(sha(p)==correct, "Hash "+p)
    log=json.loads((CV/"run.json").read_text())
    require(log["status"]=="PASS" and log["manifest"]==sha(OUT/"supplement_manifest.json"),"Run log")
    require(set(map(int,log["completed"]))==set(SEEDS) and log["combinations"]==12000,"Run count")
    return log


def recreate(labels,seed):
    # Emulate class allocation by round robin in order of first appearance.
    rng=np.random.RandomState(seed)
    position=0
    result=np.empty(len(labels),int)
    for value in dict.fromkeys(labels):
        rows=np.flatnonzero(labels==value)
        pool=np.sort(np.arange(position,position+len(rows))%3)+1
        rng.shuffle(pool)
        result[rows]=pool
        position+=len(rows)
    return result


def reference(sample):
    order={(key(r),r["obs"]):i for i,r in enumerate(sample)}
    p=np.full((len(sample),5),np.nan)
    for r in records(BASE/"run/oof.csv"):
        j=NAMES.index(r["model"])
        i=order[key(r),r["obs"]]
        require(np.isnan(p[i,j]) and all(r[k]==sample[i][k] for k in ("fold","year","bird","y")), "Reference keys")
        p[i,j]=float(r["probability"])
    return p


def metrics(y,p,weight):
    # The index is 2 * observed + predicted. 0=TN, 1=FP, 2=FN, 3=TP.
    cells=2*y+np.greater_equal(p,.5).astype(int)
    raw=np.bincount(cells,minlength=4)
    weighted=np.bincount(cells,weights=weight,minlength=4)
    tn,fp,fn,tp=weighted
    a=1.0-(fp+fn)/math.fsum(weight)
    mr=1.0-fn/(fn+tp)
    rr=1.0-fp/(fp+tn)
    bs=np.dot(weight,(p-y)**2)/math.fsum(weight)
    return dict(bs=bs,accuracy=a,balanced_accuracy=.5*(mr+rr),
                migrant_recall=mr,resident_recall=rr,ties=int(np.count_nonzero(p==.5)),
                **dict(zip(["tn","fp","fn","tp"],weighted)),
                **dict(zip(["raw_tn","raw_fp","raw_fn","raw_tp"],raw)))


def audit():
    log=load_maps()
    sample=records(BASE/"frozen/samples.csv")
    plan=pd.read_csv(CV/"assignments.csv.gz")
    require(len(plan)==len(sample)==1585,"Plan size")
    groups=defaultdict(list)
    for i,r in enumerate(sample):
        groups[key(r)].append(i)
        require(all(str(plan.at[i,k])==r[k] for k in ["obs","bird","year","fold","system","rule","analysis"]),"Plan ordering")
    require(len(groups)==8,"Group count")
    ref=reference(sample)
    frozen=records(CLASS/"v1_scores.csv")
    scores=frozen+records(CV/"scores.csv")
    report={(int(r["seed"]),key(r),r["weight"],r["model"]):r for r in scores}
    require(len(report)==len(scores)==6060,"Metric coverage")
    confusion=records(CLASS/"v1_confusion.csv")
    require(len(confusion)==60,"Confusion coverage")
    for r in confusion:
        row=report[204,key(r),r["weight"],r["model"]]
        require(all(row[k]==v for k,v in r.items()),"Confusion export")
    diagnostics={(int(r["seed"]),key(r),int(r["fold"])):r for r in records(CV/"fold_checks.csv")}
    iterations=records(CV/"iterations.csv")
    it={(int(r["seed"]),key(r),int(r["fold"])):r for r in iterations}
    require(len(diagnostics)==len(it)==len(iterations)==2400 and it.keys()==diagnostics.keys(),"Diagnostics")
    errors=defaultdict(float)
    def near(group,x,z):
        diff=abs(float(x)-float(z))
        require(diff<=TOL,(group,x,z))
        errors[group]=max(errors[group],diff)
    distinct=defaultdict(set)
    verified=defaultdict(list)
    count=Counter()
    for seed in [204,*SEEDS]:
        if seed==204:
            p,folds=ref,plan.fold.to_numpy()
        else:
            path=CV/"internal"/f"seed_{seed}.npz"
            require(sha(path)==log["completed"][str(seed)],"Repetition digest")
            with np.load(path) as data:
                p,folds=data["probability"],data["folds"]
                require(data["seed"]==seed and np.array_equal(folds,plan[f"seed_{seed}"]),"Seed")
                for row in data["iterations"]:
                    sr=it[seed,tuple(row[:3]),int(row[3])]
                    require(all(int(sr[m])==int(j) and 0<int(j)<2000 for m,j in zip(NAMES[1:4],row[4:])),"Iteration")
        require(p.shape==(1585,5) and np.all(np.isfinite(p)&(p>=0)&(p<=1)), "OOF bounds")
        count["reference_oof" if seed==204 else "repeated_oof"]+=p.size
        mappings={}
        for k,idx in groups.items():
            if k[2]=="A":
                labels=np.array([int(sample[i]["y"]) for i in idx])
                assigned=recreate(labels,seed)
                mapping={sample[i]["bird"]:f for i,f in zip(idx,assigned)}
                require(len(mapping)==len(idx),"A uniqueness")
                mappings[k[:2]]=mapping
                # Canonicalize partition labels before looking for duplicated partitions.
                canon={v:j for j,v in enumerate(dict.fromkeys(assigned))}
                rep=tuple(canon[v] for v in assigned)
                require(rep not in distinct[k[:2]],"Duplicate partition")
                distinct[k[:2]].add(rep)
        for k,idx in groups.items():
            birds=np.array([sample[i]["bird"] for i in idx])
            y=np.array([int(sample[i]["y"]) for i in idx])
            freq=Counter(birds)
            require(set(birds)==set(mappings[k[:2]]),"Aligned A/B IDs")
            f=folds[idx]
            require(np.array_equal(f,[mappings[k[:2]][b] for b in birds]),"Independent fold mapping")
            pred=p[idx]
            weights=np.array([1/freq[b] for b in birds])
            for i,w in zip(idx,weights):
                near("evaluation_weights",w,sample[i]["bird_weight"])
                require(int(sample[i]["record_weight"])==1,"Record weight")
            for j in (1,2,3):
                valid=f==j
                tr=set(birds[~valid])
                va=set(birds[valid])
                require(not tr&va and set(y[~valid])==set(y[valid])=={0,1},"Overlap or outcome")
                by_class=[len(set(birds[valid & (y==c)])) for c in (0,1)]
                require(len(va)>=10 and min(by_class)>=5,"Guardrails")
                if seed!=204:
                    spec=diagnostics[seed,k,j]
                    exp=[sum(~valid),len(tr),sum(valid),len(va),*by_class,0]
                    cols="train_rows train_birds valid_rows valid_birds resident_birds migrant_birds overlap".split()
                    require(exp==[int(spec[c]) for c in cols],"Fold diagnostics")
                    count["repeated_splits"]+=1
                # Each training bird contributes its own mean response once.
                counts=Counter(birds[(y==1)&~valid])
                baseline=math.fsum(counts[b]/freq[b] for b in tr)/len(tr)
                near("prevalence",max(abs(pred[valid,0]-baseline)),0)
            for mode in (["bird"] if k[2]=="A" else ["bird","record"]):
                w=weights if mode=="bird" else np.ones(len(y))
                z=[metrics(y,pred[:,j],w) for j in range(5)]
                for j,model in enumerate(NAMES):
                    row=report[seed,k,mode,model]
                    require(int(row["records"])==len(y) and int(row["birds"])==len(freq),"Populations")
                    g=z[j]
                    g.update(delta=z[0]["bs"]-g["bs"],bss=(z[0]["bs"]-g["bs"])/z[0]["bs"],
                             delta_accuracy=g["accuracy"]-z[0]["accuracy"],
                             delta_balanced_accuracy=g["balanced_accuracy"]-z[0]["balanced_accuracy"])
                    if j==4:
                        g["rf_gain"]=z[3]["bs"]-g["bs"]
                    else:
                        require(row["rf_gain"]=="","RF should be empty")
                    for measure,value in g.items():
                        near("reference_metrics" if seed==204 else "repeated_metrics",value,row[measure])
                        verified[k,mode,model,measure].append(float(row[measure]))
    summary=records(TABLES/"split_sensitivity.csv")
    require(len(summary)==552,"Summary length")
    expected_metrics=set("bs delta bss rf_gain accuracy balanced_accuracy migrant_recall resident_recall delta_accuracy delta_balanced_accuracy".split())
    covered=set()
    for r in summary:
        entry=(key(r),r["weight"],r["model"],r["metric"])
        require(entry not in covered and r["metric"] in expected_metrics,"Summary key")
        covered.add(entry)
        refval,*vals=verified[entry]
        require(len(vals)==100 and int(r["n"])==100 and int(r["undefined"])==0,"Summary completeness")
        quant=statistics.quantiles(vals,n=40,method="inclusive")
        below=sum(x-refval < -TOL for x in vals)
        ties=sum(abs(x-refval)<=TOL for x in vals)
        wanted=dict(reference=refval,mean=statistics.fmean(vals),median=statistics.median(vals),
                    sd=statistics.stdev(vals),p025=quant[0],p975=quant[-1],positive=sum(x>0 for x in vals),
                    above_zero_tol=sum(x>TOL for x in vals),ties_zero=sum(abs(x)<=TOL for x in vals),
                    reference_percentile=below+ties/2)
        for label,value in wanted.items():
            near("summaries",value,r[label])
    for sub in TABLES.glob("[0-9][0-9]_*.csv"):
        require(records(sub)==[r for r in summary if r["metric"]==sub.stem[3:]],"Table "+str(sub))
    require(len(list(TABLES.glob("[0-9][0-9]_*.csv")))==8,"Table count")
    return dict(status="PASS",absolute_tolerance=TOL,max_abs_difference=errors,counts=count,
                distinct_partitions_including_reference={k[1]:len(s) for k,s in distinct.items()},
                metric_rows=len(scores),summaries=len(summary))


def reproducibility():
    # The only replay uses the original fit function, separately from metric reconciliation.
    from . import phase6b as run
    run.guard()
    d=run.read(BASE/"frozen/samples.csv")
    with np.load(run.shard(1001)) as old, run.threadpool_limits(limits=1):
        prob,it=run.fit_seed(d,old["folds"])
        diff=float(np.max(abs(prob-old["probability"])))
        require(diff<=TOL and np.array_equal(np.asarray(it),old["iterations"]),"Replay")
    return dict(seed=1001,max_abs_difference=diff,probabilities=prob.size,iterations_match=True,
                checkpoint=sha(run.shard(1001)))


if __name__=="__main__":
    if sys.argv[1]=="replay":
        out=reproducibility()
        path=OUT/"replay_check.json"
    elif sys.argv[1]=="audit":
        out=audit()
        replay=json.loads((OUT/"replay_check.json").read_text())
        require(replay["checkpoint"]==sha(CV/"internal/seed_1001.npz") and replay["max_abs_difference"]<=TOL,"Replay evidence")
        out["replay"]=replay
        path=OUT/"verification.json"
        paths=[OUT/"supplement_manifest.json",CV/"scores.csv",CV/"iterations.csv",CV/"run.json",OUT/"replay_check.json",
               *TABLES.glob("*.csv"),*CLASS.glob("*.csv"),Path("scripts/post_proposal/phase6b_score.py"),
               Path("scripts/post_proposal/verify_phase6b.py"),Path("tests/post_proposal/test_phase6b.py")]
        out["files"]={str(p):sha(p) for p in sorted(paths)}
    else:
        raise ValueError("Choose replay or audit")
    path.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print({k:v for k,v in out.items() if k!="files"})

