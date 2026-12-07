import json
import threading
import time
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import pytest
from aethereconomics import Project,run
from aethereconomics.contracts import canonical
from aethereconomics.gallery import gallery
from aethereconomics.engine import model_catalog
from aethereconomics.visualization import charts
from aethereconomics.jobs import Jobs
from aethereconomics.workbench import LocalServer


def test_gallery_numeric_chart_contract():
    entries=gallery()
    assert len(entries)>=18
    assert {m["id"] for m in model_catalog()}=={e["model_id"] for e in entries}
    for entry in entries:
        r=run(entry["project"])
        assert r.status=="ok",(entry["id"],r.warnings)
        c=charts(r)
        assert c
        canonical(c)
    r=run(next(e["project"] for e in entries if e["id"]=="economic_series"))
    assert charts(r)[0]["series"][0]["y"]==r.values["values"]
    assert charts(r)[0]["series"][0]["y"][2] is None


def wait(jobs,id):
    for _ in range(500):
        record=jobs.get(id)
        if record["status"] not in ("queued","running","cancelling"):
            return record
        time.sleep(.01)
    pytest.fail("job did not terminate")


def test_job_persistence_and_compare(tmp_path):
    p=gallery()[0]["project"]
    jobs=Jobs(tmp_path,workers=1)
    try:
        id=jobs.submit({"kind":"run","project":p})
        r=wait(jobs,id)
        assert r["status"]=="completed"
        assert r["output"]["result"]==run(p).model_dump(mode="json")
        a=jobs.submit({"kind":"compare","project":p,"alternative":p,"metric":"sum"})
        assert wait(jobs,a)["output"]["comparison"]["delta"]==0
    finally:
        jobs.close()
    recovered=Jobs(tmp_path,workers=1)
    try:
        assert recovered.get(id)==r
    finally:
        recovered.close()


def test_http_parity_and_revision(tmp_path):
    with LocalServer(tmp_path,0) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        base=f"http://127.0.0.1:{server.server_port}"
        def get(path):
            return json.loads(urlopen(base+path,timeout=10).read())
        token=get("/api/session")["token"]
        def post(path,value,auth=True):
            headers={"Content-Type":"application/json"}
            if auth: headers["X-Aether-Token"]=token
            return json.loads(urlopen(Request(base+path,data=canonical(value),headers=headers),timeout=10).read())
        p=gallery()[0]["project"]
        try:
            with pytest.raises(HTTPError) as e:
                post("/api/run",{"project":p},False)
            assert e.value.code==403
            saved=post("/api/projects/test",{"project":p,"expected":None})
            assert get("/api/projects/test")["revision"]==saved["revision"]
            with pytest.raises(HTTPError):
                post("/api/projects/test",{"project":p,"expected":None})
            id=post("/api/run",{"kind":"run","project":p})["id"]
            r=wait(server.jobs,id)
            assert get("/api/jobs/"+id)["output"]["result"]==run(p).model_dump(mode="json")
        finally:
            server.shutdown();thread.join()
