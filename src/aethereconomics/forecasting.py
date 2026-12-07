"""Bounded causal-time forecasting and leakage-resistant origin evaluation."""
from __future__ import annotations
from typing import Annotated, Literal
import math
import numpy as np
from scipy.stats import norm
from pydantic import Field, model_validator
from .contracts import StrictModel, Number, ScientificFailure, Unit
from .engine import register

Method=Literal["naive","seasonal_naive","ar"]
Horizon=Annotated[int,Field(strict=True,ge=1,le=120)]
Lag=Annotated[int,Field(strict=True,ge=1,le=60)]


class Forecast(StrictModel):
    values: list[Number | None]=Field(min_length=3,max_length=20000)
    labels: list[str]=Field(default_factory=list)
    methods: list[Method]=Field(default_factory=lambda:["naive","seasonal_naive","ar"],min_length=1,max_length=3)
    season: Lag=4
    ar_lags: Lag=1
    horizon: Horizon=3
    min_train: Annotated[int,Field(strict=True,ge=3,le=20000)]=12
    origin_step: Horizon=1
    window: Literal["expanding","rolling"]="expanding"
    rolling_size: Annotated[int,Field(strict=True,ge=3,le=20000)]=24
    confidence: Annotated[Number,Field(gt=0,lt=1)]=.95

    @model_validator(mode="after")
    def shape(self):
        if self.labels and (len(self.labels)!=len(self.values) or len(set(self.labels))!=len(self.labels)):
            raise ValueError("forecast labels must be unique and aligned")
        if len(set(self.methods))!=len(self.methods):
            raise ValueError("duplicate forecast method")
        if self.min_train+self.horizon>len(self.values):
            raise ValueError("insufficient data for a complete held-out fold")
        if self.window=="rolling" and self.rolling_size<self.min_train:
            raise ValueError("rolling window shorter than initial training requirement")
        folds=1+(len(self.values)-self.horizon-self.min_train)//self.origin_step
        if folds*self.horizon*len(self.methods)>15000 or folds*len(self.values)*max(1,self.ar_lags)>100_000_000:
            raise ValueError("forecast evaluation workload exceeds bounded budget")
        return self


def forecast_one(train, method, horizon, season, ar_lags, confidence, tolerance):
    if method=="naive":
        if train[-1] is None:
            raise ScientificFailure("nonidentified","last training observation missing")
        return {"predictions":[train[-1]]*horizon,"lower":None,"upper":None}
    if method=="seasonal_naive":
        if len(train)<season or any(v is None for v in train[-season:]):
            raise ScientificFailure("nonidentified","incomplete final seasonal cycle")
        return {"predictions":[train[-season+i%season] for i in range(horizon)],"lower":None,"upper":None}
    if any(v is None for v in train):
        raise ScientificFailure("invalid","AR requires complete training sequence; no imputation")
    p=ar_lags; a=np.asarray(train,dtype=float)
    if len(a)-p<=p+1:
        raise ScientificFailure("nonidentified","insufficient AR residual degrees of freedom")
    X=np.column_stack([np.ones(len(a)-p),*[a[p-j:len(a)-j] for j in range(1,p+1)]])
    y=a[p:]
    beta,_,rank,sv=np.linalg.lstsq(X,y,rcond=None)
    if rank<len(beta):
        raise ScientificFailure("nonidentified","rank-deficient AR design")
    if sv[0]/sv[-1]>1/tolerance:
        raise ScientificFailure("numerical_failure","ill-conditioned AR design")
    errors=y-X@beta
    variance=float(errors@errors/(len(y)-len(beta)))
    companion=np.zeros((p,p)); companion[0,:]=beta[1:]
    if p>1: companion[1:,:-1]=np.eye(p-1)
    rho=float(np.abs(np.linalg.eigvals(companion)).max())
    series=list(train); predicted=[]; lower=[]; upper=[]
    psi=[1.]; variance_sum=0.
    z=float(norm.ppf((1+confidence)/2))
    for h in range(horizon):
        if h:
            psi.append(sum(float(beta[j])*psi[h-j] for j in range(1,min(p,h)+1)))
        variance_sum+=psi[h]**2
        pred=float(beta[0]+beta[1:]@np.array(series[-p:][::-1]))
        radius=z*math.sqrt(variance*variance_sum)
        if not all(math.isfinite(v) for v in (pred,radius)):
            raise ScientificFailure("numerical_failure","forecast overflow")
        predicted.append(pred); lower.append(pred-radius); upper.append(pred+radius)
        series.append(pred)
    return {"predictions":predicted,"lower":lower,"upper":upper,
            "coefficients":beta.tolist(),"innovation_variance":variance,"spectral_radius":rho,
            "interval_assumptions":"conditional Gaussian innovations, excludes parameter uncertainty"}


