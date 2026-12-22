"""Configurable non-final grouped classification evaluation utilities."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

@dataclass
class FoldResult:
    baseline_probability: float
    baseline_brier: float
    model_brier: dict
    brier_skill: dict
    n_train: int
    n_valid: int

def validate_fold(train_idx, valid_idx, groups):
    tr=set(np.asarray(groups)[train_idx]); va=set(np.asarray(groups)[valid_idx])
    if tr & va: raise ValueError(f'Group leakage: {len(tr & va)} group(s) cross partitions')
    if not len(train_idx) or not len(valid_idx): raise ValueError('Empty train or validation fold')

def _weights(index, weights):
    if weights is None: return None
    w=np.asarray(weights,dtype=float)
    if len(w)!=len(index) or np.any(~np.isfinite(w)) or np.any(w<0) or w.sum()<=0:
        raise ValueError('Weights must be finite, nonnegative, positive-sum, and align with rows')
    return w

def brier_score(y, p, sample_weight=None):
    y=np.asarray(y,dtype=float); p=np.asarray(p,dtype=float)
    if len(y)!=len(p) or not len(y) or np.any((y<0)|(y>1)) or np.any((p<0)|(p>1)): raise ValueError('Invalid labels/probabilities')
    w=_weights(y,sample_weight)
    return float(np.average((p-y)**2,weights=w))

def equal_bird_weights(groups):
    """Give each bird total weight 1, distributed across its records."""
    g=pd.Series(groups)
    if g.isna().any(): raise ValueError('Bird groups cannot be missing')
    counts=g.value_counts()
    return g.map(lambda x:1.0/counts[x]).to_numpy(dtype=float)

def brier_skill_score(y, prediction, baseline_prediction, sample_weight=None):
    """Pooled BSS on the exact same evaluation rows and weights."""
    model=brier_score(y,prediction,sample_weight)
    base=brier_score(y,baseline_prediction,sample_weight)
    if base == 0: raise ValueError('Baseline Brier is zero; skill ratio undefined')
    return 1.0-model/base

def validate_oof_coverage(indices, n_rows, repetitions=1):
    counts=np.zeros(n_rows,dtype=int)
    for idx in indices: counts[np.asarray(idx,dtype=int)] += 1
    expected=np.full(n_rows,repetitions,dtype=int)
    if not np.array_equal(counts,expected):
        raise ValueError('OOF indices must cover each intended row exactly once per repetition')

def evaluate_fold(frame, y_col, group_col, train_idx, valid_idx, feature_sets,
                  categorical=('Sex',), numeric=(), train_weights=None, eval_weights=None,
                  random_state=0):
    """Fit only on training fold. feature_sets maps model labels to column lists."""
    validate_fold(train_idx,valid_idx,frame[group_col].to_numpy())
    tr=frame.iloc[train_idx]; va=frame.iloc[valid_idx]
    ytr=pd.to_numeric(tr[y_col],errors='raise').to_numpy(); yva=pd.to_numeric(va[y_col],errors='raise').to_numpy()
    if set(np.unique(ytr))- {0,1} or set(np.unique(yva))- {0,1}: raise ValueError('Both folds require binary labels encoded 0/1')
    if len(np.unique(ytr))<2: raise ValueError('Training fold has one class; prevalence baseline/model is not estimable')
    tw=_weights(train_idx,train_weights); ew=_weights(valid_idx,eval_weights)
    prevalence=float(np.average(ytr,weights=tw)) if tw is not None else float(ytr.mean())
    bp=np.full(len(yva),prevalence)
    bb=brier_score(yva,bp,ew)
    scores={}; skills={}
    for name,cols in feature_sets.items():
        cats=[c for c in cols if c in categorical]; nums=[c for c in cols if c in numeric]
        if set(cols)-set(cats)-set(nums): raise ValueError(f'Unspecified feature type: {set(cols)-set(cats)-set(nums)}')
        transformers=[]
        if cats: transformers.append(('cat',Pipeline([('impute',SimpleImputer(strategy='most_frequent')),('onehot',OneHotEncoder(handle_unknown='ignore'))]),cats))
        if nums: transformers.append(('num',Pipeline([('impute',SimpleImputer(strategy='median')),('scale',StandardScaler())]),nums))
        prep=ColumnTransformer(transformers)
        model=Pipeline([('preprocess',prep),('model',LogisticRegression(random_state=random_state,max_iter=1000))])
        model.fit(tr[cols],ytr,model__sample_weight=tw)
        p=model.predict_proba(va[cols])[:,1]
        score=brier_score(yva,p,ew); scores[name]=score
        skills[name]=float(1-score/bb) if bb>0 else float('nan')
    return FoldResult(prevalence,bb,scores,skills,len(tr),len(va))
