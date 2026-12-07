"""Explicit, bounded CSV import and immutable dataset transformations."""
from __future__ import annotations

import csv
from datetime import datetime
import hashlib
import io
import re
from typing import Literal
from pydantic import Field, model_validator
from .contracts import Dataset, TimeAxis, Unit, StrictModel, ContractError, digest, MAX_JSON

NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")
INTEGER = re.compile(r"[+-]?[0-9]+\Z")


class ColumnSpec(StrictModel):
    source: str
    name: str
    kind: Literal["number","integer","text","date"]
    unit: Unit | None = None
    date_format: Literal["%Y-%m-%d","%d/%m/%Y","%m/%d/%Y"] | None = None

    @model_validator(mode="after")
    def format_required(self):
        if (self.kind=="date") != (self.date_format is not None):
            raise ValueError("date format must be explicit exactly for date columns")
        if not self.name or not self.source:
            raise ValueError("empty column name")
        return self


class CSVSpec(StrictModel):
    columns: list[ColumnSpec] = Field(min_length=1,max_length=200)
    delimiter: Literal[",",";","\t"] = ","
    decimal: Literal[".",","] = "."
    missing_tokens: list[str] = Field(default_factory=lambda:[""],max_length=30)
    time_column: str | None = None
    frequency: Literal["none","day","month","quarter","year"] = "none"
    source: str = "user-imported CSV"
    license: str = "user-supplied; rights not inferred"

    @model_validator(mode="after")
    def mapping(self):
        sources=[c.source for c in self.columns]; names=[c.name for c in self.columns]
        if len(set(sources))!=len(sources) or len(set(names))!=len(names):
            raise ValueError("duplicate mapped column")
        if self.time_column is not None and not any(c.name==self.time_column and c.kind=="date" for c in self.columns):
            raise ValueError("time column must be mapped as date")
        if self.frequency!="none" and self.time_column is None:
            raise ValueError("frequency requires explicit time column")
        return self


def _parse_cell(token, column, spec):
    if token in spec.missing_tokens:
        return None
    if column.kind=="text":
        return token
    if column.kind=="date":
        date=datetime.strptime(token,column.date_format)
        if date.strftime(column.date_format)!=token:
            raise ValueError("date must match the declared format exactly")
        return date.date().isoformat()
    value=token.strip()
    if column.kind=="integer":
        if not INTEGER.fullmatch(value):
            raise ValueError("invalid integer")
        return int(value)
    if spec.decimal==",":
        if "." in value:
            raise ValueError("unexpected decimal dot")
        value=value.replace(",",".")
    if not NUMBER.fullmatch(value):
        raise ValueError("invalid number or undeclared thousands separator")
    import math
    v=float(value)
    if not math.isfinite(v):
        raise ValueError("nonfinite numeric value")
    return v


