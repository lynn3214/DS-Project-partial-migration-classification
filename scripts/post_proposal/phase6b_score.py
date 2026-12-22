"""Score v1 and S1 predictions without fitting. All exported rates are fractions."""
import argparse
import json
import numpy as np
import pandas as pd
from . import phase6b as run

ROOT, CV, v = run.ROOT, run.CV, run.v
CLASS = ROOT/"classification_metrics"
TABLES = ROOT/"tables"
INDEX = run.KEY + ["weight", "model"]
METRICS = ["bs","delta","bss","rf_gain","accuracy","balanced_accuracy",
           "migrant_recall","resident_recall","delta_accuracy","delta_balanced_accuracy"]
CELLS = ["tn","fp","fn","tp"]
read, check = run.read, run.check


def classify(y, prob, w):
    y = np.asarray(y)
    p = np.asarray(prob)
    w = np.asarray(w, dtype=float)
    check(y.shape == w.shape == (len(y),) and p.ndim == 2 and len(p) == len(y), "Misaligned arrays")
    check(set(y) == {0,1}, "Both observed classes required")
    check(np.isfinite(p).all() and ((p>=0)&(p<=1)).all(), "Invalid probability")
    check(np.isfinite(w).all() and (w>0).all(), "Invalid weight")
    predicted = p >= run.THRESHOLD
    masks = [((y==c)[:,None] & (predicted==z)) for c in (0,1) for z in (0,1)]
    tn,fp,fn,tp = [np.sum(m*w[:,None], axis=0) for m in masks]
    migrant, resident = tp/(tp+fn), tn/(tn+fp)
    acc = (tp+tn)/(tn+fp+fn+tp)
    ba = (migrant+resident)/2
    def difference(x):
        return np.where(np.abs(x-x[0])<=run.TOL, 0., x-x[0])
    out = dict(accuracy=acc, balanced_accuracy=ba, migrant_recall=migrant,
               resident_recall=resident, delta_accuracy=difference(acc),
               delta_balanced_accuracy=difference(ba), tn=tn, fp=fp, fn=fn, tp=tp,
               ties=(p==run.THRESHOLD).sum(axis=0))
    out.update({"raw_"+k:m.sum(axis=0) for k,m in zip(CELLS,masks)})
    return out


def score(d, p, seed):
    check(p.shape==(len(d),5), "OOF shape")
    rows = []
    for key, group in d.groupby(run.KEY,sort=False):
        modes = ["bird","record"] if key[-1]=="B" else ["bird"]
        y = group.y.to_numpy()
        pred = p[group.index]
        for mode in modes:
            w = group[mode+"_weight"].to_numpy()
            metrics = classify(y,pred,w)
            bs = np.average((y[:,None]-pred)**2,axis=0,weights=w)
            results = v.metric_matrix(bs)
            gain = results.pop("rf_gain")
            for i,model in enumerate(run.NAMES):
                r = dict(zip(run.KEY,key),seed=seed,weight=mode,model=model,records=len(group),
                         birds=group.bird.nunique(),rf_gain=gain if model=="RF" else np.nan)
                r.update({m:x[i] for m,x in {**results,**metrics}.items()})
                rows.append(r)
    return pd.DataFrame(rows)


def reference(d):
    long = read(v.ROOT/"run/oof.csv")
    keys = run.KEY+["obs"]
    idx = d.set_index(keys)
    check(len(long)==5*len(d) and long.protocol.eq("v1").all() and
          not long.duplicated(keys+["model"]).any(), "Reference coverage")
    for m in run.NAMES:
        sub = long[long.model==m].set_index(keys)
        check(len(sub)==len(d), "Reference model missing")
        for col in ["fold","bird","year","y","bird_weight","record_weight"]:
            check(sub.loc[idx.index,col].equals(idx[col]), "Invalid OOF key or weight")
    p = long.pivot(index=keys,columns="model",values="probability").loc[idx.index,run.NAMES]
    scores = score(d,p.to_numpy(),204)
    cols = ["bs","delta","bss","rf_gain","birds","records"]
    formal = read(v.ROOT/"run/pooled.csv").set_index(INDEX).sort_index()
    test = scores.set_index(INDEX).sort_index()
    check(test.index.equals(formal.index), "Pooled keys")
    np.testing.assert_allclose(test[cols],formal[cols],atol=run.TOL,rtol=0,equal_nan=True)
    # Preserve the original summation order and exact formal values in the reference export.
    scores[cols]=formal.loc[scores.set_index(INDEX).index,cols].to_numpy()
    scores[["records","birds"]]=scores[["records","birds"]].astype(int)
    CLASS.mkdir(exist_ok=True)
    scores.to_csv(CLASS/"v1_scores.csv",index=False)
    scores[INDEX+["records","birds",*CELLS,*["raw_"+c for c in CELLS]]].to_csv(CLASS/"v1_confusion.csv",index=False)
    print("PASS reference 7925 predictions, 60 scores. Exact probability ties in reference:",long.probability.eq(.5).sum())
    return scores


