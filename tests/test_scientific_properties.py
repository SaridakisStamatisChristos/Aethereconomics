"""Independent bounded randomized scientific invariants and metadata regressions."""
import numpy as np
import pytest
from aethereconomics import Project, run, compare, Unit
from aethereconomics.contracts import ContractError
from aethereconomics.gallery import gallery

G={e["id"]:e["project"] for e in gallery()}
def project(id, **changes):
    p=Project.model_validate(G[id])
    return Project.model_validate({**p.model_dump(),"parameters":{**p.parameters,**changes}})
def solve(p):
    r=run(p)
    assert r.status=="ok",r.warnings
    return r.values

def test_random_market_welfare():
    rng=np.random.default_rng(42)
    for _ in range(25):
        a,b,c,d=map(float,rng.uniform(1,10,4))
        a+=20
        tax=float(rng.uniform(0,a-c))
        v=solve(project("linear_market",demand_intercept=a,demand_slope=b,supply_intercept=c,supply_slope=d,tax=tax))
        q=v["quantity"]
        assert v["buyer_price"]-v["seller_price"]==pytest.approx(tax)
        assert v["total_surplus"]==pytest.approx((a-c)*q-(b+d)*q*q/2)
        assert v["deadweight_loss"]>=-1e-10

def test_random_gini_pairwise_and_permutation():
    rng=np.random.default_rng(43)
    for _ in range(15):
        x=rng.uniform(0,20,10); w=rng.uniform(.1,2,10)
        g=np.sum(w[:,None]*w[None,:]*np.abs(x[:,None]-x[None,:]))/(2*w.sum()*(w@x))
        r=solve(project("weighted_inequality",income=x.tolist(),weights=w.tolist()))
        assert r["gini"]==pytest.approx(g)
        order=rng.permutation(len(x))
        s=solve(project("weighted_inequality",income=(x[order]*5).tolist(),weights=(w[order]*2).tolist()))
        assert s["gini"]==pytest.approx(g)

def test_compare_currency_and_regression_definition():
    p=project("linear_market")
    a=run(p.model_copy(update={"units":{"buyer_price":Unit(quantity="currency units per good",basis="nominal",currency="EUR")}}))
    b=run(p.model_copy(update={"units":{"buyer_price":Unit(quantity="currency units per good",basis="nominal",currency="USD")}}))
    assert a.status==b.status=="ok"
    assert a.units["total_surplus"].currency=="EUR"
    with pytest.raises(ContractError,match="unit"):
        compare(a,b,"total_surplus")
    r=run(project("linear_regression"))
    y=r.input.parameters["y"]
    s=run(project("linear_regression",y=[v+1 for v in y]))
    with pytest.raises(ContractError,match="same outcome"):
        compare(r,s,"r_squared")

def test_regular_time_and_bound_labels():
    from aethereconomics.contracts import Dataset,TimeAxis,DatasetBinding
    values=[float(i%3) for i in range(18)]
    labels=[f"{2020+i//12}-{1+i%12:02d}" for i in range(18)]
    p=project("forecast_evaluation",values=values,labels=[],methods=["naive"],min_train=6,horizon=2)
    d=Dataset(columns={"v":values},time=TimeAxis(labels=labels,frequency="month"))
    data=p.model_dump();data["parameters"].pop("values")
    data["datasets"]={"d":d};data["bindings"]={"values":DatasetBinding(dataset="d",columns=["v"])}
    r=run(Project.model_validate(data))
    assert r.status=="ok",r.warnings
    assert r.time.labels==labels and r.values["labels"]==labels
    data["datasets"]={"d":Dataset(columns={"v":values},time=TimeAxis(labels=labels[:-1]+["2022-01"],frequency="month"))}
    r=run(Project.model_validate(data))
    assert r.status=="invalid" and "irregular" in r.warnings[0]

def test_overflow_is_not_no_trade():
    p=project("linear_market",demand_slope=1e308,supply_slope=1e308)
    assert run(p).status=="numerical_failure"

def test_all_gallery_chart_exports():
    from aethereconomics.exports import figure_bytes,chart_csv
    from aethereconomics.visualization import charts
    seen=set()
    for e in gallery():
        r=run(e["project"])
        assert r.status=="ok",r.warnings
        if r.model_id in seen:continue
        seen.add(r.model_id)
        for c in charts(r):
            assert chart_csv(c)
            assert figure_bytes(c).startswith(b"\x89PNG")
    assert len(seen)==19
