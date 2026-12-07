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
