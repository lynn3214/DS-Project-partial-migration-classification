"""Phase 6B split plan and repeat fits. Run from the project root."""
import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold
from threadpoolctl import threadpool_limits

from . import formal as v

ROOT = Path("reports/supplementary_analyses/v1")
CV = ROOT / "repeated_cv"
PLAN = CV / "assignments.csv.gz"
LOCK = ROOT / "supplement_manifest.json"
SEEDS = list(range(1001, 1101))
THRESHOLD = 0.5
TOL = 1e-12
KEY = ["system", "rule", "analysis"]
NAMES = v.NAMES
check = v.check


def read(path):
    return pd.read_csv(path, float_precision="round_trip")


def source_guard():
    original = v.guard()
    verified = json.loads((v.ROOT/"verification.json").read_text())
    check(verified["status"] == "PASS", "Original verification status")
    for path, value in verified["files"].items():
        check(v.sha(path) == value, "Original verification mismatch "+path)
    return [len(original["files"]), len(verified["files"])]


def guard():
    source_guard()
    lock = json.loads(LOCK.read_text())
    for path, digest in lock["files"].items():
        check(v.sha(path) == digest, "Supplement mismatch "+path)
    check(lock["seeds"] == SEEDS and lock["threshold"] == THRESHOLD, "Settings")
    return lock


def split_vector(samples, seed):
    """Stratify the A rows once per rule. Transfer memberships by bird key."""
    result = np.zeros(len(samples), dtype=int)
    for _, pop in samples.groupby(KEY[:2], sort=False):
        first = pop[pop.analysis == "A"]
        years = pop[pop.analysis == "B"]
        check(first.bird.is_unique and set(first.bird) == set(years.bird), "A/B keys")
        split = StratifiedKFold(n_splits=3, shuffle=True, random_state=seed)
        for f, (_, val) in enumerate(split.split(first, first.y), 1):
            result[first.index[val]] = f
        mapping = dict(zip(first.bird, result[first.index]))
        result[years.index] = years.bird.map(mapping)
    check(np.isin(result, [1, 2, 3]).all(), "Incomplete assignment")
    return result


def validate(y, ids, folds):
    check(set(folds) == {1, 2, 3}, "Missing fold")
    for f in (1, 2, 3):
        vmask = folds == f
        valid, train = set(ids[vmask]), set(ids[~vmask])
        check(not valid & train, "Bird overlap")
        check(set(y[vmask]) == set(y[~vmask]) == {0, 1}, "Class missing")
        counts = [len(set(ids[vmask & (y == c)])) for c in [0, 1]]
        check(len(valid) >= 10 and min(counts) >= 5, "Insufficient validation birds")
        yield dict(fold=f, train_rows=int((~vmask).sum()), train_birds=len(train),
                   valid_rows=int(vmask.sum()), valid_birds=len(valid),
                   resident_birds=counts[0], migrant_birds=counts[1], overlap=0)


def prepare():
    check(not LOCK.exists(), "Already locked")
    counts = source_guard()
    d = read(v.F/"samples.csv")
    check(len(d) == 1585 and not d.duplicated(KEY+["obs"]).any(), "Sample keys")
    check(np.array_equal(split_vector(d, 204), d.fold), "Reference assignment")
    plan = {f"seed_{s}": split_vector(d, s) for s in SEEDS}
    diag = []
    for key, group in d.groupby(KEY, sort=False):
        for seed in SEEDS:
            folds = plan[f"seed_{seed}"][group.index]
            for row in validate(group.y.to_numpy(), group.bird.to_numpy(), folds):
                diag.append(dict(zip(KEY, key), seed=seed, **row))
    check(len(diag) == 2400, "Incomplete diagnostics")
    CV.mkdir(parents=True, exist_ok=True)
    df = pd.concat([d[KEY+["obs","bird","year","fold"]], pd.DataFrame(plan)], axis=1)
    df.to_csv(PLAN, index=False, compression={"method":"gzip", "mtime":0})
    pd.DataFrame(diag).to_csv(CV/"fold_checks.csv", index=False)
    files = [ROOT/"supplementary_protocol.md", PLAN, CV/"fold_checks.csv",
             Path("scripts/post_proposal/phase6b.py"), v.MANIFEST, v.ROOT/"verification.json",
             *[p for p in v.ROOT.rglob("*") if p.is_file() and p.name != ".DS_Store"]]
    v.dump(LOCK, dict(locked_utc=v.timestamp(), seeds=SEEDS, reference=204, threshold=THRESHOLD,
                      tolerance=TOL, models=NAMES, environment=v.env(), source_checks=counts,
                      files={str(p):v.sha(p) for p in files}))
    print("PASS source records", counts, "locked", guard()["locked_utc"], "splits", len(diag))
    print(pd.DataFrame(diag)[["valid_birds","resident_birds","migrant_birds"]].min())


