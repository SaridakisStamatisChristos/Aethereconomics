"""Strict JSON-facing scientific contracts. No expression evaluation."""
from __future__ import annotations

import hashlib
import json
import math
from enum import StrEnum
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

MAX_JSON = 16 * 1024 * 1024
MAX_DEPTH = 64
MAX_NODES = 500_000
Number = Annotated[float, Field(strict=True, allow_inf_nan=False)]
Nonnegative = Annotated[Number, Field(ge=0)]
Positive = Annotated[Number, Field(gt=0)]
Count = Annotated[int, Field(strict=True, ge=1, le=10000)]


class ContractError(ValueError):
    pass


class ScientificFailure(ValueError):
    def __init__(self, status: str, message: str):
        super().__init__(message)
        self.status = status


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ContractError(f"duplicate JSON key: {key}")
        out[key] = value
    return out


def _reject_constant(value):
    raise ContractError(f"nonfinite constant: {value}")


def check_json(value):
    stack = [(value, 0)]
    count = 0
    while stack:
        item, depth = stack.pop()
        count += 1
        if depth > MAX_DEPTH or count > MAX_NODES:
            raise ContractError("JSON structural limit exceeded")
        if isinstance(item, dict):
            if any(not isinstance(k, str) for k in item):
                raise ContractError("object keys must be strings")
            stack.extend((v, depth + 1) for v in item.values())
        elif isinstance(item, (list, tuple)):
            stack.extend((v, depth + 1) for v in item)
        elif isinstance(item, float):
            if not math.isfinite(item):
                raise ContractError("nonfinite numeric value")
        elif isinstance(item, int) and not isinstance(item, bool):
            if item.bit_length() > 1024:
                raise ContractError("integer magnitude exceeds limit")
        elif item is not None and not isinstance(item, (str, bool)):
            raise ContractError(f"not a JSON value: {type(item).__name__}")


def parse_json(data: bytes | str):
    if isinstance(data, str):
        data = data.encode("utf-8")
    if len(data) > MAX_JSON:
        raise ContractError("JSON size limit exceeded")
    try:
        value = json.loads(data.decode("utf-8"), object_pairs_hook=_pairs,
                           parse_constant=_reject_constant)
        check_json(value)
    except (UnicodeError, RecursionError, OverflowError) as exc:
        raise ContractError("invalid or excessively nested JSON") from exc
    return value


def canonical(value) -> bytes:
    if isinstance(value, Result):
        value.verify_digest()
    if isinstance(value, BaseModel):
        value = value.model_dump(mode="json")
    check_json(value)
    data = json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")
    if len(data) > MAX_JSON:
        raise ContractError("canonical result exceeds size limit")
    return data


def digest(value) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True,
                              allow_inf_nan=False)


class Unit(StrictModel):
    quantity: Annotated[str, Field(min_length=1, max_length=80)] = "dimensionless"
    basis: Literal["not_applicable", "nominal", "real", "index"] = "not_applicable"
    currency: str | None = None
    price_base: str | None = None
    stock_flow: Literal["stock", "flow", "not_applicable"] = "not_applicable"
    scale: Literal["level", "ratio", "percent", "index"] = "level"
    frequency: Literal["none", "day", "month", "quarter", "year"] = "none"
    annualized: bool = False

    @model_validator(mode="after")
    def consistent(self):
        if self.basis in ("real", "index") and not self.price_base:
            raise ValueError("real/index units require a price base")
        if self.basis in ("nominal", "real") and not self.currency:
            raise ValueError("monetary units require currency")
        if self.basis == "index" and self.scale != "index":
            raise ValueError("index basis requires index scale")
        if self.scale == "index" and self.basis != "index":
            raise ValueError("index scale requires index basis")
        if self.annualized and self.frequency == "none":
            raise ValueError("annualization requires a frequency")
        if self.stock_flow == "stock" and self.annualized:
            raise ValueError("stocks cannot be annualized")
        return self


class TimeAxis(StrictModel):
    frequency: Literal["none", "day", "month", "quarter", "year"] = "none"
    labels: list[str] = Field(default_factory=list, max_length=100000)

    @model_validator(mode="after")
    def unique(self):
        if len(set(self.labels)) != len(self.labels):
            raise ValueError("duplicate time labels")
        return self


class Dataset(StrictModel):
    columns: dict[str, list[Any]]
    units: dict[str, Unit] = Field(default_factory=dict)
    time: TimeAxis = Field(default_factory=TimeAxis)
    source: str = "synthetic"
    license: str = "user-supplied; rights not inferred"
    raw_sha256: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    transformations: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def shape(self):
        check_json(self.columns)
        lengths = {len(v) for v in self.columns.values()}
        if not self.columns or len(lengths) != 1:
            raise ValueError("dataset columns must be nonempty and rectangular")
        n = next(iter(lengths))
        if n > 100000 or len(self.columns) > 200:
            raise ValueError("dataset dimensions exceed limits")
        if set(self.units) - set(self.columns):
            raise ValueError("unit declared for nonexistent column")
        if self.time.labels and len(self.time.labels) != n:
            raise ValueError("time axis length differs from data")
        return self


class Settings(StrictModel):
    seed: Annotated[int, Field(strict=True, ge=0, le=2**32-1)] = 0
    tolerance: Annotated[Number, Field(gt=0, le=0.01)] = 1e-9
    max_iterations: Annotated[int, Field(strict=True, ge=1, le=100000)] = 10000


class DatasetBinding(StrictModel):
    dataset: str
    columns: list[str] = Field(min_length=1,max_length=50)
    orientation: Literal["vector","rows"] = "vector"

    @model_validator(mode="after")
    def shape(self):
        if len(set(self.columns))!=len(self.columns) or (self.orientation=="vector" and len(self.columns)!=1):
            raise ValueError("invalid dataset column binding")
        return self


class Project(StrictModel):
    schema_version: Literal[1] = 1
    model_id: Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]{0,79}$")]
    parameters: dict[str, Any]
    settings: Settings = Field(default_factory=Settings)
    units: dict[str, Unit] = Field(default_factory=dict)
    time: TimeAxis = Field(default_factory=TimeAxis)
    title: str = "Untitled experiment"
    datasets: dict[str, Dataset] = Field(default_factory=dict)
    bindings: dict[str, DatasetBinding] = Field(default_factory=dict)

    @model_validator(mode="after")
    def json_parameters(self):
        check_json(self.parameters)
        return self


class Status(StrEnum):
    OK = "ok"
    INVALID = "invalid"
    INFEASIBLE = "infeasible"
    NONIDENTIFIED = "nonidentified"
    NONUNIQUE = "nonunique"
    NONCONVERGENT = "nonconvergent"
    UNSUPPORTED = "unsupported"
    NUMERICAL_FAILURE = "numerical_failure"


class Result(StrictModel):
    schema_version: Literal[1] = 1
    model_id: str
    model_version: str
    input_sha256: str
    input: Project
    parameter_domain: dict[str, Any]
    dependencies: dict[str, str]
    status: Status
    warnings: list[str] = Field(default_factory=list)
    values: dict[str, Any] = Field(default_factory=dict)
    units: dict[str, Unit] = Field(default_factory=dict)
    time: TimeAxis = Field(default_factory=TimeAxis)
    evidence_type: Literal["identity", "theory", "association", "causal_design",
                           "forecast", "diagnostic"]

    @model_validator(mode="after")
    def verify_digest(self):
        if self.input_sha256 != digest(self.input):
            raise ValueError("result input digest mismatch")
        if self.model_id != self.input.model_id:
            raise ValueError("result model mismatch")
        check_json(self.values)
        return self
