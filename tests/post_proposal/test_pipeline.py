import numpy as np
import pandas as pd
import pytest
from scripts.post_proposal.evaluation.pipeline import (brier_score,evaluate_fold,validate_fold,
 equal_bird_weights,brier_skill_score,validate_oof_coverage)

def fixture():
 return pd.DataFrame({'bird':['a','a','b','b','c','c','d','d'],'y':[0,0,0,1,1,1,0,1], 'Sex':['F','F','M','M','F','F','M','M'],'size':[1.,2.,3.,4.,5.,6.,7.,8.]})
def test_group_leakage_rejected():
 with pytest.raises(ValueError,match='Group leakage'): validate_fold([0,2,4,6],[1,3,5,7],fixture().bird)
def test_metrics_independent_expected():
 assert brier_score([0,1],[.2,.8])==pytest.approx(.04)
def test_baseline_training_only_and_preprocess_fit_train():
 d=fixture(); d.loc[7,'size']=10000
 res=evaluate_fold(d,'y','bird',[0,1,2,3],[4,5,6,7],{'sex':['Sex'],'size':['size'],'both':['Sex','size']},categorical=['Sex'],numeric=['size'])
 assert res.baseline_probability==.25
 assert res.baseline_brier==pytest.approx(.4375)
 assert all(0<=v<=1 for v in res.model_brier.values())
def test_weights_and_invalid_fold():
 assert brier_score([0,1],[0,1],[3,1])==0
 with pytest.raises(ValueError): brier_score([0,1],[0,1],[0,0])
 with pytest.raises(ValueError,match='one class'):
  evaluate_fold(fixture(),'y','bird',[0,1],[2,3,4,5,6,7],{'sex':['Sex']},categorical=['Sex'])
def test_missing_imputed():
 d=fixture(); d.loc[0,'size']=np.nan
 r=evaluate_fold(d,'y','bird',[0,1,2,3],[4,5,6,7],{'size':['size']},categorical=[],numeric=['size'])
 assert 'size' in r.model_brier

def test_equal_bird_weighting_and_bss():
 y=[0,0,1]; p=[0,0,0]; base=[.5,.5,.5]
 rw=brier_score(y,p); bw=equal_bird_weights(['a','a','b'])
 assert bw.tolist()==pytest.approx([.5,.5,1.])
 assert brier_score(y,p,bw)==pytest.approx(.5)
 assert brier_skill_score(y,p,base)==pytest.approx(1-(1/3)/.25)

def test_oof_exact_coverage_and_determinism():
 idx=[[0,1],[2,3],[4,5]]
 validate_oof_coverage(idx,6)
 validate_oof_coverage(idx+idx,6,repetitions=2)
 with pytest.raises(ValueError,match='cover each'):
  validate_oof_coverage([[0,1],[2,3]],6)
 a=evaluate_fold(fixture(),'y','bird',[0,1,2,3],[4,5,6,7],{'sex':['Sex']},categorical=['Sex'])
 b=evaluate_fold(fixture(),'y','bird',[0,1,2,3],[4,5,6,7],{'sex':['Sex']},categorical=['Sex'])
 assert a==b
