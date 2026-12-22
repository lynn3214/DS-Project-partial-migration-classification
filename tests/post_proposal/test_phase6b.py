import numpy as np
import pandas as pd
import pytest
from scripts.post_proposal import phase6b as s


def test_repeated_alignment():
    a = pd.DataFrame(dict(system="fixture", rule="test", analysis="A",
                          bird=np.arange(60), y=[1, 0]*30))
    b = pd.concat([a, a.iloc[:20].assign(y=1)], ignore_index=True).assign(analysis="B")
    d = pd.concat([a,b], ignore_index=True)
    f = s.split_vector(d, 1001)
    assert np.array_equal(f, s.split_vector(d, 1001))
    assert not np.array_equal(f, s.split_vector(d, 1002))
    assert d.assign(f=f).groupby("bird").f.nunique().eq(1).all()
    for _, block in d.groupby("analysis"):
        checks = list(s.validate(block.y.to_numpy(), block.bird.to_numpy(), f[block.index]))
        assert len(checks)==3 and sum(r["valid_rows"] for r in checks)==len(block)
    f[-1] = (f[-1] % 3)+1
    with pytest.raises(ValueError, match="overlap"):
        list(s.validate(b.y.to_numpy(), b.bird.to_numpy(), f[len(a):]))


def test_reject_infeasible():
    with pytest.raises(ValueError, match="Insufficient"):
        list(s.validate(np.array([0,1]*6), np.arange(12), np.repeat([1,2,3], 4)))


from scripts.post_proposal.phase6b_score import classify, distribution


def test_threshold_weighting_and_paired_deltas():
    # Three birds. The first has two observations with different labels.
    y = np.array([1,0,1,0])
    p = np.array([[.4,.5],[.4,.5],[.4,.2],[.4,.1]])
    z = classify(y,p,[.5,.5,1,1])
    np.testing.assert_allclose(z["accuracy"],[.5,.5])
    np.testing.assert_allclose(z["balanced_accuracy"],[.5,.5])
    np.testing.assert_allclose(z["migrant_recall"],[0,1/3])
    np.testing.assert_allclose(z["resident_recall"],[1,2/3])
    np.testing.assert_array_equal(z["ties"],[0,2])
    np.testing.assert_allclose([z[k][1] for k in ["tn","fp","fn","tp"]],[1,.5,1,.5])
    np.testing.assert_allclose(z["delta_accuracy"],[0,0])
    z=classify([1,1,0],[[.6,.9],[.6,.45],[.6,.1]],[.5,1,1])
    np.testing.assert_allclose(z["accuracy"],[.6,.6])
    np.testing.assert_allclose(z["balanced_accuracy"],[.5,2/3])
    np.testing.assert_allclose(z["delta_balanced_accuracy"],[0,1/6])
    raw=classify([1,1,0],[[.6,.9],[.6,.45],[.6,.1]],[1,1,1])
    assert raw["balanced_accuracy"][1]==.75


def test_percentile_and_tie_rules():
    x=distribution([-1,0,0,1],0)
    assert x["reference_percentile"]==50
    assert x["positive"]==1 and x["ties_zero"]==2
    assert x["p025"]==pytest.approx(-.925)
    assert x["p975"]==pytest.approx(.925)
    assert x["sd"]==pytest.approx(np.sqrt(2/3))


@pytest.mark.parametrize("y,p,w",[
    ([1,1],[[.1],[.1]],[1,1]), ([0,1],[[.1],[1.1]],[1,1]),
    ([0,1],[[np.nan],[.1]],[1,1]), ([0,1],[[.1],[.1]],[0,1]),
    ([0,1],[[.1],[.1]],[1])
])
def test_invalid_classification(y,p,w):
    with pytest.raises(ValueError):
        classify(y,p,w)

