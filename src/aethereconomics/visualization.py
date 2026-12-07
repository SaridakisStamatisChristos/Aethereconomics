"""Numerically sourced, backend-neutral scientific chart specifications."""
from __future__ import annotations
from .contracts import Result, Status, canonical, ContractError


def series(name,x,y,**kwargs):
    if len(x)!=len(y):
        raise ContractError("chart coordinate lengths differ")
    return {"name":name,"x":list(x),"y":list(y),**kwargs}


def line(title,xlabel,ylabel,*series_,kind="line",labels=None):
    return {"kind":kind,"title":title,"x_label":xlabel,"y_label":ylabel,
            "series":list(series_),"tick_labels":labels}


def bars(title,ylabel,labels,*values):
    return line(title,"category",ylabel,
                *[series(name,range(len(labels)),ys) for name,ys in values],
                kind="bar",labels=labels)


def heatmap(title,matrix,rows,cols):
    if len(matrix)!=len(rows) or any(len(row)!=len(cols) for row in matrix):
        raise ContractError("heatmap labels do not match matrix")
    return {"kind":"heatmap","title":title,"matrix":matrix,"row_labels":rows,
            "column_labels":cols,"x_label":"column","y_label":"row"}


def charts(result: Result):
    if not isinstance(result,Result):
        result=Result.model_validate_json(canonical(result))
    if result.status!=Status.OK:
        return []
    v=result.values; model=result.model_id; out=[]
    if model=="diagnostic_sum":
        out=[bars("Diagnostic identity","dimensionless",["sum"],("sum",[v["sum"]]))]
    elif model=="linear_market":
        x=v["quantity_axis"]
        out=[line("Market schedules","quantity (goods)","price (model currency/good)",
                  series("Demand",x,v["demand_curve"]),series("Supply",x,v["supply_curve"]),
                  series("Supply + tax wedge",x,v["taxed_supply_curve"]),
                  series("Actual buyer equilibrium",[v["quantity"]],[v["buyer_price"]],marker=True)),
             bars("Welfare decomposition","model currency",["CS","PS","Fiscal revenue","DWL"],
                  ("Value",[v[k] for k in ("consumer_surplus","producer_surplus","government_revenue","deadweight_loss")]))]
    elif model=="cobb_douglas":
        x=v["budget_x"]
        out=[line("Budget and initial indifference curve","good X","good Y",
                  series("Budget",x,v["budget_y"]),series("Indifference curve",v["isoquant_x"],v["isoquant_y"]),
                  series("Initial choice",[v["initial_demand"][0]],[v["initial_demand"][1]],marker=True),
                  series("New choice",[v["new_demand"][0]],[v["new_demand"][1]],marker=True),
                  series("Hicks compensated",[v["hicks_demand"][0]],[v["hicks_demand"][1]],marker=True))]
    elif model=="firm_market":
        out=[line("First firm total cost","quantity","model currency",
                  series("Cost",v["curve_quantity"],v["first_firm_cost_curve"])),
             line("First firm marginal cost","quantity","model currency / good",
                  series("MC",v["curve_quantity"],v["first_firm_mc_curve"])),
             bars("Firm output","goods",[f"Firm {i+1}" for i in range(len(v["quantity_by_firm"]))],
                  ("Output",v["quantity_by_firm"]))]
    elif model=="normal_form_game":
        A=v["row_payoffs"]; B=v["column_payoffs"]
        rows=[f"R{i+1}" for i in range(len(A))]; cols=[f"C{i+1}" for i in range(len(A[0]))]
        out=[heatmap("Row-player payoff",A,rows,cols),heatmap("Column-player payoff",B,rows,cols)]
    elif model=="national_accounts":
        out=[bars("Expenditure GDP components","model currency / period",["C","I","G","X","−M"],
                  ("Expenditure",v["components"])),
             bars("Growth accounting","log growth",["Capital","Labor","TFP"],
                  ("Contribution",[v[k] for k in ("capital_contribution","labor_contribution","tfp_log_growth")]))]
    elif model=="leontief":
        out=[heatmap("Technical coefficients",v["coefficient_matrix"],v["sectors"],v["sectors"]),
             bars("Gross output by sector","model currency / period",v["sectors"],
                  ("Baseline",v["output"]),("Shocked",v["shocked_output"]))]
    elif model=="solow":
        out=[line("Capital per effective worker","period","capital / effective worker",series("Capital",v["period"],v["capital"])),
             line("Output and consumption","period","output / effective worker",
                  series("Output",v["period"],v["output"]),series("Consumption",v["period"],v["consumption"]))]
    elif model=="is_lm":
        out=[line("Goods and money market","income","interest rate (ratio)",
                  *[series(name,v["income_axis"],v[key]) for name,key in (("IS","is_curve"),("LM","lm_curve")) if v[key]],
                  series("Equilibrium",[v["income"]],[v["interest_rate"]],marker=True))]
    elif model=="linear_dynamics":
        for i in range(len(v["trajectory"][0])):
            out.append(line(f"State {i+1}: trajectory and impulse response","period","model state units",
                      series("Trajectory",v["period"],[r[i] for r in v["trajectory"]]),
                      series("Impulse response",v["period"],[r[i] for r in v["impulse_response"]])))
    elif model=="ricardian_trade":
        for c in v["countries"]:
            out.append(bars(f"{c['label']}: feasible allocations","units of each good",["X","Y"],
                       ("Autarky",c["autarky"]),("Production",c["production"]),("Consumption",c["consumption"])))
    elif model=="small_open_tariff":
        out=[bars("Free trade and tariff","model currency",["CS","PS","Tariff revenue"],
                  ("Free trade",[v["free_trade"][k] for k in ("consumer_surplus","producer_surplus","tariff_revenue")]),
                  ("Tariff",[v[k] for k in ("consumer_surplus","producer_surplus","tariff_revenue")]))]
    elif model=="linear_regression":
        out=[line("Residual vs fitted","fitted outcome","residual (outcome units)",
                  series("Observations",v["fitted"],v["residuals"]),kind="scatter"),
             line("Influence by observation","row index","Cook's distance",
                  series("Cook's D",range(len(v["cooks_distance"])),v["cooks_distance"]),kind="scatter")]
    elif model=="price_indices":
        x=range(len(v["labels"]))
        out=[line("Price indices","observation","index (base 100)",
                  *[series(k.title(),x,v[k]) for k in ("laspeyres","paasche","fisher")],labels=v["labels"])]
    elif model=="economic_series":
        x=range(len(v["labels"]))
        out=[line("Observed series","observation","source units",series("Observed",x,v["values"]),labels=v["labels"]),
             line("Adjacent growth and log differences","observation","ratio / log difference",
                  series("Growth",x,v["growth"]),series("Log difference",x,v["log_difference"]),labels=v["labels"])]
        if v["real_values"] is not None:
            out.append(line("Real values at declared base","observation","base-price units",series("Real",x,v["real_values"]),labels=v["labels"]))
        if v["rebased"] is not None:
            out.append(line("Rebased index","observation","index (base 100)",series("Index",x,v["rebased"]),labels=v["labels"]))
    elif model=="weighted_inequality":
        if v["income_share"] is not None:
            out=[line("Lorenz curve","population share","income share",
                      series("Equality",[0,1],[0,1]),series("Observed",v["population_share"],v["income_share"]))]
    elif model=="forecast_evaluation":
        n=len(v["observed"]); h=len(v["future_step"])
        x=list(range(n,n+h))
        future=[series("Observed",range(n),v["observed"])]
        for name,f in v["future"].items():
            if f["status"]=="ok":
                extra={"lower":f["lower"],"upper":f["upper"]} if f["lower"] is not None else {}
                future.append(series(name,x,f["predictions"],**extra))
        out=[line("Conditional future forecasts","observation index","outcome units",*future,
                  labels=v["labels"]+[f"+{i}" for i in v["future_step"]])]
        if v["folds"]:
            f=v["folds"][-1]
            x=list(range(f["origin"],f["origin"]+len(f["actual"])))
            ss=[series("Held out",x,f["actual"],marker=True)]
            for name,m in f["models"].items():
                if m["status"]=="ok":
                    extra={"lower":m["lower"],"upper":m["upper"]} if m["lower"] is not None else {}
                    ss.append(series(name,x,m["predictions"],**extra))
            out.append(line("Last held-out forecast fold","observation index","outcome units",*ss))
    elif model=="difference_in_differences":
        out=[line("Observed group means","period","outcome units",
                  series("Control",[0,1],v["cell_means"][0]),series("Treated",[0,1],v["cell_means"][1]),labels=["Pre","Post"])]
    elif model=="randomized_means":
        out=[bars("Observed assignment-group means","outcome units",["Control","Treated"],
                  ("Mean",[v["control_mean"],v["treated_mean"]]))]
    canonical(out)
    return out


def sweep_chart(cells,parameter,metric):
    x=[];y=[]
    for cell in cells:
        r=cell["result"]
        x.append(cell["parameter_value"])
        val=r["values"].get(metric)
        y.append(val if r["status"]=="ok" and type(val) in (float,int) else None)
    if any(type(t) not in (int,float) for t in x):
        return bars(f"{metric} by {parameter}",metric,[str(t) for t in x],("Result",y))
    # Scatter is intentional: never connect undefined regimes or assume continuity.
    return line(f"{metric} by {parameter}",parameter,metric,series(metric,x,y),kind="scatter")