def import_csv(data: bytes, spec: CSVSpec | dict) -> Dataset:
    spec=CSVSpec.model_validate(spec)
    if len(data)>MAX_JSON:
        raise ContractError("CSV size limit exceeded")
    try:
        reader=csv.reader(io.StringIO(data.decode("utf-8-sig"),newline=""),
                          delimiter=spec.delimiter,strict=True)
        headers=next(reader,None)
        if not headers or len(headers)>200 or len(set(headers))!=len(headers) or any(not h for h in headers):
            raise ContractError("missing, empty or duplicate CSV headers")
        indices=[]
        for c in spec.columns:
            if c.source not in headers:
                raise ContractError(f"missing mapped source column {c.source}")
            indices.append(headers.index(c.source))
        columns={c.name:[] for c in spec.columns}
        for row_number,row in enumerate(reader,2):
            if row_number>100001 or row_number*len(columns)>450000:
                raise ContractError("CSV row/cell limit exceeded")
            if len(row)!=len(headers):
                raise ContractError(f"row {row_number}: nonrectangular CSV")
            for c,i in zip(spec.columns,indices):
                try:
                    columns[c.name].append(_parse_cell(row[i],c,spec))
                except (ValueError,OverflowError) as exc:
                    raise ContractError(f"row {row_number}, {c.name}: {exc}") from exc
    except (UnicodeError,csv.Error) as exc:
        raise ContractError(f"invalid UTF-8 CSV: {exc}") from exc
    labels=[]
    if spec.time_column:
        labels=columns[spec.time_column]
        if any(x is None for x in labels) or len(set(labels))!=len(labels):
            raise ContractError("single-series dates must be nonmissing and unique")
        if labels!=sorted(labels):
            raise ContractError("single-series dates must be in increasing order")
        # A declared frequency is a label, not a promise of regularity. Reject
        # multiple rows in a declared period; gaps are retained, never filled.
        dates=[datetime.fromisoformat(x) for x in labels]
        keys={"day":lambda x:(x.year,x.month,x.day),"month":lambda x:(x.year,x.month),
              "quarter":lambda x:(x.year,(x.month-1)//3),"year":lambda x:(x.year,)}
        if spec.frequency in keys:
            periods=[keys[spec.frequency](x) for x in dates]
            if len(set(periods))!=len(periods):
                raise ContractError("duplicate observation within declared frequency period")
    return Dataset(columns=columns,units={c.name:c.unit for c in spec.columns if c.unit},
                   time=TimeAxis(frequency=spec.frequency,labels=labels),
                   raw_sha256=hashlib.sha256(data).hexdigest(),
                   source=spec.source,license=spec.license,
                   transformations=["CSV schema SHA256 "+digest(spec)])


def inspect(dataset):
    d=Dataset.model_validate(dataset)
    n=len(next(iter(d.columns.values())))
    return {"rows":n,"columns":list(d.columns),
            "missing":{k:sum(v is None for v in values) for k,values in d.columns.items()},
            "preview":{k:v[:10] for k,v in d.columns.items()},
            "sha256":digest(d),"raw_sha256":d.raw_sha256,
            "frequency":d.time.frequency,"source":d.source,"license":d.license}


def select_columns(dataset, names):
    d=Dataset.model_validate(dataset)
    if not names or len(set(names))!=len(names) or set(names)-set(d.columns):
        raise ContractError("invalid column selection")
    return Dataset(columns={k:list(d.columns[k]) for k in names},
        units={k:d.units[k] for k in names if k in d.units},time=d.time,
        source=d.source,license=d.license,raw_sha256=d.raw_sha256,
        transformations=[*d.transformations,"select "+str(names)+" parent="+digest(d)])


def select_rows(dataset, indices):
    d=Dataset.model_validate(dataset)
    n=len(next(iter(d.columns.values())))
    if any(type(i) is not int or i<0 or i>=n for i in indices) or len(set(indices))!=len(indices):
        raise ContractError("invalid or duplicate row indices")
    if d.time.labels and indices!=sorted(indices):
        raise ContractError("time-series selection must retain chronological order")
    time=TimeAxis(frequency=d.time.frequency,labels=[d.time.labels[i] for i in indices] if d.time.labels else [])
    return Dataset(columns={k:[values[i] for i in indices] for k,values in d.columns.items()},
        units=d.units,time=time,source=d.source,license=d.license,raw_sha256=d.raw_sha256,
        transformations=[*d.transformations,"select_rows index_digest="+digest(indices)+" parent="+digest(d)])


def join(left,right,key,how="inner"):
    a=Dataset.model_validate(left); b=Dataset.model_validate(right)
    if how not in ("inner","left","outer") or key not in a.columns or key not in b.columns:
        raise ContractError("invalid join contract")
    if a.units.get(key)!=b.units.get(key):
        raise ContractError("join key units differ")
    overlap=(set(a.columns)&set(b.columns))-{key}
    if overlap:
        raise ContractError("ambiguous overlapping columns: "+str(sorted(overlap)))
    def index(values):
        out={}
        for i,k in enumerate(values):
            if k is None or type(k) not in (str,int,float):
                raise ContractError("join keys must be scalar, nonmissing and nonboolean")
            typed=(type(k).__name__,k)
            if typed in out:
                raise ContractError("join keys must be unique")
            out[typed]=i
        return out
    ai=index(a.columns[key]); bi=index(b.columns[key])
    keys=[k for k in ai if how!="inner" or k in bi]
    if how=="outer":
        keys.extend(k for k in bi if k not in ai)
    if len(keys)* (len(a.columns)+len(b.columns)-1)>450000:
        raise ContractError("joined dataset exceeds size limit")
    out={key:[k[1] for k in keys]}
    for d,lookup in ((a,ai),(b,bi)):
        for name,values in d.columns.items():
            if name!=key:
                out[name]=[values[lookup[k]] if k in lookup else None for k in keys]
    # Time axes are retained only for an unambiguous date-key join.
    time=TimeAxis()
    if a.time.labels or b.time.labels:
        dated=(not a.time.labels or a.time.labels==a.columns[key]) and (not b.time.labels or b.time.labels==b.columns[key])
        if not dated or (a.time.labels and b.time.labels and a.time.frequency!=b.time.frequency):
            raise ContractError("time-series joins require their common date key and frequency")
        order=sorted(range(len(keys)),key=lambda i:out[key][i])
        out={k:[v[i] for i in order] for k,v in out.items()}
        time=TimeAxis(frequency=a.time.frequency if a.time.labels else b.time.frequency,labels=out[key])
    return Dataset(columns=out,units={**a.units,**b.units},time=time,source="joined datasets",
        license="Respect both input licenses: "+a.license+"; "+b.license,
        transformations=[*a.transformations,*b.transformations,
                         "join "+how+" left="+digest(a)+" right="+digest(b)])
