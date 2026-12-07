"""Portable hash-checked research archives and deterministic semantic replay."""
import hashlib
import math
from pathlib import Path, PurePosixPath
import stat
import tempfile
import zipfile

from .contracts import canonical, parse_json, digest, Result, Project, ContractError
from .engine import run
from .exports import export_result, MAX_EXPORT, read_values_csv
from .project import atomic_write, contained, read_bounded


def sha(data):
    return hashlib.sha256(data).hexdigest()


def create_bundle(result, target, raw_root=None):
    result = Result.model_validate_json(canonical(result))
    target = Path(target)
    if target.exists():
        raise ContractError("bundle destination exists")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)/"report"
        export_result(result, root)
        members = {p.name: read_bounded(p, MAX_EXPORT) for p in root.iterdir()}
        members["project.json"] = canonical(result.input)
        raw_status = {}
        for name, dataset in result.input.datasets.items():
            h = dataset.raw_sha256
            if h is None:
                raw_status[name] = "not_declared"
            elif raw_root is not None and contained(Path(raw_root), f"raw/{h}").is_file():
                data = read_bounded(contained(Path(raw_root), f"raw/{h}"))
                if sha(data) != h:
                    raise ContractError("raw dataset hash mismatch")
                members[f"raw/{h}"] = data
                raw_status[name] = "included"
            else:
                raw_status[name] = "unavailable"
        manifest = {"schema_version": 1, "model": result.model_id, "model_version": result.model_version,
                    "input_sha256": result.input_sha256, "result_sha256": digest(result),
                    "dependencies": result.dependencies, "raw_provenance": raw_status,
                    "members": {k: {"sha256": sha(v), "bytes": len(v)} for k,v in sorted(members.items())}}
        members["manifest.json"] = canonical(manifest)
        if len(members) > 300 or sum(map(len, members.values())) > MAX_EXPORT:
            raise ContractError("archive limit exceeded")
        out = Path(tmp)/"bundle.zip"
        with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for name, data in sorted(members.items()):
                info = zipfile.ZipInfo(name, (1980,1,1,0,0,0))
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, data)
        if target.exists():
            raise ContractError("bundle destination exists")
        atomic_write(target, read_bounded(out, MAX_EXPORT))
    return manifest


def verify_bundle(path):
    if Path(path).stat().st_size > MAX_EXPORT:
        raise ContractError("archive size limit exceeded")
    try:
        with zipfile.ZipFile(path) as z:
            infos = z.infolist()
            if len(infos)>300 or sum(i.file_size for i in infos)>MAX_EXPORT:
                raise ContractError("archive expansion limit exceeded")
            members = {}
            for i in infos:
                p = PurePosixPath(i.filename)
                if (p.is_absolute() or ".." in p.parts or "\\" in i.filename or ":" in i.filename
                        or i.filename in members or i.is_dir()
                        or stat.S_ISLNK(i.external_attr >> 16)):
                    raise ContractError("unsafe or duplicate archive member")
                with z.open(i) as stream:
                    data = stream.read(i.file_size+1)
                if len(data) != i.file_size:
                    raise ContractError("archive member size mismatch")
                members[i.filename] = data
    except (zipfile.BadZipFile, RuntimeError) as exc:
        raise ContractError("invalid archive") from exc
    if "manifest.json" not in members:
        raise ContractError("missing manifest")
    manifest = parse_json(members.pop("manifest.json"))
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
        raise ContractError("invalid manifest")
    actual = {k: {"sha256": sha(v), "bytes": len(v)} for k,v in members.items()}
    if actual != manifest.get("members"):
        raise ContractError("archive integrity check failed")
    if not {"project.json", "result.json", "values.csv", "report.html"} <= members.keys():
        raise ContractError("incomplete archive")
    project = Project.model_validate(parse_json(members["project.json"]))
    result = Result.model_validate_json(canonical(parse_json(members["result.json"])))
    if (digest(project) != result.input_sha256 or digest(result) != manifest.get("result_sha256")
            or manifest.get("input_sha256") != result.input_sha256
            or manifest.get("model") != result.model_id
            or manifest.get("model_version") != result.model_version
            or manifest.get("dependencies") != result.dependencies):
        raise ContractError("manifest identity mismatch")
    values, units = read_values_csv(members["values.csv"])
    if canonical(values) != canonical(result.values):
        raise ContractError("CSV and result differ")
    for field, unit in units.items():
        if canonical(unit) != canonical(result.units.get(field)):
            raise ContractError("CSV and result units differ")
    expected = {}
    for name, dataset in project.datasets.items():
        h = dataset.raw_sha256
        if h is None:
            expected[name] = "not_declared"
        elif f"raw/{h}" in members:
            if sha(members[f"raw/{h}"]) != h:
                raise ContractError("raw provenance mismatch")
            expected[name] = "included"
        else:
            expected[name] = "unavailable"
    if expected != manifest.get("raw_provenance"):
        raise ContractError("raw provenance declaration mismatch")
    return manifest, project, result


def semantic_equal(a, b, tol):
    if type(a) is not type(b):
        return False
    if isinstance(a, float):
        return math.isclose(a,b,abs_tol=tol,rel_tol=tol)
    if isinstance(a, list):
        return len(a)==len(b) and all(semantic_equal(x,y,tol) for x,y in zip(a,b))
    if isinstance(a, dict):
        return a.keys()==b.keys() and all(semantic_equal(a[k],b[k],tol) for k in a)
    return a==b


def replay_bundle(path):
    manifest, project, expected = verify_bundle(path)
    actual = run(project)
    a = actual.model_dump(mode="json", exclude={"dependencies"})
    b = expected.model_dump(mode="json", exclude={"dependencies"})
    tol = min(project.settings.tolerance, 1e-8)
    return {"verified_archive": True, "semantic_match": semantic_equal(a,b,tol),
            "exact_artifact_match": digest(actual)==digest(expected),
            "dependency_match": actual.dependencies==expected.dependencies,
            "tolerance": tol, "input_sha256": actual.input_sha256,
            "original_result_sha256": manifest["result_sha256"],
            "replayed_result_sha256": digest(actual), "status": actual.status.value}
