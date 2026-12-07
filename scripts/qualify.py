"""Native clean-wheel qualification; no network during wheel installation or model runs."""
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import venv

root=Path(__file__).resolve().parents[1]
out=root/"qualification-artifacts"
out.mkdir(exist_ok=True)
env={**os.environ,"OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1",
     "AETHER_BROWSER_REQUIRED":"1","PIP_DISABLE_PIP_VERSION_CHECK":"1"}
commands=[]
def call(args, cwd=root, extra=None):
    cmd=[str(x) for x in args]
    print("QUALIFY",json.dumps(cmd),flush=True)
    subprocess.run(cmd,cwd=cwd,env={**env,**(extra or {})},check=True)
    commands.append(cmd)

with tempfile.TemporaryDirectory() as tmp:
    temp=Path(tmp); wheels=temp/"wheels"; wheels.mkdir()
    call([sys.executable,"-m","pip","wheel","--no-deps","--wheel-dir",wheels,root])
    wheel=next(wheels.glob("aethereconomics-*.whl"))
    call([sys.executable,"-m","pip","download","--only-binary=:all:","-c",root/"constraints.txt",
          "--dest",wheels,str(wheel)+"[test,browser]"])
    venv.EnvBuilder(with_pip=True).create(temp/"venv")
    py=temp/"venv"/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    offline={"PIP_NO_INDEX":"1","PYTHONPATH":""}
    call([py,"-m","pip","install","--no-index","--find-links",wheels,"-c",root/"constraints.txt",
          str(wheel)+"[test,browser]"],temp,offline)
    call([py,"-m","pip","check"],temp,offline)
    call([py,"-m","playwright","install",*(["--with-deps"] if sys.platform=="linux" else []),"chromium"],temp)
    # A Python socket guard rejects outbound IP connections during scientific tests.
    # Browser HTTP requests are separately intercepted in the browser fixture.
    guard=temp/"guard"; guard.mkdir()
    (guard/"sitecustomize.py").write_text("""
import socket, ipaddress
_original = socket.socket.connect
_original_ex = socket.socket.connect_ex
_original_dns = socket.getaddrinfo
def local(host):
    if host in ('localhost', None, ''): return True
    try: return ipaddress.ip_address(host).is_loopback
    except ValueError: return False
def connect(self, address):
    if self.family in (socket.AF_INET,socket.AF_INET6) and not local(address[0]):
        raise OSError('qualification: non-loopback network forbidden')
    return _original(self,address)
def connect_ex(self, address):
    if self.family in (socket.AF_INET,socket.AF_INET6) and not local(address[0]):
        raise OSError('qualification: non-loopback network forbidden')
    return _original_ex(self,address)
def dns(host,*args,**kwargs):
    if not local(host): raise OSError('qualification: external DNS forbidden')
    return _original_dns(host,*args,**kwargs)
socket.socket.connect=connect
socket.socket.connect_ex=connect_ex
socket.getaddrinfo=dns
""")
    guarded={**offline,"PYTHONPATH":str(guard),"AETHER_QUALIFICATION_ARTIFACTS":str(out)}
    call([py,"-c","import aethereconomics, pathlib, sys; p=pathlib.Path(aethereconomics.__file__).resolve(); assert pathlib.Path(sys.prefix).resolve() in p.parents, p; print(p)"],temp,guarded)
    call([py,"-m","pytest",root/"tests","-q","--junitxml",out/"tests.xml"],temp,guarded)
    call([py,"-m","aethereconomics.cli","doctor"],temp,guarded)
    call([py,"-m","aethereconomics.cli","run",root/"examples/diagnostic_sum.json","--output",out/"diagnostic.json"],temp,guarded)
    call([py,"-m","aethereconomics.cli","bundle",out/"diagnostic.json",out/"diagnostic.zip"],temp,guarded)
    call([py,"-m","aethereconomics.cli","replay",out/"diagnostic.zip"],temp,guarded)
    # Re-run the independent numerical and adversarial test modules.
    names=[p for p in (root/"tests").glob("test_*.py") if any(k in p.name for k in ("micro","macro","game","trade","econometric","measurement","forecast","adversarial","empirical","scientific_properties","acceptance_closure"))]
    assert names
    call([py,"-m","pytest",*names,"-q","--junitxml",out/"independent-rerun.xml"],temp,guarded)
    inventory=subprocess.check_output([py,"-m","pip","freeze"],cwd=temp,env={**env,**offline},text=True)
    (out/"installed-versions.txt").write_text(inventory,encoding="utf-8")
    call([py,root/"scripts/license_inventory.py",out/"license-inventory.json"],temp,guarded)
    (out/wheel.name).write_bytes(wheel.read_bytes())
    summary={"source_sha":os.getenv("GITHUB_SHA","local"),"platform":platform.platform(),
             "python":platform.python_version(),"machine":platform.machine(),
             "wheel":wheel.name,"wheel_sha256":hashlib.sha256(wheel.read_bytes()).hexdigest(),
             "commands":commands,"network_scope":"no-index wheel install; Python socket guard and browser request routing; not OS-level air gap",
             "artifacts":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file()}}
    (out/"qualification.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print("AETHER_QUALIFICATION="+json.dumps(summary,separators=(",",":")),flush=True)
