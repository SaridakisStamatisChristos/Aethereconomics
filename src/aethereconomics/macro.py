"""Aggregate economic identities and dynamical models; no autonomous agents."""
from __future__ import annotations
from typing import Annotated
import math
import numpy as np
from pydantic import Field, model_validator
from .contracts import Number, Positive, Nonnegative, StrictModel, Unit, ScientificFailure
from .engine import register

Share=Annotated[Number,Field(ge=0,le=1)]
InteriorShare=Annotated[Number,Field(gt=0,lt=1)]
Horizon=Annotated[int,Field(strict=True,ge=1,le=2000)]
MONEY=Unit(quantity="currency units",basis="nominal",currency="model_currency",stock_flow="flow")
REAL=Unit(quantity="base-price currency units",basis="real",currency="model_currency",price_base="declared base",stock_flow="flow")
INDEX=Unit(quantity="GDP deflator",basis="index",price_base="declared base",scale="index")
RATIO=Unit(quantity="ratio",scale="ratio")
RATE=Unit(quantity="log growth",scale="ratio")
CAPITAL=Unit(quantity="capital per effective worker",stock_flow="stock")
OUTPUT=Unit(quantity="output per effective worker",stock_flow="flow")


class NationalAccounts(StrictModel):
    consumption: Nonnegative
    investment: Number
    government_purchases: Nonnegative
    exports: Nonnegative
    imports: Nonnegative
    transfers: Nonnegative=0
    income_gdp: Number | None=None
    real_gdp: Positive
    previous_real_gdp: Positive
    capital: Positive
    previous_capital: Positive
    labor: Positive
    previous_labor: Positive
    capital_share: Share


@register("national_accounts","Expenditure GDP, deflator, statistical discrepancy and growth accounting",
          NationalAccounts,"identity",{"nominal_gdp":MONEY,"real_gdp":REAL,"deflator":INDEX,
          "statistical_discrepancy":MONEY,"real_growth":RATIO,"tfp_log_growth":RATE},
          {"consumption":600,"investment":150,"government_purchases":200,"exports":100,"imports":50,
           "transfers":80,"income_gdp":990,"real_gdp":950,"previous_real_gdp":900,
           "capital":500,"previous_capital":480,"labor":100,"previous_labor":98,"capital_share":.35})
def national_accounts(p,s):
    nominal=p.consumption+p.investment+p.government_purchases+p.exports-p.imports
    if nominal<=0:
        raise ScientificFailure("unsupported","positive nominal GDP required for deflator")
    gy=math.log(p.real_gdp)-math.log(p.previous_real_gdp)
    gk=math.log(p.capital)-math.log(p.previous_capital)
    gl=math.log(p.labor)-math.log(p.previous_labor)
    a=p.capital_share
    discrepancy=None if p.income_gdp is None else nominal-p.income_gdp
    return ({"nominal_gdp":nominal,"real_gdp":p.real_gdp,"deflator":100*(nominal/p.real_gdp),
             "real_growth":p.real_gdp/p.previous_real_gdp-1,
             "output_log_growth":gy,"capital_contribution":a*gk,"labor_contribution":(1-a)*gl,
             "tfp_log_growth":gy-a*gk-(1-a)*gl,"net_exports":p.exports-p.imports,
             "statistical_discrepancy":discrepancy,"excluded_transfers":p.transfers,
             "components":[p.consumption,p.investment,p.government_purchases,p.exports,-p.imports]},
            ["Transfers excluded from production; TFP is a residual conditional on Cobb–Douglas growth accounting. Input periods and price basis must be consistent."])


class InputOutput(StrictModel):
    coefficients: list[list[Nonnegative]]=Field(min_length=1,max_length=150)
    final_demand: list[Nonnegative]=Field(min_length=1,max_length=150)
    shock: list[Number]=Field(min_length=1,max_length=150)
    sectors: list[str]=Field(min_length=1,max_length=150)

    @model_validator(mode="after")
    def shape(self):
        n=len(self.coefficients)
        if any(len(row)!=n for row in self.coefficients) or any(len(v)!=n for v in (self.final_demand,self.shock,self.sectors)):
            raise ValueError("input-output dimensions must agree")
        if len(set(self.sectors))!=n:
            raise ValueError("sector labels must be unique")
        return self


@register("leontief","Productive Leontief system with final-demand shock",
          InputOutput,"theory",{"total_output":MONEY,"total_shocked_output":MONEY,"spectral_radius":RATIO},
          {"coefficients":[[.2,.1],[.3,.2]],"final_demand":[100,80],"shock":[10,0],"sectors":["Industry","Services"]})
