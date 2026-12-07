# AetherEconomics

**Independent computational economics laboratory · Wave III / 09**

Local-first, CPU-only, offline after installing dependencies. Python SDK, CLI and interactive browser workbench use one scientific engine. No autonomous agent simulator, cloud backend, account, GPU or ecosystem dependency.

> Development candidate. Release qualification is recorded in [the requirement register](docs/REQUIREMENTS.md) and [checkpoint](CHECKPOINT.md). No release tag or merge is implied.

![Actual computed scientific results](docs/assets/scientific-preview.svg)

[Raw benchmark measurements](docs/evidence/benchmark-results.json) · [Figure source data](docs/evidence/preview-data.json) · [Observed benchmark CI](https://github.com/SaridakisStamatisChristos/Aethereconomics/actions/runs/47787263722)

## Architecture

```mermaid
flowchart LR
  P[Editable project + dataset provenance] --> C[Typed contracts / registry]
  S[Python SDK] --> C
  CLI[CLI] --> C
  UI[Loopback browser] --> C
  C --> M[Micro / macro / games / trade]
  C --> D[Econometrics / measurement / forecasting]
  M --> R[Hashed result + warnings]
  D --> R
  R --> V[Scientific plots / comparison]
  R --> E[JSON / CSV / SVG / PNG / HTML / ZIP]
  E --> Q[Verified replay]
```

## Scientific capabilities

| Laboratory | Implemented models |
|---|---|
| Microeconomics | Market equilibrium, tax/subsidy, ceilings/floors, welfare, Cobb–Douglas demand and compensation, monopoly and Cournot |
| Strategic interaction | Finite pure Nash, dominance, exact 2×2 equilibrium support geometry |
| Macroeconomics | National accounts, growth accounting, Leontief, discrete Solow, IS–LM and linear aggregate dynamics |
| Trade | Two-good comparative advantage, autarky, small-open-economy tariff welfare |
| Econometrics | OLS/WLS, HC3 covariance, intervals, influence, DiD and randomized difference in means |
| Measurement | Laspeyres/Paasche/Fisher, growth, rebasing, deflation, weighted Lorenz/Gini |
| Forecasting | Naive, seasonal naive, AR; rolling/expanding origin and common held-out evaluation |

## Install and run

Python 3.11 or 3.12 on Windows or Ubuntu:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Ubuntu: source .venv/bin/activate
python -m pip install -c constraints.txt .
aethereconomics doctor
aethereconomics serve
```

Open http://127.0.0.1:8765/ in your browser. The service binds to loopback only. Select an editable example, run a scenario, import typed CSV, compare compatible metrics, or sweep parameters. Save immutable revisions and inspect warnings and evidence classes.

```bash
aethereconomics models
aethereconomics run examples/diagnostic_sum.json --output result.json
aethereconomics export result.json report
aethereconomics bundle result.json research.zip
aethereconomics replay research.zip
```

Python SDK:

```python
from aethereconomics import Project, run, export_result
r = run(Project(model_id="diagnostic_sum", parameters={"a": 2, "b": 3}))
assert r.values["sum"] == 5
export_result(r, "my-report")
```

Optional FFmpeg: `aethereconomics animate trajectory.json trajectory.mp4` for successful Solow or linear-dynamics results. The core does not require FFmpeg.

## Scientific integrity

Synthetic examples do not establish real-world policy validity. Regression is association, causal-design estimates depend on identification assumptions, welfare results depend on the stated model, and forecasts are conditional. Invalid, nonidentified, nonunique, infeasible and numerical failure states remain explicit. Bounds deliberately limit workloads. No arbitrary code execution, pickle import, or automatic remote dataset retrieval.

See [microeconomics](docs/MICRO.md), [macroeconomics](docs/MACRO.md), [empirical methods](docs/EMPIRICAL.md), [workbench](docs/WORKBENCH.md), [master specification](docs/MASTER_HANDOFF_V2.md), and [advanced G–L roadmap](docs/ADVANCED_ROADMAP.md).

MIT · [license](LICENSE) · [dependency notices](THIRD_PARTY_NOTICES.md).
