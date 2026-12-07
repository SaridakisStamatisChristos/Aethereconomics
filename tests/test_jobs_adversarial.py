import threading
import time
import pytest
from aethereconomics.jobs import Jobs
from aethereconomics.gallery import gallery
from aethereconomics.contracts import canonical, ContractError
from aethereconomics.project import atomic_write

def wait(jobs,id):
    for _ in range(500):
        r=jobs.get(id)
        if r["status"] not in ("queued","running","cancelling"):
            return r
        time.sleep(.01)
    pytest.fail("job did not terminate")

def test_cancel_queue_and_sweep(tmp_path,monkeypatch):
    p=next(x["project"] for x in gallery() if x["id"]=="linear_market")
    jobs=Jobs(tmp_path,workers=1,capacity=2)
    original=jobs._one;entered=threading.Event();release=threading.Event()
    def blocked(project):
        entered.set()
        assert release.wait(5)
        return original(project)
    monkeypatch.setattr(jobs,"_one",blocked)
    try:
        a=jobs.submit({"kind":"sweep","project":p,"parameter":"tax","metric":"quantity","grid":[0,1,2]})
        assert entered.wait(5)
        b=jobs.submit({"kind":"run","project":p})
        with pytest.raises(ContractError):
            jobs.submit({"kind":"run","project":p})
        assert jobs.cancel(b)["status"]=="cancelled"
        assert jobs.cancel(a)["status"]=="cancelling"
        release.set()
        r=wait(jobs,a)
        assert r["status"]=="cancelled"
        assert len(r["output"]["cells"])==1
        assert (tmp_path/"runs"/(r["output"]["cells"][0]["sha256"]+".json")).exists()
    finally:
        release.set();jobs.close()

def test_recovery_marks_interruption(tmp_path):
    path=tmp_path/"jobs"/("a"*32+".json")
    atomic_write(path,canonical({"id":"a"*32,"kind":"run","status":"running"}))
    jobs=Jobs(tmp_path,workers=1)
    try:
        assert jobs.get("a"*32)["status"]=="interrupted"
    finally:
        jobs.close()

def test_exclusive_workbench_root(tmp_path):
    a=Jobs(tmp_path,workers=1)
    try:
        with pytest.raises(ContractError,match="already in use"):
            Jobs(tmp_path,workers=1)
    finally:
        a.close()
    b=Jobs(tmp_path,workers=1)
    b.close()
