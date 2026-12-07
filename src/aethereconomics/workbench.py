"""Loopback-only local browser server; shared validated scientific engine."""
from __future__ import annotations

import hashlib
import base64
import binascii
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from pathlib import Path
import re
import secrets
import threading
import tempfile
from urllib.parse import urlsplit
from .contracts import MAX_JSON, ContractError, Project, canonical, digest, parse_json
from .data import import_csv, inspect
from .engine import model_catalog, validate, doctor
from .gallery import gallery
from .jobs import Jobs
from .project import ProjectStore, contained, atomic_write, read_bounded

PROJECT_ID=re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}\Z")
ASSETS={"/":("index.html","text/html; charset=utf-8"),
        "/app.js":("app.js","text/javascript; charset=utf-8"),
        "/style.css":("style.css","text/css; charset=utf-8")}


class LocalServer(ThreadingHTTPServer):
    daemon_threads=True
    allow_reuse_address=True
    def __init__(self,root,port=8765,workers=2):
        self.root=Path(root).resolve()
        self.root.mkdir(parents=True,exist_ok=True)
        self.token=secrets.token_urlsafe(32)
        self.request_slots=threading.BoundedSemaphore(16)
        self.export_slot=threading.BoundedSemaphore(1)
        super().__init__(("127.0.0.1",port),Handler)
        try:
            self.jobs=Jobs(self.root,workers=workers)
        except Exception:
            super().server_close()
            raise

    def process_request(self,request,client_address):
        if not self.request_slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request,client_address)
        except BaseException:
            self.request_slots.release()
            raise

    def process_request_thread(self,request,client_address):
        try:
            super().process_request_thread(request,client_address)
        finally:
            self.request_slots.release()

    def server_close(self):
        super().server_close()
        if hasattr(self,"jobs"):
            self.jobs.close()

    def project_store(self,id):
        if not PROJECT_ID.fullmatch(id):
            raise ContractError("invalid experiment name")
        return ProjectStore(contained(self.root,f"projects/{id}"))


