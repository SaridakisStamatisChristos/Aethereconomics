"""Repeatable CPU workloads; check semantic parity before measuring."""
import json
import platform
import tempfile
import time
import tracemalloc
from pathlib import Path
import numpy as np
from aethereconomics import Project, run, sweep, doctor
from aethereconomics.contracts import canonical, digest
from aethereconomics.exports import export_result, read_values_csv
from aethereconomics.gallery import gallery

G={e["id"]:e["project"] for e in gallery()}
def project(id, **changes):
    p=Project.model_validate(G[id])
    return Project.model_validate({**p.model_dump(), "parameters":{**p.parameters,**changes}})
def checked(p):
    r=run(p)
    assert r.status=="ok",r.warnings
    return r
rng=np.random.default_rng(42)
A=rng.uniform(0,.004,(80,80)); y=rng.uniform(50,150,80)
io=project("leontief",coefficients=A.tolist(),final_demand=y.tolist(),shock=[1.]*80,sectors=[str(i) for i in range(80)])
x=rng.normal(size=(5000,3)); yy=1+x@np.array([2.,-1.,.5])+rng.normal(size=5000)
reg=project("linear_regression",x=x.tolist(),y=yy.tolist(),feature_names=["x1","x2","x3"])
forecast=project("forecast_evaluation",values=(10+np.sin(np.arange(240)/6)+rng.normal(0,.1,240)).tolist(),min_train=60,origin_step=3)
market=project("linear_market")
grid=list(range(50))
def market_work():
    return sweep(market,"tax",grid)
def io_work():
    return checked(io)
def reg_work():
    return checked(reg)
def forecast_work():
    return checked(forecast)
result=checked(market)
def report_work():
    with tempfile.TemporaryDirectory() as td:
        target=Path(td)/"report"
        export_result(result,target)
        values,_=read_values_csv((target/"values.csv").read_bytes())
        return values

# Independent numerical checks before timing.
cells=market_work()
assert all(c["result"]["status"]=="ok" for c in cells)
assert np.allclose([c["result"]["values"]["quantity"] for c in cells],[(80-t)/4 for t in grid])
out=io_work()
assert np.allclose((np.eye(80)-A)@out.values["output"],y)
r=reg_work()
beta=np.linalg.lstsq(np.column_stack([np.ones(len(x)),x]),yy,rcond=None)[0]
assert np.allclose(r.values["coefficients"],beta)
f=forecast_work()
assert f.values["folds"]
assert report_work()==result.values
def measure(fn):
    expected=canonical(fn())
    assert canonical(fn())==expected
    timings=[]
    for _ in range(3):
        t=time.perf_counter(); actual=fn(); elapsed=time.perf_counter()-t
        assert canonical(actual)==expected
        timings.append(elapsed)
    tracemalloc.start()
    try:
        fn(); _,peak=tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    import hashlib
    return {"seconds":timings,"python_peak_bytes":peak,"semantic_sha256":hashlib.sha256(expected).hexdigest()}
report={"environment":doctor(),"machine":platform.machine(),"seed":42,"repeats":3,
        "memory_convention":"tracemalloc Python allocations; excludes some native BLAS allocations",
        "workloads":{name:measure(fn) for name,fn in [("sweep_50",market_work),("io_80",io_work),
                    ("ols_5000x3",reg_work),("forecast_240",forecast_work),("report_market",report_work)]}}
print("AETHER_BENCHMARK_JSON="+json.dumps(report,separators=(",",":")))
solow=checked(project("solow")); lorenz=checked(project("weighted_inequality"))
preview={"market":{k:result.values[k] for k in ["quantity","buyer_price","quantity_axis","demand_curve","supply_curve"]},
         "solow":{"period":solow.values["period"],"capital":solow.values["capital"]},
         "lorenz":{"population_share":lorenz.values["population_share"],"income_share":lorenz.values["income_share"]}}
print("AETHER_PREVIEW_JSON="+json.dumps(preview,separators=(",",":")))
Path("benchmark-results.json").write_text(json.dumps(report,indent=2)+"\n")
Path("preview-data.json").write_text(json.dumps(preview,indent=2)+"\n")
