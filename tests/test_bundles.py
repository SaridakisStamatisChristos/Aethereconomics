import zipfile
import pytest
from aethereconomics import Project, run
from aethereconomics.bundles import create_bundle, replay_bundle, verify_bundle
from aethereconomics.animation import animate
from aethereconomics.contracts import ContractError


def test_bundle_replay_and_corruption(tmp_path):
    result=run(Project(model_id="diagnostic_sum",parameters={"a":2,"b":3}))
    path=tmp_path/"research.zip"
    create_bundle(result,path)
    assert replay_bundle(path)["semantic_match"]
    assert replay_bundle(path)["exact_artifact_match"]
    with zipfile.ZipFile(path,"a") as z:
        z.writestr("surprise.txt","bad")
    with pytest.raises(ContractError):
        verify_bundle(path)


def test_archive_traversal(tmp_path):
    path=tmp_path/"unsafe.zip"
    with zipfile.ZipFile(path,"w") as z:
        z.writestr("../escaped.txt","bad")
    with pytest.raises(ContractError):
        verify_bundle(path)


def test_optional_animation_unavailable(monkeypatch,tmp_path):
    monkeypatch.setattr("aethereconomics.animation.shutil.which",lambda _:None)
    result=run(Project(model_id="diagnostic_sum",parameters={"a":2,"b":3}))
    with pytest.raises(ContractError,match="unavailable"):
        animate(result,tmp_path/"x.mp4")


def test_raw_provenance_bundle(tmp_path):
    import hashlib
    from aethereconomics.data import import_csv
    from aethereconomics.contracts import DatasetBinding
    raw=b"x,y\n1,2\n2,5\n3,7\n4,8\n"
    spec={"columns":[{"source":"x","name":"x","kind":"number"},{"source":"y","name":"y","kind":"number"}]}
    dataset=import_csv(raw,spec)
    root=tmp_path/"raw"
    root.mkdir()
    (root/dataset.raw_sha256).write_bytes(raw)
    p=Project(model_id="linear_regression",parameters={},datasets={"d":dataset},
              bindings={"x":DatasetBinding(dataset="d",columns=["x"],orientation="rows"),
                        "y":DatasetBinding(dataset="d",columns=["y"])})
    r=run(p)
    assert r.status=="ok",r.warnings
    path=tmp_path/"evidence.zip"
    m=create_bundle(r,path,tmp_path)
    assert m["raw_provenance"]["d"]=="included"
    assert replay_bundle(path)["semantic_match"]
    with zipfile.ZipFile(path) as z:
        assert z.read("raw/"+hashlib.sha256(raw).hexdigest())==raw

def test_optional_animation_real(tmp_path):
    import shutil,subprocess
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg:pytest.skip("optional FFmpeg absent")
    encoders=subprocess.check_output([ffmpeg,"-hide_banner","-encoders"],text=True,stderr=subprocess.STDOUT,timeout=20)
    if "libx264" not in encoders:pytest.skip("optional libx264 absent")
    from aethereconomics.gallery import gallery
    p=next(e["project"] for e in gallery() if e["id"]=="solow")
    r=run(p)
    path=tmp_path/"trajectory.mp4"
    a=animate(r,path,fps=2,max_frames=3)
    assert a["frames"]==3 and b"ftyp" in path.read_bytes()[:32]
