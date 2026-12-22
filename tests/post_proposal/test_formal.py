import numpy as np
import pandas as pd
import pytest
from scripts.post_proposal import formal as f


def data():
    return pd.DataFrame(dict(bird=list("aabcde"),y=[1,0,1,0,1,0],
                             sex=list("FFMMFF"),size=[1.,1.,2.,4.,30.,40.]))


def test_weighted_prevalence_local_transforms_and_repeat(monkeypatch):
    d = data()
    t,v = d.iloc[:4],d.iloc[4:]
    w = f.training_weights(t.bird)
    np.testing.assert_allclose(w,[2/3,2/3,4/3,4/3])
    seen = []
    original = f.LogisticRegression.fit
    def spy(model,x,y,**kw):
        seen.append(x.copy())
        np.testing.assert_allclose(kw["sample_weight"],w)
        return original(model,x,y,**kw)
    monkeypatch.setattr(f.LogisticRegression,"fit",spy)
    p,_ = f.predict(t,v,w)
    q,_ = f.predict(t,v.assign(y=[0,1]),w)
    np.testing.assert_array_equal(p,q)
    assert p.shape==(2,5)
    np.testing.assert_allclose(p[:,0],.5)
    np.testing.assert_allclose(seen[1][:,0],np.array([-1,-1,0,2])/np.sqrt(1.5))
    np.testing.assert_array_equal(seen[0],[[1,0],[1,0],[0,1],[0,1]])
    np.testing.assert_allclose(seen[2],np.c_[seen[0],seen[1]])
    # A previously unseen validation category cannot expand the training design.
    f.predict(t.assign(sex="M"),v,w)
    assert seen[-3].shape==(4,1)


def test_bootstrap_and_pooled_ratio():
    d = data().iloc[:3].assign(bird_weight=[.5,.5,1],record_weight=1)
    p = np.array([[.5,1,1,1,0],[.5,0,1,0,1],[.25,0,1,0,1]])
    draws = np.array([[0,0],[1,1],[0,1]])
    z,b = f.paired(d,p,"bird",draws)
    assert z["bs"][1]==.5 and z["bs"][0]==.40625
    assert z["bss"][1]==pytest.approx(1-.5/.40625)
    np.testing.assert_allclose(b["bs"][:,1],[0,1,.5])
    np.testing.assert_allclose(b["rf_gain"],[-1,1,0])
    r,u = f.paired(d,p,"record",draws)
    assert r["bs"][1]==pytest.approx(1/3)
    np.testing.assert_allclose(u["bs"][:,1],[0,1,1/3])
    assert np.isnan(f.metric_matrix(np.zeros(5))["bss"]).all()


def test_earliest_valid_and_duplicate():
    x=data().assign(row=range(6),adult=True,season=True,original="sample",year=[2018,2017,2017,2017,2017,2017])
    x.loc[1,"size"]=np.nan
    a,b,_=f.select(x,"demo","demo")
    assert a.iloc[0].year==2018
    x.loc[1,"size"]=1
    assert f.select(x,"demo","demo")[0].iloc[0].year==2017
    x.loc[1,"year"]=2018
    with pytest.raises(ValueError,match="duplicate"):
        f.select(x,"demo","demo")


def test_aligned_coverage():
    a=pd.DataFrame(dict(bird=range(60),y=[0,1]*30))
    b=pd.concat([a,a],ignore_index=True)
    assert not f.splits(a,b)
    assert (b.fold==b.bird.map(a.set_index("bird").fold)).all()
    assert b.groupby("bird").fold.nunique().eq(1).all()
    assert sum(b.fold.eq(i).sum() for i in (1,2,3))==120
    c=a.drop(columns="fold")
    f.splits(c,b)
    assert c.fold.equals(a.fold)


def test_bad_inputs():
    t,v=data().iloc[:4],data().iloc[4:]
    for val in [v.assign(sex=None),v.assign(size=np.inf),v.assign(y=0),v.assign(bird="a")]:
        with pytest.raises(ValueError):
            f.predict(t,val,np.ones(4))
    with pytest.raises(ValueError):
        f.training_weights(["a",None])

