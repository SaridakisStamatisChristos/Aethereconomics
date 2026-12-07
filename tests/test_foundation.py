import json
import subprocess
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError
from aethereconomics import Project, ProjectStore, Unit, run, compare, sweep
from aethereconomics.contracts import ContractError, digest, parse_json, canonical
from aethereconomics.project import contained, load_result
from aethereconomics.cli import main


def project(**kwargs):
    return Project(model_id="diagnostic_sum", parameters={"a": 2, "b": 3}, **kwargs)


def test_strict_contract():
    for value in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":1e999}'):
        with pytest.raises(ContractError):
            parse_json(value)
    with pytest.raises(ValidationError):
        Unit(basis="real", currency="EUR")
    with pytest.raises(ValidationError):
        Project(model_id="diagnostic_sum", parameters={}, unknown=1)
    for invalid in [True, "2", None]:
        result = run({"model_id":"diagnostic_sum","parameters":{"a":invalid,"b":3}})
        assert result.status == "invalid"
    with pytest.raises((ValueError, ValidationError)):
        Project(model_id="diagnostic_sum", parameters={"a": float("nan")})


def test_project_store(tmp_path):
    store = ProjectStore(tmp_path)
    p = project()
    h = store.save(p)
    assert store.load() == p
    with pytest.raises(ContractError):
        store.save(p)
    assert store.save(p, expected=h) == h
    with pytest.raises(ContractError):
        contained(tmp_path, "../escape")
    (tmp_path / "source.csv").write_bytes(b"a,b\n1,2\n")
    raw = store.import_raw("source.csv")
    assert (tmp_path / raw["path"]).read_bytes() == b"a,b\n1,2\n"
    (tmp_path / "revisions" / (h+".json")).write_bytes(b"{}")
    with pytest.raises(ValueError):
        store.load()


def test_interrupted_revision(tmp_path, monkeypatch):
    store = ProjectStore(tmp_path)
    p = project()
    h = store.save(p)
    import aethereconomics.project as mod
    original = mod.atomic_write
    def fail_head(path, data):
        if path.name == "HEAD":
            raise OSError("injected crash")
        original(path, data)
    monkeypatch.setattr(mod, "atomic_write", fail_head)
    with pytest.raises(OSError):
        store.save(project(title="new"), expected=h)
    assert store.load() == p


def test_replay_compare_and_failures(tmp_path):
    p = project()
    r = run(p)
    assert r.values == {"sum":5}
    assert canonical(r) == canonical(run(p))
    assert compare(r, r, "sum")["delta"] == 0
    cells = sweep(p, "a", [0, True, 4])
    assert [c["result"]["status"] for c in cells] == ["ok","invalid","ok"]
    store = ProjectStore(tmp_path)
    h = store.save_result(r)
    path = tmp_path / "runs" / (h+".json")
    assert load_result(path) == r
    bad = json.loads(path.read_text())
    bad["input"]["parameters"]["a"] = 9
    path.write_text(json.dumps(bad))
    with pytest.raises(ValueError):
        load_result(path)


def test_sdk_cli_parity(tmp_path, capsys):
    file = tmp_path / "p.json"
    file.write_bytes(canonical(project()))
    assert main(["run", str(file)]) == 0
    assert json.loads(capsys.readouterr().out) == json.loads(canonical(run(project())))
