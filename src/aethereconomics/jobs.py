"""Bounded local scientific execution with durable job and run records."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import re
import os
import threading
import time
import uuid
from pathlib import Path
from .contracts import Project, ContractError, canonical, parse_json, digest
from .engine import run, compare
from .project import ProjectStore, atomic_write, contained, read_bounded
from .visualization import charts, sweep_chart

ID=re.compile(r"[a-f0-9]{32}\Z")
ACTIVE={"queued","running","cancelling"}


class Jobs:
    def __init__(self,root,workers=2,capacity=8):
        if not 1<=workers<=4 or not workers<=capacity<=32:
            raise ValueError("invalid bounded job configuration")
        self.root=Path(root).resolve()
        self.store=ProjectStore(self.root)
        self._session=contained(self.root,".workbench.lock").open("a+b")
        try:
            if os.name=="nt":
                import msvcrt
                self._session.seek(0)
                if not self._session.read(1):
                    self._session.write(b"0");self._session.flush()
                self._session.seek(0)
                msvcrt.locking(self._session.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(self._session.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as exc:
            self._session.close()
            raise ContractError("workbench root already in use") from exc
        self.directory=contained(self.root,"jobs")
        self.directory.mkdir(exist_ok=True)
        self.lock=threading.RLock()
        self.capacity=capacity
        self.pool=ThreadPoolExecutor(max_workers=workers,thread_name_prefix="economics")
        self.futures={}
        self.events={}
        self.records={}
        for path in self.directory.glob("*.json"):
            if not ID.fullmatch(path.stem):
                continue
            try:
                record=parse_json(read_bounded(path))
                if record["id"]!=path.stem:
                    continue
                if record["status"] in ACTIVE:
                    record["status"]="interrupted"
                    record["message"]="Previous process stopped before completion; existing run artifacts retained."
                    atomic_write(path,canonical(record))
                self.records[path.stem]=record
            except (ValueError,OSError,KeyError,TypeError):
                # Do not destroy corrupt evidence; expose the issue on recovery.
                self.records[path.stem]={"id":path.stem,"status":"corrupt","message":"Unreadable job record retained."}

    def _save(self,record):
        atomic_write(contained(self.directory,record["id"]+".json"),canonical(record))
        self.records[record["id"]]=record

    def submit(self,request):
        if not isinstance(request,dict) or set(request)-{"kind","project","alternative","parameter","grid","metric"}:
            raise ContractError("invalid job request fields")
        kind=request.get("kind","run")
        if kind not in ("run","compare","sweep"):
            raise ContractError("unsupported job type")
        p=Project.model_validate(request.get("project"))
        request=deepcopy(request)
        request["project"]=p.model_dump(mode="json")
        if kind=="compare":
            request["alternative"]=Project.model_validate(request.get("alternative")).model_dump(mode="json")
            if request.get("metric") is not None and not isinstance(request["metric"],str):
                raise ContractError("comparison metric must be a string")
        if kind=="sweep":
            if request.get("parameter") not in p.parameters:
                raise ContractError("unknown or dataset-bound sweep parameter")
            if not isinstance(request.get("grid"),list) or not 1<=len(request["grid"])<=100:
                raise ContractError("interactive sweep requires 1..100 cells")
            if not isinstance(request.get("metric"),str):
                raise ContractError("sweep metric required")
        data=canonical(request)
        with self.lock:
            if sum(r["status"] in ACTIVE for r in self.records.values())>=self.capacity:
                raise ContractError("local execution queue full")
            id=uuid.uuid4().hex
            request_path=contained(self.root,f"requests/{id}.json")
            atomic_write(request_path,data)
            record={"id":id,"kind":kind,"status":"queued","submitted_at":time.time(),
                    "request_sha256":digest(request),"completed_cells":0}
            self._save(record)
            self.events[id]=threading.Event()
            self.futures[id]=self.pool.submit(self._execute,id,request,self.events[id])
        return id

    def _one(self,project):
        r=run(project)
        h=self.store.save_result(r)
        return {"sha256":h,"result":r.model_dump(mode="json"),"charts":charts(r)}

    def _execute(self,id,request,cancel):
        with self.lock:
            record=dict(self.records[id])
            record["status"]="running"
            self._save(record)
        output=None
        try:
            kind=record["kind"]
            if kind=="run":
                output=self._one(request["project"])
            elif kind=="compare":
                a=self._one(request["project"]); b=self._one(request["alternative"])
                from .contracts import Result
                r1=Result.model_validate_json(canonical(a["result"])); r2=Result.model_validate_json(canonical(b["result"]))
                metric=request.get("metric")
                delta=None; diagnostic=None
                if metric:
                    try:
                        delta=compare(r1,r2,metric)
                    except ContractError as exc:
                        diagnostic=str(exc)
                output={"baseline":a,"alternative":b,"comparison":delta,
                        "comparison_error":diagnostic,"note":"Separate evidence classes are displayed without implying equivalence."}
            else:
                cells=[]
                for value in request["grid"]:
                    if cancel.is_set():
                        break
                    project=deepcopy(request["project"])
                    project["parameters"][request["parameter"]]=value
                    item=self._one(project)
                    cells.append({"parameter_value":value,"sha256":item["sha256"],
                                  "result":item["result"]})
                    with self.lock:
                        record=dict(self.records[id]);record["completed_cells"]=len(cells)
                        self._save(record)
                    # Preserve each scientific run before checking cancellation.
                output={"cells":cells,"chart":sweep_chart(cells,request["parameter"],request["metric"]) if cells else None,
                        "requested_cells":len(request["grid"])}
            status="cancelled" if cancel.is_set() and kind=="sweep" and len(output["cells"])<len(request["grid"]) else "completed"
            # Store output independently; the record is a small atomic commit marker.
            data=canonical(output)
            atomic_write(contained(self.root,f"job_outputs/{id}.json"),data)
            with self.lock:
                record=dict(self.records[id]);record.update(status=status,output_sha256=digest(output),finished_at=time.time())
                self._save(record)
        except Exception as exc:
            with self.lock:
                record=dict(self.records[id]);record.update(status="failed",message=f"{type(exc).__name__}: {exc}",finished_at=time.time())
                self._save(record)
        finally:
            with self.lock:
                self.events.pop(id,None)
                self.futures.pop(id,None)

    def get(self,id,include_output=True):
        if not isinstance(id,str) or not ID.fullmatch(id):
            raise ContractError("invalid job ID")
        with self.lock:
            if id not in self.records:
                raise ContractError("job not found")
            record=dict(self.records[id])
        if include_output and record.get("output_sha256"):
            output=parse_json(read_bounded(contained(self.root,f"job_outputs/{id}.json")))
            if digest(output)!=record["output_sha256"]:
                raise ContractError("job output digest mismatch")
            record["output"]=output
        return record

    def list(self):
        with self.lock:
            return sorted((dict(v) for v in self.records.values()),key=lambda x:x.get("submitted_at",0),reverse=True)[:100]

    def cancel(self,id):
        with self.lock:
            record=self.get(id,False)
            if record["status"] not in ACTIVE:
                return record
            future=self.futures.get(id)
            if future is not None and future.cancel():
                record.update(status="cancelled",finished_at=time.time(),message="Cancelled before execution.")
                self._save(record); self.futures.pop(id,None);self.events.pop(id,None)
            elif record["kind"]=="sweep":
                self.events[id].set()
                record["status"]="cancelling"
                record["message"]="Cancellation requested at the next safe cell boundary."
                self._save(record)
            else:
                record["message"]="Running numerical kernel cannot be interrupted safely; completed result will be retained."
                self._save(record)
            return dict(record)

    def close(self):
        self.pool.shutdown(wait=True,cancel_futures=False)
        self._session.close()