class Handler(BaseHTTPRequestHandler):
    server_version="AetherEconomics"
    sys_version=""
    def setup(self):
        self.request.settimeout(15)
        super().setup()

    def log_message(self,format,*args):
        # Do not log request data or user filenames.
        pass

    def respond(self,status,data,mime="application/json; charset=utf-8",filename=None):
        if mime.startswith("application/json"):
            data=canonical(data)
        self.send_response(status)
        self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(len(data)))
        if filename:
            self.send_header("Content-Disposition",f'attachment; filename="{filename}"')
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
        self.send_header("X-Frame-Options","DENY")
        try:
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError,ConnectionResetError):
            # Browser navigated away or cancelled the transfer.
            return

    def authorized(self,mutation=False):
        port=self.server.server_port
        allowed={f"127.0.0.1:{port}",f"localhost:{port}"}
        if self.headers.get("Host") not in allowed:
            raise PermissionError("invalid loopback host")
        origin=self.headers.get("Origin")
        if origin is not None and origin not in {f"http://{h}" for h in allowed}:
            raise PermissionError("cross-origin request rejected")
        if self.headers.get("Sec-Fetch-Site")=="cross-site":
            raise PermissionError("cross-site request rejected")
        if mutation and not secrets.compare_digest(self.headers.get("X-Aether-Token",""),self.server.token):
            raise PermissionError("missing or invalid local session token")

    def read_body(self):
        if self.headers.get("Transfer-Encoding"):
            raise ContractError("chunked request bodies unsupported")
        if not self.headers.get("Content-Type","").startswith("application/json"):
            raise ContractError("JSON request required")
        try:
            size=int(self.headers.get("Content-Length",""))
        except ValueError as exc:
            raise ContractError("valid content length required") from exc
        if not 0<size<=MAX_JSON:
            raise ContractError("request size outside limit")
        data=self.rfile.read(size)
        if len(data)!=size:
            raise ContractError("incomplete request body")
        return parse_json(data)

    def do_GET(self):
        try:
            self.authorized()
            path=urlsplit(self.path).path
            if path in ASSETS:
                name,mime=ASSETS[path]
                return self.respond(200,files("aethereconomics").joinpath("static",name).read_bytes(),mime)
            if path=="/api/session":
                data={"token":self.server.token}
            elif path=="/api/models":
                data=model_catalog()
            elif path=="/api/examples":
                data=gallery()
            elif path=="/api/doctor":
                data=doctor()
            elif path=="/api/jobs":
                data=self.server.jobs.list()
            elif path.startswith("/api/jobs/"):
                data=self.server.jobs.get(path.removeprefix("/api/jobs/"))
            elif path=="/api/projects":
                root=contained(self.server.root,"projects")
                data=sorted(p.name for p in root.iterdir() if p.is_dir() and PROJECT_ID.fullmatch(p.name)
                            and (p/"HEAD").is_file()) if root.exists() else []
            elif path.startswith("/api/projects/"):
                store=self.server.project_store(path.removeprefix("/api/projects/"))
                p=store.load()
                data={"project":p.model_dump(mode="json"),"revision":digest(p)}
            elif path.startswith("/api/export/"):
                h=path.removeprefix("/api/export/")
                if not re.fullmatch(r"[a-f0-9]{64}",h):
                    raise ContractError("invalid run hash")
                raw=read_bounded(contained(self.server.root,f"runs/{h}.json"))
                if hashlib.sha256(raw).hexdigest()!=h:
                    raise ContractError("run artifact tampered")
                if not self.server.export_slot.acquire(blocking=False):
                    raise ContractError("another export is active")
                try:
                    from .bundles import create_bundle
                    from .exports import MAX_EXPORT
                    with tempfile.TemporaryDirectory() as temp:
                        target=Path(temp)/"research.zip"
                        create_bundle(parse_json(raw),target,self.server.root)
                        data=read_bounded(target,MAX_EXPORT)
                    return self.respond(200,data,"application/zip",f"{h}.zip")
                finally:
                    self.server.export_slot.release()
            elif path.startswith("/api/runs/"):
                h=path.removeprefix("/api/runs/")
                if not re.fullmatch(r"[a-f0-9]{64}",h):
                    raise ContractError("invalid run hash")
                raw=read_bounded(contained(self.server.root,f"runs/{h}.json"))
                if hashlib.sha256(raw).hexdigest()!=h:
                    raise ContractError("run artifact tampered")
                data=parse_json(raw)
            else:
                return self.respond(404,{"error":"unknown route"})
            return self.respond(200,data)
        except PermissionError as exc:
            return self.respond(403,{"error":str(exc)})
        except (ValueError,OSError) as exc:
            return self.respond(400,{"error":str(exc)})

    def do_POST(self):
        try:
            self.authorized(True)
            path=urlsplit(self.path).path
            data=self.read_body()
            if path=="/api/validate":
                p,m,_=validate(data)
                answer={"valid":True,"model":m.name,"sha256":digest(p)}
            elif path=="/api/dataset":
                if not isinstance(data,dict) or set(data) not in ({"csv","schema"},{"csv_base64","schema"}):
                    raise ContractError("CSV bytes or text and explicit schema required")
                if "csv_base64" in data:
                    if not isinstance(data["csv_base64"],str):
                        raise ContractError("base64 CSV must be a string")
                    try:
                        raw=base64.b64decode(data["csv_base64"],validate=True)
                    except (ValueError,binascii.Error) as exc:
                        raise ContractError("invalid base64 CSV") from exc
                else:
                    if not isinstance(data["csv"],str):
                        raise ContractError("CSV text must be a string")
                    raw=data["csv"].encode("utf-8")
                d=import_csv(raw,data["schema"])
                target=contained(self.server.root,f"raw/{d.raw_sha256}")
                if target.exists() and hashlib.sha256(read_bounded(target)).hexdigest()!=d.raw_sha256:
                    raise ContractError("raw file tampered")
                if not target.exists():
                    atomic_write(target,raw)
                answer={"dataset":d.model_dump(mode="json"),"preview":inspect(d)}
            elif path=="/api/run":
                answer={"id":self.server.jobs.submit(data)}
                return self.respond(202,answer)
            elif path.startswith("/api/jobs/") and path.endswith("/cancel"):
                id=path[len("/api/jobs/"):-len("/cancel")]
                answer=self.server.jobs.cancel(id)
            elif path.startswith("/api/projects/"):
                if not isinstance(data,dict) or set(data)!={"project","expected"}:
                    raise ContractError("project and expected revision required")
                p=Project.model_validate(data["project"])
                expected=data["expected"]
                if expected is not None and not isinstance(expected,str):
                    raise ContractError("invalid expected revision")
                store=self.server.project_store(path.removeprefix("/api/projects/"))
                answer={"revision":store.save(p,expected)}
            else:
                return self.respond(404,{"error":"unknown route"})
            return self.respond(200,answer)
        except PermissionError as exc:
            return self.respond(403,{"error":str(exc)})
        except (ValueError,OSError) as exc:
            return self.respond(400,{"error":str(exc)})


def serve(root=".aethereconomics",port=8765,workers=2):
    if not 0<=port<=65535:
        raise ValueError("invalid port")
    with LocalServer(root,port,workers) as server:
        print(f"AetherEconomics workbench: http://127.0.0.1:{server.server_port}",flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
