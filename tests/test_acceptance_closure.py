"""Focused remaining v2 acceptance cases; independent hand calculations."""
import json
from pathlib import Path
import numpy as np
import pytest
from aethereconomics import Project, run, compare, sweep
from aethereconomics.contracts import ContractError, canonical
from aethereconomics.gallery import gallery
from aethereconomics.project import load_project, read_bounded
from aethereconomics.exports import values_csv, read_values_csv

G={e["id"]:e["project"] for e in gallery()}
def result(name, **changes):
    p=Project.model_validate(G[name])
    return run(Project.model_validate({**p.model_dump(),"parameters":{**p.parameters,**changes}}))

def test_schema_version_and_bounded_import(tmp_path):
    p=tmp_path/"p.json"
    p.write_text(json.dumps({"schema_version":2,"model_id":"diagnostic_sum","parameters":{"a":1,"b":2}}))
    with pytest.raises(ContractError,match="unsupported schema version"):
        load_project(p)
    with pytest.raises(ContractError,match="size limit"):
        read_bounded(p,8)

def test_price_floor_and_invalid_consumer():
    r=result("linear_market",control="floor",control_price=80)
    assert r.status=="ok",r.warnings
    assert r.values["quantity"]==10
    assert r.values["total_surplus"]==600
    assert r.values["deadweight_loss"]==200
    assert result("cobb_douglas",price_x=0).status=="invalid"
    r=result("cobb_douglas")
    x,y=r.values["hicks_demand"]
    a=.4
    assert x**a*y**(1-a)==pytest.approx(20**a*12**(1-a))
    assert 4*x+5*y==pytest.approx(r.values["compensated_income"])

def test_competitive_monopoly_symmetric_cournot():
    common=dict(demand_intercept=100,demand_slope=2,marginal_intercepts=[10,10],
                marginal_slopes=[1,1],sunk_fixed_costs=[0,0])
    c=result("firm_market",mode="competitive",competitive_price=20,**common)
    assert c.status=="ok",c.warnings
    assert c.values["quantity_by_firm"]==pytest.approx([10,10])
    n=result("firm_market",mode="cournot",**common)
    assert n.status=="ok",n.warnings
    assert n.values["quantity_by_firm"]==pytest.approx([90/7,90/7])
    m=result("firm_market",mode="monopoly",demand_intercept=100,demand_slope=2,
             marginal_intercepts=[10],marginal_slopes=[1],sunk_fixed_costs=[0])
    assert m.status=="ok",m.warnings
    assert m.values["total_quantity"]==pytest.approx(18)
    z=result("firm_market",mode="monopoly",demand_intercept=100,demand_slope=2,
             marginal_intercepts=[100],marginal_slopes=[1],sunk_fixed_costs=[0])
    assert z.status=="ok" and z.values["total_quantity"]==0

def test_singular_and_inconsistent_aggregate_system():
    common=dict(interest_sensitivity=0,money_income_sensitivity=0,money_interest_sensitivity=0)
    assert result("is_lm",real_money=0,**common).status=="nonunique"
    assert result("is_lm",real_money=1,**common).status=="infeasible"

def test_invalid_weights_and_assignments():
    assert result("linear_regression",weights=[1,1,1,1,0,1]).status=="invalid"
    assert result("difference_in_differences",treatment=[0,1,0,1]).status=="invalid"
    assert result("randomized_means",unit_ids=["a","a","c","d"]).status=="invalid"

def test_rolling_seasonal_forecast_oracle():
    x=[1.,2.,3.,4.]*6
    r=result("forecast_evaluation",values=x,labels=[],methods=["naive","seasonal_naive"],
             min_train=8,rolling_size=8,window="rolling",horizon=3,origin_step=2,season=4)
    assert r.status=="ok",r.warnings
    folds=r.values["folds"]
    assert folds and all(f["train_stop_exclusive"]-f["train_start"]==8 for f in folds)
    for f in folds:
        origin=f["origin"]
        assert f["models"]["seasonal_naive"]["predictions"]==x[origin:origin+3]
        assert f["models"]["naive"]["predictions"]==[x[origin-1]]*3
        assert f["common_score_offsets"]==[0,1,2]
    assert r.values["scores"]["seasonal_naive"]["rmse"]==0

def test_nested_csv_roundtrip_and_failed_cell():
    r=result("forecast_evaluation")
    assert r.status=="ok",r.warnings
    restored,_=read_values_csv(values_csv(r))
    assert canonical(restored)==canonical(r.values)
    p=Project.model_validate(G["linear_market"])
    cells=sweep(p,"demand_slope",[2,0,4])
    assert [c["result"]["status"] for c in cells]==["ok","invalid","ok"]
    assert compare(run(p),run(p),"quantity")["delta"]==0

def test_independent_dependency_boundary():
    import importlib.metadata as md
    import aethereconomics
    root=Path(aethereconomics.__file__).parent
    for p in root.rglob("*"):
        if p.suffix in {".py",".js",".html",".css"}:
            assert "civitas" not in p.read_text(encoding="utf-8").lower(),p
    assert all("civitas" not in x.lower() for x in md.requires("aethereconomics") or [])
