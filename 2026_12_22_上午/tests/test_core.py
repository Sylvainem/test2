import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pytest
import ensemble_core as ec


def test_majority_vote_basics():
    assert ec.majority_vote_accuracy(1, 0.6) == pytest.approx(0.6)
    assert ec.majority_vote_accuracy(3, 0.6) == pytest.approx(0.648)
    assert ec.majority_vote_accuracy(101, 0.6) > ec.majority_vote_accuracy(11, 0.6)
    assert ec.majority_vote_accuracy(101, 0.4) < 0.4  # p<0.5 越多越糟


@pytest.mark.parametrize("key", list(ec.CLASSIC_DATASETS.values()))
def test_datasets(key):
    X, y = ec.load_dataset(key)
    assert len(X) == len(y) and y.nunique() >= 2


@pytest.mark.parametrize("name", ec.ALL_MODELS)
def test_models_fit(name):
    X, y = ec.load_dataset("iris")
    Xtr, Xte, ytr, yte = ec.split(X, y)
    assert ec.build_model(name, 10).fit(Xtr, ytr).score(Xte, yte) > 0.8


def test_bagging_by_hand():
    X, y = ec.load_dataset("cancer")
    Xtr, Xte, ytr, yte = ec.split(X, y)
    accs, ens, preds = ec.bagging_by_hand(Xtr, ytr, Xte, yte, 15)
    assert len(accs) == 15 and preds.shape == (15, len(yte))
    assert ens >= min(accs)
