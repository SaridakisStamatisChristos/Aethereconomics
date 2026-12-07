"""Analytic microeconomics; explicit partial-equilibrium and ordinal assumptions."""
from __future__ import annotations
from typing import Annotated, Literal
import math
import numpy as np
from scipy.optimize import brentq
from pydantic import Field, model_validator
from .contracts import Number, Nonnegative, Positive, StrictModel, Unit, ScientificFailure
from .engine import register

Share = Annotated[Number, Field(ge=0, le=1)]
MONEY = Unit(quantity="currency units", basis="nominal", currency="model_currency")
PRICE = Unit(quantity="currency units per good", basis="nominal", currency="model_currency")
QTY = Unit(quantity="units of good")
RATIO = Unit(quantity="ratio", scale="ratio")


class Market(StrictModel):
    demand_intercept: Positive
    demand_slope: Positive
    supply_intercept: Nonnegative
    supply_slope: Positive
    tax: Number = 0
    control: Literal["none", "ceiling", "floor"] = "none"
    control_price: Nonnegative | None = None

    @model_validator(mode="after")
    def controls(self):
        if (self.control == "none") != (self.control_price is None):
            raise ValueError("specify price exactly when a control is selected")
        return self


@register("linear_market", "Linear inverse supply/demand, tax wedge and efficient rationing",
          Market, "theory", {"quantity": QTY, "buyer_price": PRICE, "seller_price": PRICE,
          "consumer_surplus": MONEY, "producer_surplus": MONEY,
          "government_revenue": MONEY, "total_surplus": MONEY, "deadweight_loss": MONEY},
          {"demand_intercept":100,"demand_slope":2,"supply_intercept":20,"supply_slope":2,"tax":10})
def linear_market(p, settings):
    a,b,c,d,t = p.demand_intercept,p.demand_slope,p.supply_intercept,p.supply_slope,p.tax
    denominator=math.fsum([b,d])
    net=math.fsum([a,-c,-t])
    q0 = max(0., (a-c)/denominator)
    q = max(0., net/denominator)
    if (a>c and q0==0) or (net>0 and q==0):
        raise ScientificFailure("numerical_failure","positive equilibrium quantity underflow")
    buyer = a-b*q if q > 0 else None
    seller = buyer-t if buyer is not None else None
    regime = "interior" if q > 0 else "no_trade"
    warnings = ["Welfare assumes efficient rationing, linear schedules, no externalities and lump-sum fiscal valuation."]
    if p.control != "none":
        cap = p.control_price
        # A control binds if it excludes the unconstrained price interval.
        if buyer is None:
            lower, upper = a, c+t
            binds = (p.control == "ceiling" and cap < lower) or (p.control == "floor" and cap > upper)
        else:
            binds = (p.control == "ceiling" and cap < buyer) or (p.control == "floor" and cap > buyer)
        if binds:
            buyer = cap
            seller = cap-t
            qd, qs = max(0.,(a-buyer)/b), max(0.,(seller-c)/d)
            q = min(qd,qs)
            regime = p.control if q > 0 else "no_trade_control"
    if q > 0 and min(buyer,seller) < 0:
        raise ScientificFailure("unsupported","positive trade at negative price outside supported regime")
    cs = (a-buyer)*q-b*q*q/2 if q else 0.
    ps = (seller-c)*q-d*q*q/2 if q else 0.
    rev = t*q
    total = cs+ps+rev
    efficient = (a-c)*q0-(b+d)*q0*q0/2
    dwl = efficient-total
    extent = max(q0,q,a/b)*1.05
    x = np.linspace(0, extent, 101)
    values = {"quantity":q, "buyer_price":buyer, "seller_price":seller,
              "consumer_surplus":cs, "producer_surplus":ps,
              "government_revenue":rev, "total_surplus":total, "deadweight_loss":dwl,
              "efficient_quantity":q0, "regime":regime,
              "uncontrolled_no_trade_buyer_interval":[a,c+t] if a<=c+t else None,
              "quantity_axis":x.tolist(), "demand_curve":(a-b*x).tolist(),
              "supply_curve":(c+d*x).tolist(), "taxed_supply_curve":(c+d*x+t).tolist()}
    return values, warnings


class Consumer(StrictModel):
    income: Positive
    price_x: Positive
    price_y: Positive
    alpha: Share
    new_price_x: Positive
    new_price_y: Positive


def demand(income, px, py, alpha):
    result=[alpha*income/px,(1-alpha)*income/py]
    if (alpha>0 and result[0]==0) or (alpha<1 and result[1]==0):
        raise ScientificFailure("numerical_failure","positive demand underflow")
    return result


def expenditure(income, px, py, nx, ny, alpha):
    log_e=math.log(income)+alpha*(math.log(nx)-math.log(px))+(1-alpha)*(math.log(ny)-math.log(py))
    value=math.exp(log_e)
    if value==0:
        raise ScientificFailure("numerical_failure","compensated expenditure underflow")
    return value


@register("cobb_douglas", "Two-good Cobb–Douglas demand and Hicks/Slutsky decomposition",
          Consumer, "theory", {"compensated_income":MONEY,"slutsky_income":MONEY},
          {"income":100,"price_x":2,"price_y":5,"alpha":0.4,"new_price_x":4,"new_price_y":5})
