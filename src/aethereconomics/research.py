"""Model sweeps and finite-difference comparative statics without failure interpolation."""
from .contracts import Project, ContractError
from .engine import run, compare, sweep


def sensitivity(project, parameter, metric, step):
    project=Project.model_validate(project)
    value=project.parameters.get(parameter)
    if type(value) not in (int,float) or type(step) not in (int,float) or step<=0:
        raise ContractError("scalar numeric parameter and positive step required")
    base=run(project)
    cells=sweep(project,parameter,[value-step,value,value+step])
    from .contracts import Result, canonical
    results=[Result.model_validate_json(canonical(c["result"])) for c in cells]
    left=compare(results[0],base,metric)
    right=compare(base,results[2],metric)
    a,b=left["delta"],right["delta"]
    regime=[r.values.get("regime") for r in results]
    smooth=len(set(regime))==1 and a is not None and b is not None
    return {"parameter":parameter,"metric":metric,"step":step,"cells":cells,
            "backward":a/step if a is not None else None,
            "forward":b/step if b is not None else None,
            "central":(a+b)/(2*step) if smooth else None,
            "same_regime":smooth,"note":"Finite differences are local numerical contrasts, not proof of differentiability."}
