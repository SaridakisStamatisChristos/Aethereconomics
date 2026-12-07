"""Ricardian and small-open-economy partial-equilibrium trade experiments."""
from typing import Annotated
from pydantic import Field
from .contracts import StrictModel, Positive, Nonnegative, Number, Unit
from .engine import register

Share=Annotated[Number,Field(gt=0,lt=1)]
Q=Unit(quantity="units of good")
M=Unit(quantity="currency units",basis="nominal",currency="model_currency")


class Country(StrictModel):
    label: str
    labor: Positive
    labor_x: Positive
    labor_y: Positive
    expenditure_share_x: Share


class Ricardian(StrictModel):
    country_a: Country
    country_b: Country
    world_relative_price_x: Positive


@register("ricardian_trade","Two-good labor-productivity trade at a conditional world price",
          Ricardian,"theory",{"net_world_exports_x":Q,"net_world_exports_y":Q},
          {"country_a":{"label":"A","labor":100,"labor_x":1,"labor_y":2,"expenditure_share_x":.5},
           "country_b":{"label":"B","labor":100,"labor_x":4,"labor_y":2,"expenditure_share_x":.5},
           "world_relative_price_x":1})
def ricardian_trade(p,s):
    price=p.world_relative_price_x
    outcomes=[]
    for country in (p.country_a,p.country_b):
        L,ax,ay,a=country.labor,country.labor_x,country.labor_y,country.expenditure_share_x
        oc=ax/ay
        aut=[a*L/ax,(1-a)*L/ay]
        regime="specialize_x" if price>oc else ("specialize_y" if price<oc else "production_indifferent")
        if regime=="specialize_x":
            production=[L/ax,0.]
        elif regime=="specialize_y":
            production=[0.,L/ay]
        else:
            production=aut[:]
        income=price*production[0]+production[1]
        consumption=[a*income/price,(1-a)*income]
        net=[x-y for x,y in zip(production,consumption)]
        import math
        gain=a*(math.log(consumption[0])-math.log(aut[0]))+(1-a)*(math.log(consumption[1])-math.log(aut[1]))
        outcomes.append({"label":country.label,"opportunity_cost_x":oc,"autarky_relative_price":oc,
                         "autarky":aut,"production":production,"consumption":consumption,"net_exports":net,
                         "labor_used":ax*production[0]+ay*production[1],
                         "trade_balance":price*net[0]+net[1],"regime":regime,
                         "ordinal_log_utility_change":gain})
    x=sum(o["net_exports"][0] for o in outcomes); y=sum(o["net_exports"][1] for o in outcomes)
    balanced=abs(x)<=s.tolerance*max(1.,sum(abs(o["production"][0]) for o in outcomes)) and abs(y)<=s.tolerance*max(1.,sum(abs(o["production"][1]) for o in outcomes))
    costs=[o["opportunity_cost_x"] for o in outcomes]
    advantage="A" if costs[0]<costs[1] else ("B" if costs[1]<costs[0] else "neither")
    return ({"countries":outcomes,"comparative_advantage_x":advantage,"net_world_exports_x":x,
             "net_world_exports_y":y,"two_country_goods_balance":balanced},
            ["Exogenous world relative price; each country balances trade value. When goods do not clear jointly, an external market is assumed, not a two-country general equilibrium. Tied production uses the autarky basket as one admissible selection. Utility changes are ordinal and not interpersonal."])


class Tariff(StrictModel):
    demand_intercept: Positive
    demand_slope: Positive
    supply_intercept: Nonnegative
    supply_slope: Positive
    world_price: Nonnegative
    tariff: Nonnegative


@register("small_open_tariff","Import tariff with autarky band and possible export regime",
          Tariff,"theory",{"domestic_price":M,"imports":Q,"exports":Q,"welfare_change":M,
          "tariff_revenue":M,"consumer_surplus":M,"producer_surplus":M},
          {"demand_intercept":100,"demand_slope":2,"supply_intercept":20,"supply_slope":2,"world_price":40,"tariff":10})
def small_open_tariff(p,s):
    a,b,c,d,w,t=p.demand_intercept,p.demand_slope,p.supply_intercept,p.supply_slope,p.world_price,p.tariff
    q0=max(0.,(a-c)/(b+d))
    # No-trade autarky is an interval if demand intercept does not reach marginal cost.
    lower=a-b*q0; upper=c+d*q0
    def outcome(tax):
        if w+tax<lower:
            price=w+tax; regime="import"
        elif w>upper:
            price=w; regime="export"
        else:
            price=max(lower,min(w,upper)); regime="autarky"
        qd=max(0.,(a-price)/b); qs=max(0.,(price-c)/d)
        imports=max(0.,qd-qs) if regime=="import" else 0.
        exports=max(0.,qs-qd) if regime=="export" else 0.
        cs=b*qd*qd/2; ps=d*qs*qs/2; rev=tax*imports
        return {"domestic_price":price,"demand":qd,"supply":qs,"imports":imports,
                "exports":exports,"consumer_surplus":cs,"producer_surplus":ps,
                "tariff_revenue":rev,"total_welfare":cs+ps+rev,"regime":regime,
                "goods_balance_residual":qs+imports-qd-exports}
    baseline=outcome(0); result=outcome(t)
    result["welfare_change"]=result["total_welfare"]-baseline["total_welfare"]
    result["free_trade"]=baseline
    result["autarky_price_interval"]=[lower,upper]
    return result,["Small open economy, fixed world price, linear domestic schedules and tariff on imports only; no terms-of-trade effect or externalities."]