def leontief(p,s):
    A=np.asarray(p.coefficients); y=np.asarray(p.final_demand); dy=np.asarray(p.shock)
    if np.any(y+dy<0):
        raise ScientificFailure("infeasible","shocked final demand must be nonnegative")
    rho=float(np.abs(np.linalg.eigvals(A)).max())
    if rho>=1-s.tolerance:
        raise ScientificFailure("infeasible","nonproductive or numerically marginal coefficient matrix")
    M=np.eye(len(y))-A
    cond=float(np.linalg.cond(M))
    if not math.isfinite(cond) or cond>1/min(s.tolerance,1e-8):
        raise ScientificFailure("numerical_failure","ill-conditioned Leontief system")
    try:
        x=np.linalg.solve(M,y); delta=np.linalg.solve(M,dy); shocked=np.linalg.solve(M,y+dy)
    except np.linalg.LinAlgError as e:
        raise ScientificFailure("numerical_failure",str(e)) from e
    scale=max(1.,float(np.max(np.abs(y+dy))),float(np.max(y)))
    residual=float(max(np.max(np.abs(M@x-y)),np.max(np.abs(M@shocked-y-dy)),
                       np.max(np.abs(x+delta-shocked))))
    if residual>10*s.tolerance*max(scale,float(np.abs(shocked).max())) or min(x.min(),shocked.min())<-s.tolerance*scale:
        raise ScientificFailure("numerical_failure","solution residual or nonnegativity failed")
    return ({"output":x.tolist(),"shocked_output":shocked.tolist(),"output_change":delta.tolist(),
             "direct_shock":dy.tolist(),"indirect_shock":(delta-dy).tolist(),
             "intermediate_requirements":(A@x).tolist(),"total_output":float(x.sum()),
             "total_shocked_output":float(shocked.sum()),"spectral_radius":rho,"condition_number":cond,
             "residual_inf":residual,"sectors":p.sectors,"coefficient_matrix":A.tolist()},
            ["Fixed technical coefficients; gross output sums include intermediate production and are not GDP."])


class Solow(StrictModel):
    capital_initial: Nonnegative
    saving_rate: Share
    depreciation: Share
    population_growth: Nonnegative
    technology_growth: Nonnegative
    alpha: InteriorShare
    periods: Horizon=50


@register("solow","Discrete Solow growth per effective worker",
          Solow,"theory",{"steady_capital":CAPITAL,"steady_output":OUTPUT,"final_capital":CAPITAL},
          {"capital_initial":1,"saving_rate":.25,"depreciation":.05,
           "population_growth":.01,"technology_growth":.02,"alpha":.33,"periods":100})
def solow(p,s):
    factor=(1+p.population_growth)*(1+p.technology_growth)
    loss=factor-(1-p.depreciation)
    warnings=["Discrete timing: k[t+1]=(s*k[t]^alpha+(1-delta)*k[t])/((1+n)*(1+g)); zero capital is absorbing."]
    if loss==0:
        steady=None
        if p.saving_rate==0:
            warnings.append("Every capital level is a steady state; no unique positive steady state.")
        else:
            warnings.append("No finite positive steady state under zero dilution and depreciation.")
    elif p.saving_rate==0:
        steady=0.
    else:
        steady=(p.saving_rate/loss)**(1/(1-p.alpha))
    path=[p.capital_initial]
    for _ in range(p.periods):
        k=path[-1]
        nxt=(p.saving_rate*k**p.alpha+(1-p.depreciation)*k)/factor
        if not math.isfinite(nxt) or nxt<0:
            raise ScientificFailure("numerical_failure","invalid transition")
        path.append(nxt)
    output=[k**p.alpha for k in path]
    residual=None if steady is None else abs((p.saving_rate*steady**p.alpha+(1-p.depreciation)*steady)/factor-steady)
    return ({"period":list(range(len(path))),"capital":path,"output":output,
             "consumption":[(1-p.saving_rate)*y for y in output],
             "steady_capital":steady,"steady_output":None if steady is None else steady**p.alpha,
             "final_capital":path[-1],"steady_residual":residual,
             "capital_log_growth":[None if min(a,b)<=0 else math.log(b)-math.log(a) for a,b in zip(path,path[1:])],
             "output_log_growth":[None if min(a,b)<=0 else math.log(b)-math.log(a) for a,b in zip(output,output[1:])]},
            warnings)


