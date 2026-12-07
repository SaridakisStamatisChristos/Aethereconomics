import numpy as np
import pytest
import statsmodels.api as sm
from aethereconomics import Project, run
from aethereconomics.contracts import ContractError, digest
from aethereconomics.data import import_csv, join, inspect, select_rows, select_columns
from aethereconomics.engine import model_catalog
from aethereconomics.forecasting import forecast_one


def solve(name,**changes):
    p=next(x["example"] for x in model_catalog() if x["id"]==name).copy()
    p.update(changes)
    r=run(Project(model_id=name,parameters=p))
    assert r.status=="ok",r.warnings
    return r.values


def test_csv_and_join():
    spec={"columns":[{"source":"date","name":"date","kind":"date","date_format":"%d/%m/%Y"},
                     {"source":"value","name":"value","kind":"number"}],
          "delimiter":";","decimal":",","time_column":"date","frequency":"month"}
    d=import_csv(b"date;value\n01/01/2020;1,5\n01/03/2020;\n",spec)
    assert d.columns["value"]==[1.5,None]
    assert inspect(d)["missing"]["value"]==1
    assert digest(d)==digest(import_csv(b"date;value\n01/01/2020;1,5\n01/03/2020;\n",spec))
    assert select_rows(d,[1]).time.labels==["2020-03-01"]
    assert select_columns(d,["value"]).columns=={"value":[1.5,None]}
    with pytest.raises(ContractError):
        import_csv(b"date;value\n01/01/2020;1\n01/01/2020;2\n",spec)
    with pytest.raises(ContractError):
        import_csv(b"date;value\n01/01/2020;1.5\n",spec)
    other=import_csv(b"date;value\n01/02/2020;3\n",dict(spec,columns=[spec["columns"][0],{"source":"value","name":"other","kind":"number"}]))
    result=join(d,other,"date","outer")
    assert result.time.labels==["2020-01-01","2020-02-01","2020-03-01"]
    assert result.columns["other"]==[None,3,None]
    assert result.columns["value"]==[1.5,None,None]


@pytest.mark.parametrize("weights",[None,[1,2,3,4,5,6]])
def test_regression_independent(weights):
    x=np.arange(6.); y=np.array([1,3,4,7,9,10.]); X=np.column_stack([np.ones(6),x])
    w=np.ones(6) if weights is None else np.array(weights)
    Xw=X*np.sqrt(w)[:,None]; yw=y*np.sqrt(w)
    beta=np.linalg.lstsq(Xw,yw,rcond=None)[0]
    v=solve("linear_regression",weights=weights)
    assert v["coefficients"]==pytest.approx(beta)
    fit=sm.OLS(yw,Xw).fit(cov_type="HC3")
    assert np.asarray(v["hc3_covariance"])==pytest.approx(fit.cov_params())
    assert sum(v["leverage"])==pytest.approx(2)
    assert Xw.T@(yw-Xw@beta)==pytest.approx([0,0],abs=1e-10)


def test_regression_rank_missing_leverage():
    r=run(Project(model_id="linear_regression",parameters={"x":[[1],[1],[1]],"y":[1,2,3]}))
    assert r.status=="nonidentified"
    r=solve("linear_regression",x=[[0],[0],[0],[1]],y=[1,2,3,4])
    assert r["hc3_covariance"] is None
    r=solve("linear_regression",x=[[0],[1],[2],[3]],y=[1,None,5,7],missing="drop")
    assert r["residuals"][1] is None and r["dropped_rows"]==[1]


def test_price_series_gini():
    v=solve("price_indices")
    assert v["laspeyres"]==pytest.approx([100,137.5])
    assert v["paasche"]==pytest.approx([100,135])
    assert v["fisher"][1]==pytest.approx(np.sqrt(137.5*135))
    v=solve("economic_series")
    assert v["growth"][2:4]==[None,None]
    assert v["real_values"][-1]==pytest.approx(140/1.2)
    v=solve("weighted_inequality",income=[1,2,5],weights=[1,2,3])
    x=np.array([1,2,5]); w=np.array([1,2,3])
    direct=np.sum(w[:,None]*w[None,:]*np.abs(x[:,None]-x[None,:]))/(2*w.sum()*(w@x))
    assert v["gini"]==pytest.approx(direct)
    assert solve("weighted_inequality",income=[0,0],weights=None)["gini"] is None


def test_ar_known_fixture_and_no_leakage():
    series=[3.]
    for _ in range(20): series.append(2+.7*series[-1])
    fit=forecast_one(series,"ar",3,4,1,.95,1e-9)
    assert fit["coefficients"]==pytest.approx([2,.7])
    assert fit["predictions"][0]==pytest.approx(2+.7*series[-1])
    a=solve("forecast_evaluation",values=series,methods=["naive","ar"],min_train=10,horizon=2)
    changed=series[:10]+[999.]*11
    b=solve("forecast_evaluation",values=changed,methods=["naive","ar"],min_train=10,horizon=2)
    assert a["folds"][0]["models"]==b["folds"][0]["models"]
    assert a["scores"]["ar"]["n"]==a["scores"]["naive"]["n"]
    v=solve("forecast_evaluation",values=[1,2,3,None,5,6,7,8,9,10],methods=["naive","ar"],min_train=6,horizon=2)
    assert v["folds"][0]["models"]["ar"]["status"]=="invalid"
    assert v["scores"]["naive"]["n"]==0


def test_causal_design():
    v=solve("difference_in_differences")
    assert v["estimate"]==3 and v["standard_error"] is None
    v=solve("randomized_means")
    assert v["estimate"]==3 and v["standard_error"]==pytest.approx(np.sqrt(.5))
    r=run(Project(model_id="difference_in_differences",parameters={"outcome":[1,2,3,4],"group":[0,0,1,1],"period":[0,0,0,1]}))
    assert r.status=="nonidentified"