def fit_seed(samples, folds):
    """Keep the source row order, including within the bootstrap-based forest."""
    p = np.full((len(samples), len(NAMES)), np.nan)
    iterations = []
    for key, group in samples.groupby(KEY, sort=False):
        for f in (1, 2, 3):
            held = folds[group.index] == f
            train, val = group.loc[~held], group.loc[held]
            check(np.isnan(p[val.index]).all(), "OOF reuse")
            w = v.training_weights(train.bird)
            prob, steps = v.predict(train, val, w)
            p[val.index] = prob
            iterations.append([*key, f, *steps])
    check(np.isfinite(p).all() and len(iterations) == 24, "Predictions missing")
    return p, iterations


def shard(seed):
    return CV/"internal"/f"seed_{seed}.npz"


def worker(seed):
    d = read(v.F/"samples.csv")
    plan = read(PLAN)
    check(plan[KEY+["obs"]].equals(d[KEY+["obs"]]), "Frozen order")
    folds = plan[f"seed_{seed}"].to_numpy()
    with threadpool_limits(limits=1):
        p, it = fit_seed(d, folds)
    target = shard(seed)
    tmp = target.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, seed=seed, folds=folds, probability=p, iterations=np.asarray(it))
    tmp.replace(target)
    return seed, v.sha(target)


def run(workers):
    guard()
    check(1 <= workers <= 8, "Worker count")
    path = CV/"run.json"
    (CV/"internal").mkdir(exist_ok=True)
    if path.exists():
        log = json.loads(path.read_text())
        check(log["manifest"] == v.sha(LOCK), "Changed lock")
        for seed, digest in log["completed"].items():
            check(v.sha(shard(int(seed))) == digest, "Changed checkpoint")
        check(log["status"] != "PASS", "All repetitions complete")
        log.setdefault("resumed", []).append(v.timestamp())
    else:
        log = dict(started=v.timestamp(), manifest=v.sha(LOCK), completed={}, failures=[])
    log.update(status="RUNNING", workers=workers)
    def save():
        tmp = path.with_suffix(".tmp")
        v.dump(tmp, log)
        tmp.replace(path)
    save()
    try:
        remaining = [s for s in SEEDS if str(s) not in log["completed"]]
        with ProcessPoolExecutor(max_workers=workers) as pool:
            jobs = {pool.submit(worker, s):s for s in remaining}
            for job in as_completed(jobs):
                seed, digest = job.result()
                log["completed"][str(seed)] = digest
                save()
                print(v.timestamp(), len(log["completed"]), "of 100", flush=True)
        guard()
        check(set(log["completed"]) == set(map(str, SEEDS)), "Coverage")
        log.update(status="PASS", ended=v.timestamp(), combinations=len(SEEDS)*120)
    except BaseException as exc:
        log["failures"].append(dict(when=v.timestamp(), message=repr(exc)))
        log["status"] = "FAILED"
        raise
    finally:
        save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["prepare","run"])
    parser.add_argument("--workers", type=int, default=min(6, os.cpu_count() or 1))
    args = parser.parse_args()
    if args.stage == "prepare":
        prepare()
    else:
        run(args.workers)