def distribution(values, ref):
    a = np.asarray(values,float)
    valid = a[np.isfinite(a)]
    check(len(valid)>0, "No finite repetitions")
    q = np.quantile(valid,[.025,.5,.975],method="linear")
    diff = valid-ref
    rank = 100*(np.mean(diff < -run.TOL) + .5*np.mean(abs(diff)<=run.TOL)) if np.isfinite(ref) else np.nan
    return dict(reference=ref,n=len(valid),undefined=len(a)-len(valid),mean=valid.mean(),
                median=q[1],sd=valid.std(ddof=1),p025=q[0],p975=q[2],
                positive=int((valid>0).sum()),above_zero_tol=int((valid>run.TOL).sum()),
                ties_zero=int((abs(valid)<=run.TOL).sum()),reference_percentile=rank)


def summarize(scores, ref):
    out=[]
    frozen = ref.set_index(INDEX)
    for key,g in scores.groupby(INDEX,sort=False):
        check(sorted(g.seed)==run.SEEDS,"Seed set")
        for measure in METRICS:
            if measure=="rf_gain" and key[-1]!="RF":
                continue
            stats = distribution(g[measure], frozen.at[key,measure])
            out.append(dict(zip(INDEX,key),metric=measure,**stats))
    return pd.DataFrame(out)


def repeat(d, ref):
    log=json.loads((CV/"run.json").read_text())
    check(log["status"]=="PASS" and log["manifest"]==v.sha(run.LOCK),"Incomplete run")
    per_seed, iterations = [],[]
    plan=read(run.PLAN)
    for seed in run.SEEDS:
        file=run.shard(seed)
        check(v.sha(file)==log["completed"][str(seed)],"OOF hash")
        with np.load(file) as f:
            check(f["seed"]==seed and np.array_equal(f["folds"],plan[f"seed_{seed}"]),"Seed alignment")
            per_seed.append(score(d,f["probability"],seed))
            iterations.extend([[seed,*i] for i in f["iterations"]])
    all_scores = pd.concat(per_seed,ignore_index=True)
    all_scores.to_csv(CV/"scores.csv",index=False)
    pd.DataFrame(iterations,columns=["seed",*run.KEY,"fold","LR-Sex","LR-Size","LR-Both"]).to_csv(
        CV/"iterations.csv",index=False)
    summary = summarize(all_scores,ref)
    TABLES.mkdir(exist_ok=True)
    summary.to_csv(TABLES/"split_sensitivity.csv",index=False)
    for i,metric in enumerate(["bss","accuracy","balanced_accuracy","migrant_recall","resident_recall",
                               "delta_accuracy","delta_balanced_accuracy","rf_gain"],1):
        summary[summary.metric==metric].to_csv(TABLES/f"{i:02d}_{metric}.csv",index=False)
    print("PASS",len(all_scores),"pooled repeat scores,",len(summary),"summary rows")
    print(summary.query("model=='LR-Both' and metric=='bss' and weight=='bird'").round(5).to_string(index=False))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("stage",choices=["reference","all"])
    args=parser.parse_args()
    run.guard()
    samples=read(v.F/"samples.csv")
    ref=reference(samples)
    if args.stage=="all":
        repeat(samples,ref)
    run.guard()

