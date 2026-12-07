"""Shared execution, registry, deterministic comparisons and sweeps."""
from __future__ import annotations

from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, version
from typing import Callable
import platform
import shutil
import numpy as np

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
            "models": sorted(load_models()),"optional":{"ffmpeg":shutil.which("ffmpeg") is not None}}


def model_catalog():
    return [{"id": m.name, "version": m.version, "description": m.description,
             "parameters": m.schema.model_json_schema(),
             "evidence_type": m.evidence_type,
             "units": {k: v.model_dump(mode="json") for k, v in m.units.items()},
             "example": m.example}
            for m in load_models().values()]


def bound_unit(project, field):
    b=project.bindings.get(field)
    if b is None or b.orientation!="vector":
        return None
    d=project.datasets.get(b.dataset)
    return d.units.get(b.columns[0]) if d else None


def resolved_units(project,model,params):
    units=dict(model.units)
    if model.name=="price_indices":
        units={k:u.model_copy(update={"price_base":params.labels[params.base]}) for k,u in units.items()}
    for field,metric in (("income","mean_income"),("outcome","estimate")):
        u=bound_unit(project,field)
        if u is not None and metric in units:
            units[metric]=u
    # Declaring a concrete model currency/base is metadata, never a conversion.
    currencies=set(); bases=set()
    for metric,declared in project.units.items():
        expected=units.get(metric)
        if expected is None:
            raise ContractError(f"unknown unit for {metric}")
        changes={}
        if expected.currency=="model_currency":
            changes["currency"]=declared.currency
            currencies.add(declared.currency)
        if expected.price_base=="declared base":
            changes["price_base"]=declared.price_base
            bases.add(declared.price_base)
        if expected.frequency=="none" and project.time.frequency!="none":
            changes["frequency"]=project.time.frequency
        if expected.model_copy(update=changes)!=declared:
            raise ContractError(f"incompatible unit for {metric}")
    if len(currencies)>1 or len(bases)>1:
        raise ContractError("inconsistent currency or price base across model metrics")
    for key,u in units.items():
        changes={}
        if currencies and u.currency=="model_currency":
            changes["currency"]=next(iter(currencies))
        if bases and u.price_base=="declared base":
            changes["price_base"]=next(iter(bases))
        if u.frequency=="none" and project.time.frequency!="none":
            changes["frequency"]=project.time.frequency
        units[key]=u.model_copy(update=changes)
    if model.name=="economic_series":
        value_unit=bound_unit(project,"values")
        deflator_unit=bound_unit(project,"deflator")
        if params.deflator is not None and value_unit is not None and value_unit.basis!="nominal":
            raise ContractError("deflation requires nominal monetary values when input units are declared")
        if deflator_unit is not None and (deflator_unit.basis!="index" or
                                         deflator_unit.price_base!=params.deflator_base_label):
            raise ContractError("deflator unit/base differs from declared normalization")
        if value_unit is not None:
            units["values"]=value_unit
            if params.deflator is not None:
                units["real_values"]=value_unit.model_copy(update={"basis":"real","price_base":params.deflator_base_label})
    return units


def regular_time(axis):
    if axis is None or axis.frequency=="none" or not axis.labels:
        return
    import pandas as pd
    freq={"day":"D","month":"M","quarter":"Q","year":"Y"}[axis.frequency]
    try:
        index=pd.PeriodIndex(axis.labels,freq=freq)
    except (ValueError,TypeError) as exc:
        raise ContractError("time labels do not parse at declared frequency") from exc
    ordinals=index.asi8
    if len(ordinals)>1 and not np.all(np.diff(ordinals)==1):
        raise ContractError("irregular declared time axis; supply explicit missing periods")


def validate(project):
    project = Project.model_validate(project)
    model = load_models().get(project.model_id)
    if model is None:
        raise ContractError(f"unknown model: {project.model_id}")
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
    declared=project.time if project.time.labels else axes[0] if axes else None
    if declared and "labels" in model.schema.model_fields and not parameters.get("labels"):
        parameters["labels"]=list(declared.labels)
    params=model.schema.model_validate(parameters)
    labels=getattr(params,"labels",None)
    if declared and labels is not None and list(labels)!=declared.labels:
        raise ContractError("model labels differ from declared time axis")
    if model.name in ("forecast_evaluation","economic_series"):
        regular_time(declared)
    if model.name=="price_indices":
        for field in ("prices","quantities"):
            b=project.bindings.get(field)
            if b and b.orientation=="rows":
                d=project.datasets[b.dataset]
                declared_units=[d.units.get(c) for c in b.columns]
                monetary=[u for u in declared_units if u is not None and u.currency]
                if monetary and len({(u.currency,u.basis,u.scale,u.price_base) for u in monetary})!=1:
                    raise ContractError("inconsistent basket currency, basis or scale")
    resolved_units(project,model,params)
    return project, model, params


def run(project) -> Result:
    project = Project.model_validate_json(canonical(Project.model_validate(project)))
    model = load_models().get(project.model_id)
    if model is None:
        raise ContractError(f"unknown model: {project.model_id}")
    status, warnings, values = Status.OK, [], {}
    units=dict(model.units)
    axis=project.time
    executing=False
    try:
        _, _, params = validate(project)
        units=resolved_units(project,model,params)
        executing=True
        with np.errstate(over="raise",invalid="raise",divide="raise"):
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
    except ValidationError as exc:
        status, warnings = Status.INVALID, [str(exc)]
        values = {}
    except ScientificFailure as exc:
        status, warnings, values = Status(exc.status), [str(exc)], {}
    except ContractError as exc:
        status, warnings, values = (Status.NUMERICAL_FAILURE if executing else Status.INVALID), [str(exc)], {}
    except (OverflowError, FloatingPointError, ArithmeticError, RuntimeError) as exc:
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
    if baseline.status==alternative.status==Status.OK and baseline.model_id=="linear_regression" and metric=="r_squared":
        _,_,a_params=validate(baseline.input)
        _,_,b_params=validate(alternative.input)
        if (a_params.y,a_params.weights,a_params.intercept,baseline.values.get("kept_rows")) != (
                b_params.y,b_params.weights,b_params.intercept,alternative.values.get("kept_rows")):
            raise ContractError("R-squared comparison requires the same outcome, weights, intercept convention and sample")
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
