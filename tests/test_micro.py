import numpy as np
import pytest
from scipy.optimize import minimize_scalar
from aethereconomics import Project,run,sweep
from aethereconomics.research import sensitivity


def solve(model,**p):
    r=run(Project(model_id=model,parameters=p))
    assert r.status=="ok",r.warnings
    return r.values


@pytest.mark.parametrize("tax",[0,10,-10,100])
def test_market_welfare(tax):
    v=solve("linear_market",demand_intercept=100,demand_slope=2,supply_intercept=20,supply_slope=2,tax=tax)
    q=max(0,(80-tax)/4)
    assert v["quantity"]==pytest.approx(q)
    assert v["total_surplus"]==pytest.approx(80*q-2*q*q)
    assert v["deadweight_loss"]==pytest.approx(800-v["total_surplus"])
    if q:
        assert v["buyer_price"]-v["seller_price"]==pytest.approx(tax)


def test_control_corner():
    v=solve("linear_market",demand_intercept=100,demand_slope=2,supply_intercept=20,supply_slope=2,control="ceiling",control_price=30)
    assert v["quantity"]==5
    assert v["regime"]=="ceiling"
    v=solve("linear_market",demand_intercept=10,demand_slope=2,supply_intercept=20,supply_slope=2)
    assert v["quantity"]==0 and v["buyer_price"] is None


@pytest.mark.parametrize("alpha",[0,.4,1])
def test_consumer_numerical(alpha):
    v=solve("cobb_douglas",income=100,price_x=2,price_y=5,alpha=alpha,new_price_x=4,new_price_y=5)
    x,y=v["initial_demand"]
    assert 2*x+5*y==pytest.approx(100)
    opt=minimize_scalar(lambda x: -(x**alpha)*((100-2*x)/5)**(1-alpha),bounds=(0,50),method="bounded")
    assert x==pytest.approx(opt.x,abs=1e-4)
    assert np.add(v["hicks_substitution"],v["hicks_income_effect"])==pytest.approx(v["total_change"])


def test_cournot_best_responses():
    v=solve("firm_market",mode="cournot",demand_intercept=100,demand_slope=2,
      marginal_intercepts=[10,20,110],marginal_slopes=[1,2,1],sunk_fixed_costs=[0,0,0])
    q=v["quantity_by_firm"]
    assert q[-1]==0
    for i,(c,d) in enumerate(zip([10,20,110],[1,2,1])):
        others=sum(q)-q[i]
        opt=minimize_scalar(lambda x: -((100-2*(others+x))*x-c*x-d*x*x/2),bounds=(0,50),method="bounded")
        assert opt.x==pytest.approx(q[i],abs=1e-4)


def test_game_mixed_and_ties():
    v=solve("normal_form_game",row_payoffs=[[1,-1],[-1,1]],column_payoffs=[[-1,1],[1,-1]])
    assert not v["pure_nash"]
    assert len(v["equilibrium_sets"])==1
    assert v["equilibrium_sets"][0]["representative"]==pytest.approx([.5,.5])
    v=solve("normal_form_game",row_payoffs=[[0,0],[0,0]],column_payoffs=[[0,0],[0,0]])
    assert len(v["pure_nash"])==4
    assert any(x["continuum"] for x in v["equilibrium_sets"])


def test_sweep_regime_switch():
    p=Project(model_id="linear_market",parameters={"demand_intercept":100,"demand_slope":2,"supply_intercept":20,"supply_slope":2,"tax":80})
    v=sensitivity(p,"tax","quantity",1)
    assert v["central"] is None
    assert v["backward"]==pytest.approx(-.25)
    assert v["forward"]==0
