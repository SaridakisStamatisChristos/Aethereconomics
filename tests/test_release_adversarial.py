from fractions import Fraction
import pytest
from aethereconomics import Project, run, compare
from aethereconomics.contracts import ContractError, canonical


def test_snapshot_is_independent():
    p=Project(model_id="diagnostic_sum",parameters={"a":2,"b":3})
    r=run(p)
    p.parameters["a"]=8
    assert r.input.parameters["a"]==2
    r.input.parameters["a"]=9
    with pytest.raises(ValueError,match="digest"):
        canonical(r)


def test_huge_game_exact_certificate():
    p=Project(model_id="normal_form_game",parameters={
        "row_payoffs":[[1e308,-1e308],[-1e308,1e308]],
        "column_payoffs":[[-1e308,1e308],[1e308,-1e308]]})
    r=run(p)
    assert r.status=="ok",r.warnings
    assert len(r.values["equilibrium_sets"])==1
    eq=r.values["equilibrium_sets"][0]
    assert [Fraction(x) for x in eq["exact_representative"]]==[Fraction(1,2)]*2
    assert eq["unilateral_gain"]==0


def test_price_base_and_time_mismatch():
    p={"prices":[[2,4],[3,5]],"quantities":[[10,5],[8,6]],"labels":["a","b"]}
    a=run(Project(model_id="price_indices",parameters={**p,"base":0}))
    b=run(Project(model_id="price_indices",parameters={**p,"base":1}))
    assert a.status==b.status=="ok"
    with pytest.raises(ContractError,match="unit"):
        compare(a,b,"final_fisher")
    c=run(Project(model_id="price_indices",parameters={**p,"labels":["a","c"]}))
    with pytest.raises(ContractError,match="time axes"):
        compare(a,c,"final_fisher")


def test_deflator_base_must_match():
    r=run(Project(model_id="economic_series",parameters={
        "values":[100,120],"labels":["2020","2021"],"deflator":[80,90],
        "deflator_base_label":"2020"}))
    assert r.status=="invalid"


def test_bundle_plot_source():
    from aethereconomics.visualization import charts
    from aethereconomics.exports import chart_csv
    p=Project(model_id="weighted_inequality",parameters={"income":[1,2,3]})
    r=run(p)
    assert r.status=="ok"
    assert b"Observed" in chart_csv(charts(r)[0])
