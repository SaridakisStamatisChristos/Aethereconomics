"""Bounded file import and optimistic atomic project revisions."""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import tempfile

from .contracts import MAX_JSON, ContractError, Project, Result, canonical, digest, parse_json


def contained(root: Path, relative: str) -> Path:
    root = root.resolve()
    target = (root / relative).resolve()
    if not target.is_relative_to(root) or target == root or Path(relative).is_absolute():
        raise ContractError("path escapes project root")
    return target


def read_bounded(path: Path, limit=MAX_JSON):
    with path.open("rb") as stream:
        data = stream.read(limit+1)
    if len(data) > limit:
        raise ContractError("file exceeds size limit")
    return data


def atomic_write(path: Path, data: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".pending-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
        if os.name == "posix":
            dfd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def migrate(raw):
    if not isinstance(raw, dict):
        raise ContractError("project must be an object")
    if raw.get("schema_version", 1) != 1:
        raise ContractError("unsupported schema version; no lossy migration")
    return raw


def load_project(path):
    return Project.model_validate(migrate(parse_json(read_bounded(Path(path)))))


def load_result(path):
    return Result.model_validate_json(canonical(parse_json(read_bounded(Path(path)))))


@contextmanager
def lock(path):
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise ContractError("revision lock held; inspect stale lock before recovery") from exc
    try:
        os.write(fd, str(os.getpid()).encode())
        yield
    finally:
        os.close(fd)
        path.unlink(missing_ok=True)


class ProjectStore:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, project: Project, expected: str | None = None):
        project = Project.model_validate(project)
        h = digest(project)
        with lock(contained(self.root, ".revision.lock")):
            head = contained(self.root, "HEAD")
            current = read_bounded(head, 100).decode() if head.exists() else None
            if current != expected:
                raise ContractError("optimistic revision conflict")
            revision = contained(self.root, f"revisions/{h}.json")
            if revision.exists() and digest(load_project(revision)) != h:
                raise ContractError("revision content tampered")
            if not revision.exists():
                atomic_write(revision, canonical(project))
            atomic_write(head, h.encode())
        return h

    def load(self, revision=None):
        h = revision if revision is not None else read_bounded(
            contained(self.root, "HEAD"), 100).decode()
        if len(h) != 64 or any(c not in "0123456789abcdef" for c in h):
            raise ContractError("invalid revision digest")
        value = load_project(contained(self.root, f"revisions/{h}.json"))
        if digest(value) != h:
            raise ContractError("project digest mismatch")
        return value

    def import_raw(self, relative):
        data = read_bounded(contained(self.root, relative))
        h = hashlib.sha256(data).hexdigest()
        target = contained(self.root, f"raw/{h}")
        if target.exists() and hashlib.sha256(read_bounded(target)).hexdigest() != h:
            raise ContractError("raw content digest mismatch")
        if not target.exists():
            atomic_write(target, data)
        return {"sha256": h, "bytes": len(data), "path": str(target.relative_to(self.root))}

    def save_result(self, result):
        data = canonical(result)
        h = hashlib.sha256(data).hexdigest()
        target = contained(self.root, f"runs/{h}.json")
        if target.exists() and read_bounded(target) != data:
            raise ContractError("run artifact tampered")
        if not target.exists():
            atomic_write(target, data)
        return h