class ISLM(StrictModel):
    autonomous_consumption: Nonnegative
    marginal_propensity: Annotated[Number,Field(ge=0,lt=1)]
    taxes: Nonnegative
    autonomous_investment: Nonnegative
    interest_sensitivity: Nonnegative
    government: Nonnegative
    money_income_sensitivity: Nonnegative
    money_interest_sensitivity: Nonnegative
    real_money: Nonnegative


@register("is_lm","Linear goods and money market equilibrium and spending multiplier",
          ISLM,"theory",{"income":MONEY,"interest_rate":RATIO,"fixed_rate_multiplier":RATIO,"equilibrium_multiplier":RATIO},
          {"autonomous_consumption":20,"marginal_propensity":.8,"taxes":10,
           "autonomous_investment":30,"interest_sensitivity":10,"government":20,
           "money_income_sensitivity":.5,"money_interest_sensitivity":20,"real_money":80})
def is_lm(p,s):
    c,b,k,h=p.marginal_propensity,p.interest_sensitivity,p.money_income_sensitivity,p.money_interest_sensitivity
    A=np.array([[1-c,b],[k,-h]])
    rhs=np.array([p.autonomous_consumption-c*p.taxes+p.autonomous_investment+p.government,p.real_money])
    rank=np.linalg.matrix_rank(A)
    if rank<2:
        if np.linalg.matrix_rank(np.column_stack([A,rhs]))>rank:
            raise ScientificFailure("infeasible","inconsistent IS-LM equations")
        raise ScientificFailure("nonunique","singular IS-LM system")
    cond=float(np.linalg.cond(A))
    if not math.isfinite(cond) or cond>1/s.tolerance:
        raise ScientificFailure("numerical_failure","ill-conditioned IS-LM system")
    y,r=np.linalg.solve(A,rhs)
    residual=float(np.max(np.abs(A@np.array([y,r])-rhs)))
    if y<0:
        raise ScientificFailure("infeasible","negative income in supported regime")
    multiplier=float(np.linalg.solve(A,[1,0])[0])
    x=np.linspace(0,max(float(y)*1.5,1.),101)
    is_curve=((rhs[0]-(1-c)*x)/b).tolist() if b>0 else []
    lm_curve=((k*x-p.real_money)/h).tolist() if h>0 else []
    return ({"income":float(y),"interest_rate":float(r),"fixed_rate_multiplier":1/(1-c),
             "equilibrium_multiplier":multiplier,"condition_number":cond,"residual_inf":residual,
             "income_axis":x.tolist(),"is_curve":is_curve,"lm_curve":lm_curve},
            ["Linear stylized aggregate demand with exogenous price level; not a structural policy forecast. Negative interest rates are algebraically permitted."])


class Dynamics(StrictModel):
    matrix: list[list[Number]]=Field(min_length=1,max_length=40)
    initial: list[Number]=Field(min_length=1,max_length=40)
    impulse: list[Number]=Field(min_length=1,max_length=40)
    periods: Horizon=30

    @model_validator(mode="after")
    def shape(self):
        n=len(self.matrix)
        if any(len(r)!=n for r in self.matrix) or len(self.initial)!=n or len(self.impulse)!=n:
            raise ValueError("linear dynamics dimensions differ")
        return self


@register("linear_dynamics","Discrete aggregate dynamics and one-time impulse response",
          Dynamics,"theory",{"spectral_radius":RATIO},
          {"matrix":[[.7,.1],[.2,.5]],"initial":[1,0],"impulse":[1,0],"periods":30})
def linear_dynamics(p,s):
    A=np.asarray(p.matrix); base=np.asarray(p.initial); response=np.asarray(p.impulse)
    eig=np.linalg.eigvals(A); rho=float(np.max(np.abs(eig)))
    stability="asymptotically_stable" if rho<1-s.tolerance else ("unstable" if rho>1+s.tolerance else "marginal_or_uncertain")
    trajectory=[base.tolist()]; irf=[response.tolist()]
    with np.errstate(over="raise",invalid="raise"):
        for _ in range(p.periods):
            base=A@base; response=A@response
            trajectory.append(base.tolist()); irf.append(response.tolist())
    return ({"period":list(range(p.periods+1)),"trajectory":trajectory,"impulse_response":irf,
             "eigenvalues":[[float(z.real),float(z.imag)] for z in eig],
             "spectral_radius":rho,"stability":stability},
            ["Impulse added to state at period zero; unit-circle eigenvalues need Jordan-structure analysis, not a stability verdict."])