def safe_forecast(train,method,p,s):
    try:
        with np.errstate(over="raise",invalid="raise",divide="raise"):
            result=forecast_one(train,method,p.horizon,p.season,p.ar_lags,p.confidence,s.tolerance)
        return {"status":"ok",**result}
    except ScientificFailure as e:
        return {"status":e.status,"error":str(e),"predictions":None,"lower":None,"upper":None}
    except (FloatingPointError,OverflowError,np.linalg.LinAlgError) as e:
        return {"status":"numerical_failure","error":str(e),"predictions":None,"lower":None,"upper":None}


@register("forecast_evaluation","Naive, seasonal-naive and AR with common held-out origin evaluation",
          Forecast,"forecast",{},
          {"values":[10,12,11,13,12,15,14,16,15,18,16,19,18,20,19,22,21,24,23,25],
           "horizon":2,"min_train":10,"season":4,"ar_lags":1,"origin_step":2})
def forecast_evaluation(p,s):
    labels=p.labels or [str(i) for i in range(len(p.values))]
    folds=[]; errors={m:[] for m in p.methods}
    for origin in range(p.min_train,len(p.values)-p.horizon+1,p.origin_step):
        start=max(0,origin-p.rolling_size) if p.window=="rolling" else 0
        train=p.values[start:origin]
        actual=p.values[origin:origin+p.horizon]
        predictions={m:safe_forecast(train,m,p,s) for m in p.methods}
        common=[]
        for j,y in enumerate(actual):
            if y is not None and all(v["status"]=="ok" for v in predictions.values()):
                common.append(j)
                for m,r in predictions.items():
                    errors[m].append(r["predictions"][j]-y)
        folds.append({"origin":origin,"train_start":start,"train_stop_exclusive":origin,
                      "held_out_labels":labels[origin:origin+p.horizon],"actual":actual,
                      "models":predictions,"common_score_offsets":common})
    scores={}
    for m,e in errors.items():
        scores[m]={"n":len(e),"mae":float(np.mean(np.abs(e))) if e else None,
                   "rmse":float(np.linalg.norm(e)/math.sqrt(len(e))) if e else None}
    start=max(0,len(p.values)-p.rolling_size) if p.window=="rolling" else 0
    future={m:safe_forecast(p.values[start:],m,p,s) for m in p.methods}
    warnings=["Scores use common origin/held-out timestamp pairs across all requested methods; overlapping origins are not independent.",
              "AR intervals condition on fitted parameters and Gaussian innovations, not model-selection or parameter uncertainty.",
              "Labels are supplied order; regular observation spacing is assumed. Missing data are never forward filled."]
    if any(v["status"]!="ok" for f in folds for v in f["models"].values()):
        warnings.append("Failed folds retained; common scores exclude their unavailable predictions.")
    if any(v.get("spectral_radius",0)>=1 for f in folds for v in f["models"].values()):
        warnings.append("At least one AR fit is nonstationary; interpret extrapolation cautiously.")
    return ({"labels":labels,"observed":p.values,"folds":folds,"scores":scores,
             "future":future,"future_step":list(range(1,p.horizon+1)),
             "confidence":p.confidence},warnings)
