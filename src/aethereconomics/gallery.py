"""Editable synthetic gallery with known references and explicit assumptions."""
from __future__ import annotations
from copy import deepcopy
from .engine import model_catalog
from .contracts import Project

GUIDES={
"diagnostic_sum":("Execution identity","2+3=5; not an economic result."),
"linear_market":("Per-unit tax and welfare","Untaxed q=20; tax 10 gives q=17.5, wedge=10, DWL=12.5."),
"cobb_douglas":("Hicks and Slutsky price compensation","At income 100 and prices 2,5, share .4, initial demand (20,12)."),
"firm_market":("Asymmetric Cournot equilibrium","Nonnegative output; each firm's unilateral best response must match its quantity."),
"normal_form_game":("Prisoner's dilemma","The dominant-action profile (row 2, column 2) is the pure Nash equilibrium."),
"national_accounts":("National income identity","Expenditure GDP=1000; discrepancy vs income GDP=10; transfers excluded."),
"leontief":("Final-demand shock","Solve (I-A)x=f; compare against the convergent Neumann series."),
"solow":("Discrete growth convergence","First capital transition =1.2/(1.01*1.02)."),
"is_lm":("Fiscal multiplier with money-market feedback","Goods RHS=62 and money RHS=80; both equations must hold."),
"linear_dynamics":("Stable aggregate impulse response","First trajectory state equals A times the initial state."),
"ricardian_trade":("Conditional comparative advantage","Country A has lower opportunity cost of X; each country's trade value balances."),
"small_open_tariff":("Tariff and surplus","Imports=10, revenue=100, welfare change=-50 under small-country assumptions."),
"linear_regression":("OLS association and HC3 inference","Coefficients match an independent least-squares calculation; no causal claim."),
"price_indices":("Fixed-base basket indices","Second-period Laspeyres=137.5, Paasche=135, Fisher=sqrt(137.5*135)."),
"economic_series":("Real conversion with gaps","Last real value=140/1.2; missing observations are not filled."),
"weighted_inequality":("Weighted Lorenz curve","Equal weights and incomes 1,2,3,4 give Gini=.25."),
"forecast_evaluation":("Common held-out forecast evaluation","Each fold trains only on observations strictly before its origin."),
"difference_in_differences":("Two-by-two design","Treated change=5, control change=2, contrast=3; assumptions conditional."),
"randomized_means":("Random assignment contrast","Observed mean difference=3, conservative SE=sqrt(.5) under declared design.")
}


def gallery():
    rows=[]
    for m in model_catalog():
        title,guide=GUIDES.get(m["id"],(m["id"],m["description"]))
        p=Project(model_id=m["id"],title=title,parameters=deepcopy(m["example"]))
        rows.append({"id":m["id"],"title":title,"guide":guide,
                     "model_id":m["id"],"project":p.model_dump(mode="json")})
    variants=[
        ("price_ceiling","linear_market","Binding ceiling",{"demand_intercept":100,"demand_slope":2,
          "supply_intercept":20,"supply_slope":2,"control":"ceiling","control_price":30},"Quantity=5 under efficient rationing."),
        ("matching_pennies","normal_form_game","Matching pennies",{"row_payoffs":[[1,-1],[-1,1]],
          "column_payoffs":[[-1,1],[1,-1]]},"No pure Nash; unique mixed probabilities (0.5,0.5)."),
        ("weighted_regression","linear_regression","Analytic weighted regression",
          {"x":[[0],[1],[2],[3],[4],[5]],"y":[1,3,4,7,9,10],"weights":[1,2,3,4,5,6],"feature_names":["x"]},
          "Compare with OLS on the square-root-weighted design.")
    ]
    for id,model,title,parameters,guide in variants:
        p=Project(model_id=model,title=title,parameters=parameters)
        rows.append({"id":id,"model_id":model,"title":title,"guide":guide,"project":p.model_dump(mode="json")})
    return rows
