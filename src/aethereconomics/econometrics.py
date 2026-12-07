"""Classical linear regression and explicitly conditional causal-design estimands."""
from __future__ import annotations
from typing import Annotated, Literal
import math
import numpy as np
from scipy.stats import t as student_t
import statsmodels.api as sm
from pydantic import Field, model_validator
from .contracts import StrictModel, Number, Positive, Unit, ScientificFailure
from .engine import register

Probability=Annotated[Number,Field(gt=0,lt=1)]
Binary=Annotated[int,Field(strict=True,ge=0,le=1)]
MaybeNumber=Number | None


class Regression(StrictModel):
    x: list[list[MaybeNumber]]=Field(min_length=1,max_length=50000)
    y: list[MaybeNumber]=Field(min_length=1,max_length=50000)
    weights: list[Positive | None] | None=None
    intercept: bool=True
    covariance: Literal["classical","HC3"]="HC3"
    confidence: Probability=.95
    missing: Literal["reject","drop"]="reject"
    feature_names: list[str]=Field(default_factory=list,max_length=50)

    @model_validator(mode="after")
    def shape(self):
        p=len(self.x[0])
        if not 1<=p<=50 or any(len(row)!=p for row in self.x):
            raise ValueError("regression design must be rectangular with 1..50 predictors")
        if len(self.x)!=len(self.y) or (self.weights is not None and len(self.weights)!=len(self.y)):
            raise ValueError("regression data lengths differ")
        if self.feature_names and (len(self.feature_names)!=p or len(set(self.feature_names))!=p):
            raise ValueError("invalid feature labels")
        if self.intercept and "intercept" in self.feature_names:
            raise ValueError("feature name collides with intercept")
        return self


@register("linear_regression","OLS/WLS with classical and HC3 covariance, influence and rank diagnostics",
          Regression,"association",{"r_squared":Unit(quantity="ratio",scale="ratio")},
          {"x":[[0],[1],[2],[3],[4],[5]],"y":[1,3,4,7,9,10],"covariance":"HC3","feature_names":["x"]})
def linear_regression(p,s):
    missing=[i for i,(row,y) in enumerate(zip(p.x,p.y))
             if y is None or any(v is None for v in row) or (p.weights is not None and p.weights[i] is None)]
    if missing and p.missing=="reject":
        raise ScientificFailure("invalid","missing observations; explicitly choose complete-case drop to proceed")
    drop=set(missing); keep=[i for i in range(len(p.y)) if i not in drop]
    names=p.feature_names or [f"x{i+1}" for i in range(len(p.x[0]))]
    if p.intercept:
        names=["intercept",*names]
    if len(keep)<=len(names):
        raise ScientificFailure("nonidentified","positive residual degrees of freedom required")
    X=np.asarray([p.x[i] for i in keep],dtype=float); y=np.asarray([p.y[i] for i in keep],dtype=float)
    if p.intercept:
        X=np.column_stack([np.ones(len(X)),X])
    w=np.ones(len(y)) if p.weights is None else np.asarray([p.weights[i] for i in keep],dtype=float)
    with np.errstate(over="raise",invalid="raise",divide="raise"):
        root=np.sqrt(w); Xw=X*root[:,None]; yw=y*root
        sv=np.linalg.svd(Xw,compute_uv=False)
        rank=int(np.sum(sv>np.finfo(float).eps*max(Xw.shape)*sv[0]))
        if rank<Xw.shape[1]:
            raise ScientificFailure("nonidentified","rank-deficient design")
        cond=float(sv[0]/sv[-1])
        if cond>1/s.tolerance:
            raise ScientificFailure("numerical_failure","ill-conditioned whitened design")
        fit=sm.OLS(y,X).fit() if p.weights is None else sm.WLS(y,X,weights=w).fit()
        beta=np.asarray(fit.params); fitted=X@beta; e=y-fitted; ew=e*root
        Q,R=np.linalg.qr(Xw,mode="reduced")
        leverage=np.sum(Q*Q,axis=1)
        if np.any(leverage>1+1e-10):
            raise ScientificFailure("numerical_failure","invalid leverage")
        leverage=np.clip(leverage,0,1)
        df=len(y)-len(beta)
        rss=float(ew@ew); variance=rss/df
        Rinv=np.linalg.solve(R,np.eye(len(beta)))
        bread=Rinv@Rinv.T
        classical=variance*bread
        warnings=["Regression measures association, not causation.",
                  "WLS weights are analytic inverse-variance weights, not survey/frequency weights."]
        hc3=None
        if np.any(1-leverage<=max(1e-12,s.tolerance)):
            warnings.append("HC3 undefined at unit leverage; covariance and intervals are not manufactured.")
        else:
            scaled=ew/(1-leverage)
            # Xw^+ diag(scaled^2) Xw^{+T}; stable QR implementation.
            influences=(Rinv@Q.T)*scaled
            hc3=influences@influences.T
        selected=classical if p.covariance=="classical" else hc3
        se=None if selected is None else np.sqrt(np.maximum(np.diag(selected),0.))
        crit=float(student_t.ppf((1+p.confidence)/2,df))
        intervals=None if se is None else np.column_stack([beta-crit*se,beta+crit*se]).tolist()
        mean=float(np.average(y,weights=w)) if p.intercept else 0.
        centered=(y-mean)*root; tss=float(centered@centered)
        r2=None if tss==0 else 1-rss/tss
        def align(values):
            out=[None]*len(p.y)
            for i,v in zip(keep,values):
                out[i]=None if v is None else float(v)
            return out
        standardized=[]; cooks=[]
        for error,h in zip(ew,leverage):
            if variance<=0 or 1-h<=max(1e-12,s.tolerance):
                standardized.append(None); cooks.append(None)
            else:
                z=error/math.sqrt(variance*(1-h))
                standardized.append(z); cooks.append(z*z*h/(len(beta)*(1-h)))
    if missing:
        warnings.append(f"Complete-case analysis dropped {len(missing)} observations; selection may bias estimates.")
    if not p.intercept:
        warnings.append("R-squared is uncentered because no intercept was fitted.")
    return ({"coefficient_names":names,"coefficients":beta.tolist(),"standard_errors":None if se is None else se.tolist(),
             "confidence_intervals":intervals,"confidence":p.confidence,
             "covariance_type":p.covariance,"classical_covariance":classical.tolist(),
             "hc3_covariance":None if hc3 is None else hc3.tolist(),
             "rank":rank,"condition_number":cond,"degrees_of_freedom":df,"weighted_rss":rss,
             "r_squared":r2,"residuals":align(e),"fitted":align(fitted),"leverage":align(leverage),
             "standardized_residuals":align(standardized),"cooks_distance":align(cooks),
             "observed":p.y,"kept_rows":keep,"dropped_rows":missing,"method":"OLS" if p.weights is None else "WLS"},
            warnings)