def cobb_douglas(p, settings):
    old = demand(p.income,p.price_x,p.price_y,p.alpha)
    new = demand(p.income,p.new_price_x,p.new_price_y,p.alpha)
    e = expenditure(p.income,p.price_x,p.price_y,p.new_price_x,p.new_price_y,p.alpha)
    hicks = demand(e,p.new_price_x,p.new_price_y,p.alpha)
    s = p.new_price_x*old[0]+p.new_price_y*old[1]
    slutsky = demand(s,p.new_price_x,p.new_price_y,p.alpha)
    def sub(a,b): return [x-y for x,y in zip(a,b)]
    a=p.alpha
    x = np.linspace(0, p.income/p.price_x,101)
    budget = (p.income-p.price_x*x)/p.price_y
    # Utility is ordinal; use isoquant through initial choice only in interior.
    iso_x = x[1:].tolist() if 0<a<1 else []
    iso_y = []
    if 0<a<1:
        log_u = a*math.log(old[0])+(1-a)*math.log(old[1])
        for v in iso_x:
            try:
                y=math.exp((log_u-a*math.log(v))/(1-a))
                iso_y.append(y if y>0 else None)
            except OverflowError:
                iso_y.append(None)
    return ({"initial_demand":old,"new_demand":new,"compensated_income":e,
            "hicks_demand":hicks,"slutsky_income":s,"slutsky_demand":slutsky,
            "total_change":sub(new,old),"hicks_substitution":sub(hicks,old),
            "hicks_income_effect":sub(new,hicks),
            "slutsky_substitution":sub(slutsky,old),"slutsky_income_effect":sub(new,slutsky),
            "marshallian_elasticities":[[-1.,0.],[0.,-1.]] if 0<a<1 else
                [[-1.,0.] if a>0 else [None,None],[0.,-1.] if a<1 else [None,None]],
            "income_elasticities":[1. if a>0 else None,1. if a<1 else None],
            "budget_x":x.tolist(),"budget_y":budget.tolist(),
            "isoquant_x":iso_x,"isoquant_y":iso_y},
            ["Ordinal preferences; elasticity undefined for identically zero demand."]+
            (["Some indifference-curve coordinates lie outside floating-point range; plotted gaps are retained."] if None in iso_y else []))


class Firm(StrictModel):
    mode: Literal["competitive","monopoly","cournot"]
    demand_intercept: Positive
    demand_slope: Positive
    competitive_price: Nonnegative = 0
    marginal_intercepts: list[Nonnegative] = Field(min_length=1,max_length=100)
    marginal_slopes: list[Positive] = Field(min_length=1,max_length=100)
    sunk_fixed_costs: list[Nonnegative] = Field(min_length=1,max_length=100)

    @model_validator(mode="after")
    def shape(self):
        if len({len(self.marginal_intercepts),len(self.marginal_slopes),len(self.sunk_fixed_costs)})!=1:
            raise ValueError("firm parameter lengths differ")
        if self.mode=="monopoly" and len(self.marginal_slopes)!=1:
            raise ValueError("monopoly requires one firm")
        return self


@register("firm_market", "Quadratic-cost competitive, monopoly or heterogeneous Cournot firms",
          Firm,"theory",{"total_quantity":QTY,"price":PRICE,"total_profit":MONEY},
          {"mode":"cournot","demand_intercept":100,"demand_slope":2,
           "marginal_intercepts":[10,20],"marginal_slopes":[1,2],"sunk_fixed_costs":[0,0]})
def firm_market(p, settings):
    a,b=p.demand_intercept,p.demand_slope
    c=np.array(p.marginal_intercepts); d=np.array(p.marginal_slopes); f=np.array(p.sunk_fixed_costs)
    if p.mode=="competitive":
        price=p.competitive_price
        q=np.maximum((price-c)/d,0.)
        gradient=price-c-d*q
    elif p.mode=="monopoly":
        q=np.maximum((a-c)/(2*b+d),0.)
        price=a-b*float(q.sum())
        gradient=a-c-(2*b+d)*q
    else:
        def supplied(total):
            return np.maximum((a-c-b*total)/(b+d),0.)
        upper=a/b
        total=brentq(lambda total: float(supplied(total).sum())-total,0.,upper,
                     xtol=min(settings.tolerance,1e-10),maxiter=settings.max_iterations)
        q=supplied(total)
        price=a-b*float(q.sum())
        gradient=price-c-(b+d)*q
    residual=np.where(q>0,np.abs(gradient),np.maximum(gradient,0.))
    scale=max(1.,a,abs(price),float(np.max(c)))
    if float(residual.max())>max(settings.tolerance,1e-9)*scale*10:
        raise ScientificFailure("nonconvergent","KKT residual exceeds tolerance")
    costs=f+c*q+d*q*q/2
    profits=price*q-costs
    x=np.linspace(0,max(float(q.max())*1.5,1.),101)
    return ({"quantity_by_firm":q.tolist(),"total_quantity":float(q.sum()),"price":price,
            "costs":costs.tolist(),"profits":profits.tolist(),"total_profit":float(profits.sum()),
            "marginal_cost":(c+d*q).tolist(),"kkt_residuals":residual.tolist(),
            "curve_quantity":x.tolist(),"first_firm_cost_curve":(f[0]+c[0]*x+d[0]*x*x/2).tolist(),
            "first_firm_mc_curve":(c[0]+d[0]*x).tolist()},
            ["Fixed costs are sunk; no discrete entry/exit. Competitive supply is price-taking, not market clearing."])
