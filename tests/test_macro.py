import numpy as np
import pytest
from aethereconomics import Project, run
from aethereconomics.engine import model_catalog


def solve(name,**changes):
    p=next(x["example"] for x in model_catalog() if x["id"]==name).copy()
    p.update(changes)
    r=run(Project(model_id=name,parameters=p))
    assert r.status=="ok",r.warnings
    return r.values


def test_accounts():
    v=solve("national_accounts")
    assert v["nominal_gdp"]==1000
    assert v["statistical_discrepancy"]==10
    assert v["deflator"]==pytest.approx(100000/950)
    assert v["tfp_log_growth"]+v["capital_contribution"]+v["labor_contribution"]==pytest.approx(v["output_log_growth"])


def test_leontief_independent_neumann_and_permutation():
    v=solve("leontief")
    A=np.array([[.2,.1],[.3,.2]])
    y=np.array([100,80]); x=y.astype(float); term=y.astype(float)
    for _ in range(100):
        term=A@term; x+=term
    assert v["output"]==pytest.approx(x)
    w=solve("leontief",coefficients=A[::-1,::-1].tolist(),final_demand=[80,100],shock=[0,10],sectors=["Services","Industry"])
    assert w["output"]==pytest.approx(x[::-1])
    r=run(Project(model_id="leontief",parameters={"coefficients":[[1]],"final_demand":[1],"shock":[0],"sectors":["X"]}))
    assert r.status=="infeasible"


def test_solow_transition_fixed_point_and_corner():
    v=solve("solow")
    k=v["steady_capital"]
    w=solve("solow",capital_initial=k)
    assert w["capital"]==pytest.approx([k]*101)
    assert v["capital"][1]==pytest.approx((.25+.95)/(1.01*1.02))
    assert solve("solow",capital_initial=0)["final_capital"]==0
    assert solve("solow",saving_rate=0)["steady_capital"]==0


def test_is_lm_and_dynamic():
    v=solve("is_lm")
    y,r=v["income"],v["interest_rate"]
    assert .2*y+10*r==pytest.approx(62)
    assert .5*y-20*r==pytest.approx(80)
    assert solve("is_lm",government=21)["income"]-y==pytest.approx(v["equilibrium_multiplier"])
    v=solve("linear_dynamics",matrix=[[2,0],[0,.5]],initial=[1,1],impulse=[1,0],periods=3)
    assert v["stability"]=="unstable"
    assert np.asarray(v["trajectory"])==pytest.approx(np.array([[1,1],[2,.5],[4,.25],[8,.125]]))
    assert v["impulse_response"][-1]==[8,0]


def test_trade_balances_and_tariff():
    v=solve("ricardian_trade")
    assert v["comparative_advantage_x"]=="A"
    for c in v["countries"]:
        assert c["trade_balance"]==pytest.approx(0,abs=1e-10)
        assert c["labor_used"]==pytest.approx(100)
    v=solve("small_open_tariff")
    assert v["imports"]==10
    assert v["tariff_revenue"]==100
    assert v["welfare_change"]==pytest.approx(-50)
    assert solve("small_open_tariff",tariff=50)["regime"]=="autarky"
    assert solve("small_open_tariff",world_price=80)["regime"]=="export"
