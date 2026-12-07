"""Explicit index-number, time-series and weighted inequality conventions."""
from typing import Annotated, Literal
import math
import numpy as np
from pydantic import Field, model_validator
from .contracts import StrictModel, Number, Positive, Nonnegative, Unit, ScientificFailure
from .engine import register

INDEX=Unit(quantity="price index",basis="index",price_base="declared base",scale="index")
RATIO=Unit(quantity="ratio",scale="ratio")


class PriceIndices(StrictModel):
    prices: list[list[Positive]]=Field(min_length=1,max_length=2000)
    quantities: list[list[Nonnegative]]=Field(min_length=1,max_length=2000)
    labels: list[str]
    base: Annotated[int,Field(strict=True,ge=0)]=0

    @model_validator(mode="after")
    def shape(self):
        n=len(self.prices); k=len(self.prices[0])
        if not 1<=k<=500 or len(self.quantities)!=n or len(self.labels)!=n or len(set(self.labels))!=n or self.base>=n:
            raise ValueError("invalid index shape or base")
        if any(len(r)!=k for r in self.prices+self.quantities):
            raise ValueError("nonrectangular basket")
        return self


@register("price_indices","Fixed-base Laspeyres, Paasche and Fisher price indices",
          PriceIndices,"identity",{"final_laspeyres":INDEX,"final_paasche":INDEX,"final_fisher":INDEX},
          {"prices":[[2,4],[3,5]],"quantities":[[10,5],[8,6]],"labels":["base","next"],"base":0})
def price_indices(p,s):
    P=np.asarray(p.prices); Q=np.asarray(p.quantities); p0=P[p.base]; q0=Q[p.base]
    if np.sum(q0)==0:
        raise ScientificFailure("nonidentified","base basket has zero quantity")
    with np.errstate(over="raise",invalid="raise",divide="raise"):
        L=100*(P@q0)/(p0@q0)
        denominators=Q@p0
        nums=np.sum(P*Q,axis=1)
        Paa=[None if d<=0 else float(100*n/d) for n,d in zip(nums,denominators)]
        F=[None if b is None else math.sqrt(float(a)*b) for a,b in zip(L,Paa)]
    warnings=["Laspeyres is a fixed-base basket index (stylized CPI), not an official statistical CPI.",
              "Price/quantity observations must share product definitions, currency and period coverage."]
    if any(x is None for x in Paa):
        warnings.append("Paasche/Fisher undefined for zero current basket.")
    return ({"labels":p.labels,"base_label":p.labels[p.base],"laspeyres":L.tolist(),"paasche":Paa,"fisher":F,
             "final_laspeyres":float(L[-1]),"final_paasche":Paa[-1],"final_fisher":F[-1]},warnings)


class EconomicSeries(StrictModel):
    values: list[Number | None]=Field(min_length=1,max_length=50000)
    labels: list[str]
    deflator: list[Positive | None] | None=None
    index_base: Annotated[int,Field(strict=True,ge=0)] | None=None
    deflator_base_label: str | None=None

    @model_validator(mode="after")
    def shape(self):
        n=len(self.values)
        if len(self.labels)!=n or len(set(self.labels))!=n or (self.deflator is not None and len(self.deflator)!=n):
            raise ValueError("series lengths or labels differ")
        if self.index_base is not None and self.index_base>=n:
            raise ValueError("base index outside series")
        if (self.deflator is None)!=(self.deflator_base_label is None):
            raise ValueError("deflator base label must be explicit")
        return self


@register("economic_series","Growth, log differences, index rebasing and real-value conversion",
          EconomicSeries,"identity",{},{"values":[100,110,None,125,140],
          "labels":["2020","2021","2022","2023","2024"],"deflator":[100,105,110,115,120],
          "deflator_base_label":"2020","index_base":0})
def economic_series(p,s):
    if p.deflator is not None and p.deflator_base_label in p.labels:
        base=p.deflator[p.labels.index(p.deflator_base_label)]
        if base is None or not math.isclose(base,100,rel_tol=s.tolerance):
            raise ScientificFailure("invalid","deflator must equal 100 at its declared observed base")
    x=p.values
    growth=[None]; logdiff=[None]
    for a,b in zip(x,x[1:]):
        growth.append(None if a is None or b is None or a==0 else b/a-1)
        logdiff.append(None if a is None or b is None or min(a,b)<=0 else math.log(b)-math.log(a))
    rebased=None
    if p.index_base is not None:
        b=x[p.index_base]
        if b is None or b<=0:
            raise ScientificFailure("nonidentified","rebasing requires positive observed base")
        rebased=[None if v is None else 100*v/b for v in x]
    real=None if p.deflator is None else [None if v is None or d is None else 100*v/d for v,d in zip(x,p.deflator)]
    return ({"labels":p.labels,"values":x,"growth":growth,"log_difference":logdiff,
             "rebased":rebased,"real_values":real,"deflator":p.deflator,
             "deflator_base_label":p.deflator_base_label,
             "index_base_label":None if p.index_base is None else p.labels[p.index_base]},
            ["Growth is per adjacent supplied period; no annualization or automatic missing-value fill.",
             "Real values assume a compatible deflator normalized to 100 in its declared base."])


class Inequality(StrictModel):
    income: list[Nonnegative | None]=Field(min_length=1,max_length=100000)
    weights: list[Nonnegative | None] | None=None
    missing: Literal["reject","drop"]="reject"

    @model_validator(mode="after")
    def shape(self):
        if self.weights is not None and len(self.weights)!=len(self.income):
            raise ValueError("income and weights lengths differ")
        return self


@register("weighted_inequality","Weighted Lorenz curve and Gini under nonnegative-income convention",
          Inequality,"identity",{"gini":RATIO,"mean_income":Unit(quantity="income units")},
          {"income":[1,2,3,4],"weights":[1,1,1,1]})
def weighted_inequality(p,s):
    w=[1.]*len(p.income) if p.weights is None else p.weights
    pairs=[]; missing=0; zero=0
    for income,weight in zip(p.income,w):
        if income is None or weight is None:
            missing+=1
        elif weight==0:
            zero+=1
        else:
            pairs.append((income,weight))
    if missing and p.missing=="reject":
        raise ScientificFailure("invalid","missing income/weight; choose complete-case drop explicitly")
    if not pairs:
        raise ScientificFailure("nonidentified","positive total observation weight required")
    pairs.sort(key=lambda t:t[0])
    x,w=np.asarray(pairs,dtype=float).T
    # Normalize before multiplying to reduce overflow in weighted totals.
    w=w/np.max(w); w=w/w.sum()
    maxincome=float(np.max(x))
    warnings=["Population-weighted empirical Gini, nonnegative incomes; no small-sample bias correction."]
    if missing: warnings.append(f"Dropped {missing} missing observations.")
    if maxincome==0:
        return ({"gini":None,"mean_income":0.,"population_share":[0.,1.],"income_share":None,
                 "missing_count":missing,"zero_weight_count":zero},warnings+["Lorenz and Gini undefined at zero total income."])
    scaled=x/maxincome; weighted=scaled*w; total=float(weighted.sum())
    pop=np.r_[0.,np.cumsum(w)]; lorenz=np.r_[0.,np.cumsum(weighted)/total]
    pop[-1]=lorenz[-1]=1.
    gini=1-float(np.sum((lorenz[1:]+lorenz[:-1])*np.diff(pop)))
    return ({"gini":max(0.,min(1.,gini)),"mean_income":total*maxincome,
             "population_share":pop.tolist(),"income_share":lorenz.tolist(),
             "missing_count":missing,"zero_weight_count":zero},warnings)