class DID(StrictModel):
    outcome: list[Number]=Field(min_length=4,max_length=50000)
    group: list[Binary]
    period: list[Binary]
    treatment: list[Binary] | None=None
    aggregation: Literal["repeated_cross_sections","cell_observations"]="repeated_cross_sections"

    @model_validator(mode="after")
    def shape(self):
        n=len(self.outcome)
        if len(self.group)!=n or len(self.period)!=n or (self.treatment is not None and len(self.treatment)!=n):
            raise ValueError("DiD input lengths differ")
        if self.treatment is not None and any(t!=g*k for t,g,k in zip(self.treatment,self.group,self.period)):
            raise ValueError("treatment assignment differs from group 1 in period 1")
        return self


@register("difference_in_differences","Two-group two-period difference-in-differences",
          DID,"causal_design",{"estimate":Unit(quantity="outcome units")},
          {"outcome":[10,12,15,20],"group":[0,0,1,1],"period":[0,1,0,1],"treatment":[0,0,0,1]})
def difference_in_differences(p,s):
    cells={(g,k):[] for g in (0,1) for k in (0,1)}
    for y,g,k in zip(p.outcome,p.group,p.period):
        cells[g,k].append(y)
    if any(not v for v in cells.values()):
        raise ScientificFailure("nonidentified","all four group/period cells are required")
    means={k:float(np.mean(v)) for k,v in cells.items()}
    control=means[0,1]-means[0,0]; treated=means[1,1]-means[1,0]
    return ({"estimate":treated-control,"control_change":control,"treated_change":treated,
             "cell_means":[[means[0,0],means[0,1]],[means[1,0],means[1,1]]],
             "cell_counts":[[len(cells[0,0]),len(cells[0,1])],[len(cells[1,0]),len(cells[1,1])]],
             "estimand":"ATT under stated identifying assumptions","aggregation":p.aggregation,
             "standard_error":None},
            ["Parallel trends, no anticipation, stable composition and no spillovers are assumptions, not tested by two periods.",
             "No standard error without a justified sampling/assignment structure."])


class RandomizedMeans(StrictModel):
    outcome: list[Number]=Field(min_length=2,max_length=50000)
    assignment: list[Binary]
    unit_ids: list[str]
    design: Literal["complete_randomization","unspecified"]="unspecified"

    @model_validator(mode="after")
    def shape(self):
        n=len(self.outcome)
        if len(self.assignment)!=n or len(self.unit_ids)!=n or len(set(self.unit_ids))!=n:
            raise ValueError("one observation and unique ID required per randomized unit")
        return self


@register("randomized_means","Difference in means with optional Neyman variance estimate",
          RandomizedMeans,"causal_design",{"estimate":Unit(quantity="outcome units")},
          {"outcome":[1,2,4,5],"assignment":[0,0,1,1],"unit_ids":["a","b","c","d"],"design":"complete_randomization"})
def randomized_means(p,s):
    y=np.asarray(p.outcome); a=np.asarray(p.assignment)
    control=y[a==0]; treated=y[a==1]
    if min(len(control),len(treated))==0:
        raise ScientificFailure("nonidentified","both assignment arms required")
    estimate=float(treated.mean()-control.mean())
    se=None
    warnings=["Difference in observed group means; causal interpretation requires valid random assignment, no interference and consistent measurement."]
    if p.design=="complete_randomization" and min(len(control),len(treated))>=2:
        se=math.sqrt(float(np.var(control,ddof=1)/len(control)+np.var(treated,ddof=1)/len(treated)))
        warnings.append("Neyman conservative variance estimate assumes complete randomization of independent units; no small-sample exact interval claimed.")
    else:
        warnings.append("Standard error not justified by the declared design or arm sample sizes.")
    return ({"estimate":estimate,"control_mean":float(control.mean()),"treated_mean":float(treated.mean()),
             "control_n":len(control),"treated_n":len(treated),"standard_error":se,
             "estimand":"sample average treatment effect under complete randomization",
             "declared_design":p.design},warnings)
