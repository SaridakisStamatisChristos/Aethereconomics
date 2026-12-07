"""Shared execution, registry, deterministic comparisons and sweeps."""
from __future__ import annotations

from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, version
from typing import Callable
import platform

from pydantic import ValidationError

from .contracts import (ContractError, Number, Project, Result, ScientificFailure,
                        Settings, Status, StrictModel, Unit, TimeAxis, canonical, digest)


@dataclass(frozen=True)
class Model:
    name: str
    description: str
    schema: type[StrictModel]
    function: Callable
    evidence_type: str
    units: dict[str, Unit]
    example: dict
    version: str = "1"


REGISTRY: dict[str, Model] = {}


def register(name, description, schema, evidence_type, units, example):
    def decorate(function):
        if name in REGISTRY:
            raise RuntimeError(f"duplicate model {name}")
        schema.model_validate(example)
        REGISTRY[name] = Model(name, description, schema, function,
                               evidence_type, units, example)
        return function
    return decorate


class Arithmetic(StrictModel):
    a: Number
    b: Number


@register("diagnostic_sum", "Arithmetic identity for execution diagnostics",
          Arithmetic, "diagnostic", {"sum": Unit()}, {"a": 2, "b": 3})
def diagnostic_sum(p, settings):
    return {"sum": p.a + p.b}, []


def load_models():
    from . import micro, games, macro, trade, econometrics, measurement, forecasting  # noqa: F401
    return REGISTRY


def dependencies():
    out = {"python": platform.python_version()}
    for name in ("numpy", "scipy", "pandas", "statsmodels", "pydantic",
                 "matplotlib", "aethereconomics"):
        try:
            out[name] = version(name)
        except PackageNotFoundError:
            out[name] = "not-installed"
    return out


def doctor():
    deps = dependencies()
    return {"dependencies": deps, "platform": platform.platform(),
            "target_python": platform.python_version_tuple()[:2] in
            [("3", "11"), ("3", "12")],
            "missing": [k for k, v in deps.items() if v == "not-installed"],
            "models": sorted(load_models())}


def model_catalog():
    return [{"id": m.name, "version": m.version, "description": m.description,
             "parameters": m.schema.model_json_schema(),
             "evidence_type": m.evidence_type,
             "units": {k: v.model_dump(mode="json") for k, v in m.units.items()},
             "example": m.example}
            for m in load_models().values()]


def validate(project):
    project = Project.model_validate(project)
    model = load_models().get(project.model_id)
    if model is None:
        raise ContractError(f"unknown model: {project.model_id}")
    for metric, unit in project.units.items():
        if metric not in model.units or model.units[metric] != unit:
            raise ContractError(f"incompatible or unknown unit for {metric}")
    parameters=dict(project.parameters)
    axes=[]
    for field,binding in project.bindings.items():
        if field in parameters:
            raise ContractError(f"dataset binding conflicts with literal parameter {field}")
        dataset=project.datasets.get(binding.dataset)
        if dataset is None or set(binding.columns)-set(dataset.columns):
            raise ContractError("dataset binding refers to missing dataset or column")
        values=[dataset.columns[k] for k in binding.columns]
        if dataset.time.labels:
            axes.append(dataset.time)
        if project.time.labels and dataset.time.labels and project.time!=dataset.time:
            raise ContractError("bound dataset time axis differs from experiment axis")
        parameters[field]=list(values[0]) if binding.orientation=="vector" else [list(row) for row in zip(*values)]
    if axes and any(axis!=axes[0] for axis in axes):
        raise ContractError("bound datasets have incompatible time axes")
    params=model.schema.model_validate(parameters)
    labels=getattr(params,"labels",None)
    declared=project.time if project.time.labels else axes[0] if axes else None
    if declared and labels is not None and list(labels)!=declared.labels:
        raise ContractError("model labels differ from declared time axis")
    return project, model, params


def run(project) -> Result:
    project = Project.model_validate_json(canonical(Project.model_validate(project)))
    model = load_models().get(project.model_id)
    if model is None:
        raise ContractError(f"unknown model: {project.model_id}")
    status, warnings, values = Status.OK, [], {}
    units=dict(model.units)
    axis=project.time
    try:
        _, _, params = validate(project)
        values, warnings = model.function(params, project.settings)
        canonical(values)
        if not axis.labels:
            axes=[project.datasets[b.dataset].time for b in project.bindings.values()
                  if project.datasets[b.dataset].time.labels]
            if axes:
                axis=axes[0]
            elif "labels" in values:
                axis=TimeAxis(labels=[str(x) for x in values["labels"]])
            elif "period" in values:
                axis=TimeAxis(labels=[str(x) for x in values["period"]])
        if model.name=="price_indices":
            units={k:u.model_copy(update={"price_base":values["base_label"]})
                   for k,u in units.items()}
    except ValidationError as exc:
        status, warnings = Status.INVALID, [str(exc)]
        values = {}
    except ScientificFailure as exc:
        status, warnings, values = Status(exc.status), [str(exc)], {}
    except (OverflowError, FloatingPointError, ContractError, ArithmeticError, RuntimeError) as exc:
        status, warnings, values = Status.NUMERICAL_FAILURE, [str(exc)], {}
    except ValueError as exc:
        status, warnings, values = Status.INVALID, [str(exc)], {}
    return Result(model_id=model.name, model_version=model.version,
                  input_sha256=digest(project), input=project,
                  parameter_domain=model.schema.model_json_schema(),
                  dependencies=dependencies(), status=status, warnings=warnings,
                  values=values, units=units, time=axis,
                  evidence_type=model.evidence_type)


def compare(baseline: Result, alternative: Result, metric: str):
    baseline.verify_digest(); alternative.verify_digest()
    if (baseline.model_id, baseline.model_version, baseline.evidence_type,
        baseline.time) != (alternative.model_id, alternative.model_version,
                            alternative.evidence_type, alternative.time):
        raise ContractError("comparison definitions or time axes differ")
    if metric not in baseline.units or baseline.units[metric] != alternative.units.get(metric):
        raise ContractError("comparison unit mismatch or unknown metric")
    a, b = baseline.values.get(metric), alternative.values.get(metric)
    valid = (baseline.status == alternative.status == Status.OK and
             type(a) in (float, int) and type(b) in (float, int))
    return {"metric": metric, "baseline": a, "alternative": b,
            "delta": b-a if valid else None,
            "statuses": [baseline.status.value, alternative.status.value]}


def sweep(project: Project, parameter: str, grid: list):
    if parameter not in project.parameters:
        raise ContractError("unknown sweep parameter")
    if not 1 <= len(grid) <= 1000:
        raise ContractError("sweep requires 1..1000 cells")
    out = []
    for value in grid:
        data = project.model_dump(mode="json")
        data["parameters"][parameter] = value
        out.append({"parameter_value": value, "result": run(data).model_dump(mode="json")})
    return out
