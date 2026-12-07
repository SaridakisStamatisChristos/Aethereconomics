# AetherEconomics — Master Implementation Handoff

**Wave III / 09 · Revision 1.0 · 2026-12-04**  
**Target:** https://github.com/SaridakisStamatisChristos/AetherEconomics  
**Predecessor:** AetherBio. **Successor:** AetherNumerics.  
**Authority:** read-only investigation, specification and reference computations. No implementation or alteration of any repository. A–F constitute the initial release; G–L are advanced development. Exactly 60 packages. All application evidence starts OPEN.

## 1. Product and ownership

AetherEconomics is a local scientific workstation for constructing economic hypotheses, inspecting equations, comparing competing assumptions, studying strategic interaction, analyzing data, and examining the behavior of synthetic economies. It is not a single economic doctrine, a prediction service, a financial-advice engine or a replacement for the user's existing CIVITAS simulation. A student should be able to change a demand curve and see a constrained market equilibrium; a researcher should be able to compare an analytical model, an estimated relationship and an agent-based simulation without pretending they are equivalent evidence. An educator should be able to turn those results into a reproducible animated lecture without inventing numerical trajectories. Every result has a method, units, assumptions, domain, uncertainty if defined, and provenance.

The initial release must deliver a genuine usable economics laboratory in an ambitious two-day sprint. The estimate is a prioritization target, not a guarantee or permission to waive gates. Reuse SciPy, NumPy, statsmodels and existing CIVITAS functionality. Implement a small, explicit set of models: linear market and taxes, consumer choice, firm costs and competition, input–output accounting, Solow growth and simple discrete macroeconomic systems, finite strategic games, OLS and descriptive time-series transformations. Provide a real editable local browser workbench, CLI, SDK, comparison plans, exports and a working CIVITAS v0.1 adapter. Advanced development adds richer econometrics, dynamic programming, structural and general equilibrium models, cooperative and evolutionary games, uncertainty, research orchestration, and the optional v0.2 adapter. The product should remain valuable even when CIVITAS is not installed; installation of the pinned optional adapter must be documented and tested in A–F. No mandatory GPU, Blender, paid API, account or cloud service. Native Windows and Ubuntu, Python 3.11/3.12 initially. AetherEconomics is not a portfolio recommendation, brokerage, political persuasion system, individual scoring tool, automated policy decision system, full DSGE package, replacement for Stata/R/Julia, general spreadsheet, or unrestricted agent-based world engine.

### 1.1 User journeys

1. **Market laboratory:** open a linear market, change slopes and units, introduce a per-unit tax, see prices on both sides, quantity, consumer and producer surplus, government revenue and deadweight loss. A corner solution is not a negative quantity; display the no-trade regime, and do not invent a unique transaction price when none exists. Compare an explicit counterfactual and export the underlying numerical table.
2. **Consumer and firm:** edit positive prices, budget and preferences; inspect feasible allocations, utility contours and marginal conditions. Distinguish an ordinal utility index from money and well-being. Inspect quadratic cost, monopoly and Cournot equilibria with clearly declared market assumptions and corner behavior. No general welfare or social-optimality assertion from a stylized model.
3. **Macroeconomic laboratory:** choose a technology and saving rule, inspect Solow transition and steady state, compare initial conditions and parameters; edit a productive input–output matrix and inspect direct/indirect requirements. Use aggregate price/quantity series with explicit nominal/real basis, period frequency and denominators. Do not mix abstract simulation periods with years.
4. **Strategic interaction:** enter two finite payoff matrices, identify pure best responses, compute a zero-sum minimax solution or bounded mixed equilibrium candidates, inspect regret and possible multiplicity. Distinguish Nash equilibrium from optimality, convergence, coordination and normative desirability. Show payoff and strategy distributions rather than label a strategy universally best.
5. **Econometric study:** import local tabular data, specify variables, units, missingness and design matrix, fit OLS, compare covariance assumptions and inspect residuals, confidence intervals and prediction intervals with labels. No causal inference without identifying assumptions. Time-series ordering, lag semantics and train/test splits are explicit. Save model and dataset hashes; export the complete coefficient and diagnostic tables.
6. **CIVITAS laboratory:** select the qualified pinned engine, import an existing scenario or clone one of its examples, validate through the engine, run several seeds in isolated output directories, compare distributions and accounting residuals, inspect journals/checkpoints without modifying originals. Resume a run only via the matching engine and compatible checkpoint. The UI never simulates an unsupported CIVITAS feature itself; unavailable capabilities are visibly disabled with an explanation.
7. **Scientific publishing:** assemble annotated market curves, phase plots, strategic payoff tables, regression and synthetic economy charts into a reproducible plate or video. Plot the actual data, include sources and assumptions, produce SVG/PNG/CSV/JSON/NPZ/MP4 as applicable. Animate actual recorded time states or separately identified visual interpolation. Provide evidence packets for AetherScholar and tables for AetherGrid.

### 1.2 Requirement ledger

| ID | Hard obligation | Owners | Evidence needed |
|---|---|---|---|
| R01 | Offline CPU operation and native Windows/Ubuntu | A1,F1,F3 | Clean wheel installations; network-denied workflows |
| R02 | Typed models, immutable datasets, result provenance | A2,A3,A5 | Schema tests, hashes, transactional saves, round trips |
| R03 | Market, choice, firm and macro models | B1–B5,C1–C3 | Analytical solutions, regime and conservation fixtures |
| R04 | Strategic game analysis | C4,C5 | Exhaustive pure-game oracle and independent minimax checks |
| R05 | Econometrics and time-series analysis | D1–D3 | Independent coefficients, covariance and leakage tests |
| R06 | CIVITAS reuse and no duplicate simulation | D4,D5,J1–J5 | Pinned subprocess and artifact parity tests |
| R07 | Editable UI, scientific figures and exports | E1–E5 | Browser tests, data/figure parity, actual video inspection |
| R08 | Shared Python SDK and CLI | A4,F2 | Installed wheel tests and frontend/headless parity |
| R09 | Scientific assurance and reproducibility | F3,F5,L5 | Oracle, property, regression and adversarial evidence |
| R10 | Honest performance, dependencies, licenses | A1,F4,L4 | Raw timings, platform locks, SBOM, notices |
| R11 | Advanced extensions individually gated | G–L | Scoped science and integrated qualification |
| R12 | Integration without changing neighbors | F2,K,L | Neutral format contracts, separately qualified adapters |

Evidence states OPEN, VERIFIED, PARTIAL, UNVERIFIED, FAILED, N/A with rationale. A numerical reference executed in this document is not verification of the future package. A passing solver exit does not establish a correct model, economic interpretation, empirical applicability, or independent optimality. Stronger claims require independent evidence. A native OmO runtime was not demonstrated in this program; use bounded native planning fallback. Requested frameworks provide the planning and assurance discipline, not independently spawned or certified agents. Do not modify frameworks.

### 1.3 Decisions and unresolved assumptions

AD01: Python and scientific packages; no mandatory Node build; static HTML/CSS/JS with local FastAPI endpoints. AD02: statsmodels owns core estimation; do not code a rival inference library. AD03: minimize duplicate optimization: use SciPy initially, later qualify AetherOptimization by contract. AD04: CIVITAS remains an external versioned engine; optional explicit local executable and pinned wheel, never auto-fetch or execute a user project. AD05: float64 economic models, exact integer cents when reading CIVITAS, no automatic money conversion. AD06: default 127.0.0.1:8776, configurable; local workspace capability token and request-origin validation; no network discovery. AD07: local JSON model DSL with typed model families, not Python/JS expressions. AD08: no unrestricted upload or access to arbitrary paths; no pickled input. AD09: Apache-2.0 proposed for original code, subject to owner and dependency review; retain CIVITAS MIT notices where distributed. AD10: synthetic fixtures unless user supplies licensed data; no real economic forecasts from defaults. AD11: preview budget and memory caps are configuration, recorded in manifests. AD12: MP4 requires separately installed FFmpeg/ffprobe; other functions work without them. Verify actual target conventions before adoption; choices are reversible unless a schema or scientific contract is already published.

## 2. Existing software and repository inspection

Read-only observations from preceding CIVITAS audit (actual repository, not a hypothetical architecture):

- [ProjectCivitas main](https://github.com/SaridakisStamatisChristos/ProjectCivitas/tree/85d9671978df6ce40a58e895aee5cb1d2a938a58), package `civitas-sim` v0.1.0, MIT, Python >=3.11, NumPy >=1.26,<3. README and checkpoint describe deterministic 10,000-agent default, households, labor, firms, posted-price production and consumption, taxes, transfers, dividends, resource dynamics, immutable configuration output, checkpoints, experiment suite. The checkpoint records 15 previously passed tests, 288 accounted periods, and measured small-scale workloads up to 100,000 agents for three periods. Those are historical observations, not fresh execution or a million-agent qualification. No current push workflow run returned for that head.
- [Development head 77eed02](https://github.com/SaridakisStamatisChristos/ProjectCivitas/tree/77eed02ff5071e1914bb7403c3f181d7d248f3d3), branch `feature/v0.2-capital-accounting`, package `0.2.0.dev0`. The observed manifest and CLI confirm the development version and `genesis`, `verify-world`, `balance-sheet`, audit-enabled run, resume, suite. Source inspection included `finance.py`, `dividend_policy.py`, `firm_lifecycle_audit.py`, and `tests/test_dividend_policy.py`. The latest [checkpoint](https://github.com/SaridakisStamatisChristos/ProjectCivitas/blob/77eed02ff5071e1914bb7403c3f181d7d248f3d3/CHECKPOINT.md) records 260 tests on the pre-dividend lifecycle tree, and 255 on a separate archived pre-lifecycle tree plus dividend tests. Do not sum those counts or claim 268 combined tests passed. No push or pull-request workflow runs returned for that head. Branch is experimental and may change; verify exact revision and compatibility before any adoption. No merge or modification authorized.
- v0.2 adds capital, saving, credit (principal-only, household-funded, no bank issuance), historical costs, debt/physical/financial audits, regional markets, market-information experiments, firm lifecycle with fixed firm IDs and owners, and World Genesis. Liquidation currently scraps assets at zero salvage; re-entry is owner-funded recapitalization, not genuinely new incorporation. Latest dividend cap reserves principal against cash and positive book equity. Full combined branch tests, salvage/liquidation priority, new firm incorporation, extreme int64 qualification and cross-platform CI remain open. No empirical model calibration claimed. AetherEconomics may inspect existing outputs but cannot claim to close any of these CIVITAS gates. Do not import development engine into the default runtime.
- [AetherMathStudio](https://github.com/SaridakisStamatisChristos/AetherMathStudio/blob/main/README.md), observed README blob `94fe02105a8894d8d263d6b2aa25d944de7a403c`: existing mathematical scenes, plots, ODEs, numerical experiments and publishing. Economics owns model semantics and economic results; MathStudio owns broad mathematical authoring. [AetherScholar](https://github.com/SaridakisStamatisChristos/Aetherscholar-/blob/main/README.md), observed blob `cc6fcabb87811499c070bb6acc12594899ddab4d`: owns evidence collection, bibliographies, systematic review and claim/source linking. Economics emits evidence packets rather than duplicate scholarly ingestion.
- AetherGrid, AetherStatistics and AetherOptimization were inaccessible at queried repository paths in earlier inspection; neutral contracts and prior handoff specifications are not proof of actual APIs. Grid owns tabular authoring; Statistics owns generic inference; Optimization owns reusable solver services; Graph owns generic network metrics; Atlas owns geography; Numerics will own shared numerical foundations. Economics owns economic estimands, model regimes, workflows, and typed domain interpretation. Native adapters remain qualification work; standalone portable exchange must work now.

### 2.1 Open-source selection

| Candidate | Scope | Selection |
|---|---|---|
| NumPy/SciPy | Array computation, roots, ODE, LP, linear algebra | Mandatory; use `linprog(method='highs')`, bracketed roots, checked residuals |
| statsmodels | OLS, robust covariance, diagnostic and time-series methods | Mandatory initial OLS; G expands using existing routines |
| pandas | Local typed tabular datasets | Mandatory bounded data import; preserve explicit schema |
| Nashpy | Two-player mixed games | Small core dependency or optional G/H admission; A–F pure and zero-sum via SciPy, 2x2 analytic candidates; H qualifies general nondegenerate support enumeration |
| QuantEcon | Markov chains, dynamic economics, finite games | Optional H/I; prefer tested routines over rebuilding general algorithms |
| linearmodels | Panel and IV estimation | Optional G; explicit identification and covariance contracts |
| Mesa / NetLogo / Repast | General agent-based modeling | Mature alternatives; no duplicate ABM; CIVITAS is primary specialized engine |
| Dynare / Dolo / Julia economics packages | DSGE and dynamic models | No wholesale clone; I bounded dynamic models, optional adapter only with license/compatibility evidence |
| R / gretl / statsmodels | Mature econometrics | Use Python ecosystem and bounded reference interoperability; do not promise full feature parity |
| Matplotlib / local JS SVG/Canvas | Scientific rendering | Mandatory static backend; shared data spec for browser; no CDN |
| FastAPI / Uvicorn | Loopback UI and jobs | Mandatory studio extra or core; headless SDK does not require server start |
| FFmpeg | MP4 | External optional tool, explicit doctor check, no hidden download |

Upstream technical references consulted: SciPy linprog https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html ; Nashpy support enumeration https://nashpy.readthedocs.io/en/latest/text-book/support-enumeration.html ; QuantEcon https://quanteconpy.readthedocs.io/en/latest/ ; Mesa https://mesa.readthedocs.io/stable/ . Additional upstream references for implementation verification: https://www.statsmodels.org/stable/ ; https://bashtage.github.io/linearmodels/ ; https://www.dynare.org/ ; https://matplotlib.org/stable/ . Selection is a design decision, not a current pin or a certified license inventory. Resolve Python 3.11/3.12 wheel compatibility, record exact versions and transitive SPDX licenses. Do not force a dependency into a supported platform if incompatible; choose an alternative adapter and record contract implications. Preserve licensed data separately from software. No API keys, real datasets, remote telemetry or automated web data discovery required.

## 3. Architecture

```mermaid
flowchart TD
  UI[Local browser] --> API[Loopback REST / job state]
  CLI[CLI] --> SDK[Python SDK]
  API --> SDK
  SDK --> V[Validated immutable project + data revisions]
  V --> P[Experiment plan]
  P --> W[Bounded local worker]
  W --> M[Micro / macro / games]
  W --> E[Econometrics adapters]
  W --> C[CIVITAS subprocess adapter]
  M --> Q[Diagnostics / evidence]
  E --> Q
  C --> Q
  Q --> R[Immutable result bundle]
  R --> S[Shared plot spec / exporter]
  S --> UI
  S --> X[SVG PNG CSV NPZ JSON MP4]
  R --> I[Neutral Aether interchange]
```

A single package with domain modules, no microservices. Browser never owns numerical correctness; all public paths call SDK validation and execution. Engine adapters are narrow, declared by ID and version. Core libraries use immutable validated input; arrays are copied or made read-only before job submission; result creation uses new directories and atomic final manifest publication. A job executes in an isolated spawned process (Windows-compatible `spawn` context); bounded time, memory estimates, result sizes and concurrent workers. Worker exit without complete valid manifest means failed, not finished. Cancellation first cooperative at safe boundaries, then bounded terminate with process-tree policy for external engine; canceled output remains in staging and is never published as complete. No auto retry of scientifically nonconvergent results. User may clone and rerun with changed assumptions as a new revision. Job events use monotone sequence numbers; polls read immutable summaries; stale completion cannot replace newer revision. UI may choose a previous run explicitly and must indicate stale status.

### 3.1 Repository map

```text
AetherEconomics/
  pyproject.toml                 package and optional groups
  requirements/                  per-platform tested locks and hashes
  LICENSE NOTICE THIRD_PARTY.md  original and third-party rights
  README.md AGENTS.md CLAUDE.md  actual commands and engineering rules
  install.sh install.ps1         local venv, wheelhouse mode
  aetherecon.sh aetherecon.ps1    wrappers resolving own location
  schemas/                      project, dataset, result, exchange JSON schemas
  src/aethereconomics/
    __init__.py sdk.py cli.py     public entry points
    contracts/                   types, errors, units, domains, validators
    project/                     revisions, hashes, manifests, migrations
    data/                        CSV, types, indexes, missingness, transforms
    models/                      market, consumer, firm, macro, input_output
    games/                       best responses, minimax, mixed candidates
    econometrics/                design matrix, OLS, covariance, time series
    adapters/                    civitas, optional stats/optimization/graph
    execution/                   registry, plans, budgets, workers, cancellation
    diagnostics/                 balance, residuals, convergence, provenance
    rendering/                   plot spec, static renderer, frames, ffmpeg
    studio/                      API, static assets, routes and jobs
    examples/                    packaged editable projects and synthetic data
  tests/                         unit, oracle, property, adversarial, integration
    fixtures/                    analytic, reference and CIVITAS artifact sets
    browser/                     Playwright tests and semantic visual checks
  benchmarks/                    harness, declared workloads, raw output format
  scripts/                       build, doctor, wheelhouse, smoke, audit
  docs/                          model contracts, limits, design, operations
  research/                      experiment plans, reports and manifests
  .github/workflows/             scoped tests, native release matrix
```

Files may be consolidated if interfaces remain coherent. No empty modules to claim completion. A–F implement actual package structure; advanced modules created only when implemented. New optional engines must not be imported by default. `doctor` reports supported capabilities, installation versions, path and licenses, but never changes installed environment. API and SDK must expose the same failure states: INVALID_INPUT, UNSUPPORTED, DEPENDENCY_MISSING, NUMERICAL_FAILURE, INFEASIBLE, NONCONVERGED, CANCELED, RESOURCE_LIMIT, INTEGRITY_ERROR, INTERNAL_ERROR. An economically undefined quantity is a typed null with reason, not a fabricated zero. A valid corner equilibrium is successful with a regime label. A solver candidate may exist without qualification; preserve diagnostics separately and forbid it from normal comparisons unless explicitly selected as incomplete.

## 4. Mathematical and scientific contracts

### 4.1 Units and economic quantities

Every variable has ID, type (stock, flow, rate, ratio, price, index, payoff, count), measurement unit, time basis, domain, provenance and nominal/real basis when applicable. Distinguish percentage points from percentage changes; a growth rate 0.02 means 2%, not 0.02%. Currency is declared unit (synthetic CU, EUR etc.) and reference period; no automatic FX or inflation conversion. Stock measured at period boundary, flow over an interval, price per unit of good, interest per period, dimensionless elasticity. GDP-like sums require coherent units and accounting scope; CIVITAS physical bundles across sectors cannot be added into GDP. Null for undefined percentage change from zero; negative baselines require explicit signed interpretation. Do not interpolate missing time observations unless a declared transformation creates a new dataset. All real quantities finite float64, JSON rejects NaN and Infinity. CIVITAS cents parse as exact integers including beyond JS safe integer range; transport large integers as decimal strings with declared encoding, not silently convert to float. Reject ambiguous units. Derived values retain source ID and transformation. No rounding for internal equality; display precision separate.

### 4.2 Competitive market and taxes

Inverse demand `Pd(q)=a-bq`, inverse supply `Ps(q)=c+dq`, q>=0, b>0,d>0, a,c>=0, per-unit tax t>=0. When a>c+t, `q*=(a-c-t)/(b+d)`, buyer price `pb=a-bq`, seller price `ps=c+dq`, `pb-ps=t`. Consumer surplus `CS=bq²/2`; producer surplus `PS=dq²/2` (supply interpreted as marginal cost with no fixed costs); revenue `tq`; total surplus `CS+PS+tq`. Compare to zero-tax interior or corner baseline. Deadweight loss `W0-Wt` for the same demand/supply schedules; interior both yields `(b+d)(q0-qt)^2/2`. If a<=c+t then q=0 and no observed transaction prices; boundary reservation interval `[a,c+t]` for buyer quote convention, not a unique price. Price controls are assigned to B2 via a separate ration model, with demand/supply at constrained price, actual trade min(nonnegative demand,nonnegative supply); surplus not generally determined without allocation rule, use explicit efficient rationing only if stated. Never extrapolate below q=0 or label excess demand equilibrium. Elasticity `dQ/dP * P/Q` undefined at q=0; report signed and absolute only if explicitly labeled. Analytic baseline a=100,b=2,c=20,d=2,t=20: q0=20,p0=60; qt=15,pb=70,ps=50, CS=225, PS=225,revenue=300,W=750,DWL=50. Zero-tax W=800. Use these numbers as a mandatory fixture. General nonlinear monotone curves in H need bracket existence, continuity and residual check; no root for unsupported functions.

### 4.3 Consumer, firm, welfare

Cobb–Douglas `U=x^alpha y^(1-alpha)` with 0<alpha<1, p_x,p_y>0, income I>=0. Interior optimum `x=alpha I/p_x, y=(1-alpha)I/p_y`; I=0 gives both zero, utility zero and undefined MRS. Log utility for positive coordinates, compute stable log when needed; utility index ordinal. Hicksian and Slutsky decomposition advanced H; compensated demand must use same reference utility. For Leontief `U=min(x/a,y/b)` positive a,b, optimal bundle `x=aI/(p_x a+p_y b), y=bI/(...)`. Perfect substitutes choose higher utility per currency, equality gives continuum, return set descriptor not spurious uniqueness. Firm `C(q)=F+cq+0.5*k*q²`, k>0, q>=0, F>=0,c>=0. Price-taking supply `max(0,(p-c)/k)` with fixed sunk cost for operating decision; distinguish shutdown vs avoidable fixed cost entry. Profit `pq-C(q)`; costs not net worth. Monopoly on linear inverse demand a-bq, marginal c+kq: candidate max(0,(a-c)/(2b+k)), require nonnegative transaction price and declared no-sale handling; report profit and output. Cournot symmetric n firms, constant c and no capacity constraints: if a>c, individual q=(a-c)/(b(n+1)), total nq, p=a-bnq; else zero. Asymmetric advanced H solves complementarity, not silently negative outputs. Welfare comparisons conditional on efficiency criterion and assumptions; no aggregation of interpersonal utility or normative ranking of policies by unlabeled weights.

### 4.4 Input–output and macro accounting

Leontief column convention `A_ij` input i per output j, `x=A x+d`, d>=0, A>=0 finite. For productive systems with spectral radius strictly below 1 (margin reported), solve `(I-A)x=d`, never explicitly invert for core solve. Check component nonnegativity and residual `||x-Ax-d||∞ <= atol+rtol max(||x||∞,||Ax||∞,||d||∞)`. Near rho=1 flag conditioning and reject productive claim if numerical uncertainty crosses boundary. Nonproductive matrix cannot return a certified finite positive requirements plan. Fixture A=[[.2,.1],[.3,.2]], d=[70,50]: solve x=[100,100]. Row/column labels stable under permutation. Monetary IO coefficients require coherent valuation; physical coefficients may have distinct units and require explicit normalization before matrix operations. Advanced price dual `p=A^T p+v` consistent column orientation, check value identity p^T d=v^T x. GDP expenditure identity `Y=C+I+G+NX` only for declared accounting model; do not infer causal effects or claim measured GDP. Avoid double-count intermediate purchases. Stock-flow difference equals classified flows plus reconciliation residual; separate valuation effects and flows. Missing data not zeros. Nominal index deflation `real=nominal/(index/base_index)`, positive index; growth `x_t/x_{t-1}-1`, zero denominator null. `log growth=log(x_t)-log(x_{t-1})` positive only. Chained indexes advanced G with explicit base and weighting. No implicit annualization of CIVITAS steps.

Solow initial continuous intensive model without technology growth: `dk/dt=s A k^alpha-(delta+n)k`, 0<alpha<1, A>0, 0<=s<=1, delta+n>0; k>=0. At positive k, `k*=(s A/(delta+n))^(1/(1-alpha))` for s>0; output `A k^alpha`, consumption `(1-s) A k^alpha`. At s=0 steady k=0. At k=0 vector field non-Lipschitz for alpha<1, declare absorbing-zero convention for this model; never claim uniqueness without it. Use exact transformed solution for positive k, `z=k^(1-alpha)`, `z(t)=z*+(z0-z*) exp(-(1-alpha)(delta+n)t)` with `z*=sA/(delta+n)`; provide numerical comparison. For discrete law use separate model `k_{t+1}=((1-delta)k_t+s A k_t^alpha)/(1+n)` with 0<=delta<=1,n>=0; continuous parameters not silently substituted. Simple Keynesian teaching identity `Y=C0+c(Y-T)+I+G+NX`, 0<=c<1; `Y=(C0-cT+I+G+NX)/(1-c)` only in domain with nonnegative Y and declared autonomous components; distinguish comparative-static multiplier 1/(1-c) from causal evidence or dynamic stability. Optional adjustment recurrence `Y_{t+1}=a+cY_t`; fixed point, slope and convergence under |c|<1. Invalid corner must show infeasibility or explicitly different model.

### 4.5 Games

Payoff matrices A,B same m×n shape, finite, row and column maximizing respective payoff; strategy distributions nonnegative and sum to one within tolerance. Pure Nash cell where A[i,j] equals column maximum and B[i,j] equals row maximum (scale-aware tie tolerance explicitly recorded). Enumerate all m*n cells; independently brute-force unilateral deviations. No pure equilibrium is valid. Strict dominance comparisons must check all opponent pure strategies; weak dominance elimination can be order-dependent and is not a general equilibrium enumeration. Zero-sum B=-A only within declared tolerance; do not silently make approximately zero-sum game exact. Row maximin LP maximize v s.t. A^T p>=v, p>=0, sum p=1; column minimax minimize w s.t. A q<=w, q>=0,sum q=1; v,w free (payoffs may negative). Verify original payoff best-response gap `max(Aq)-min(p^T A)`, primal distributions and dual value; normalize no invalid distribution. Matching pennies A=[[1,-1],[-1,1]], B=-A: p=q=[.5,.5], value 0. General 2x2 interior mixing solve indifference equations separately; if denominator zero or probabilities outside open unit interval, return no interior candidate or degenerate set, never divide by zero. Validate all candidates using regrets `max(Aq)-p^TAq`, `max(p^TB)-p^TBq`. Enumerate pure and valid interior 2x2 candidates, but degenerate continuum reported as incomplete characterization. Advanced support enumeration restricted to nondegenerate finite games, cap support combinatorics; no global completeness in degenerate cases. Replicator dynamics later use simplex invariance, no silent clipping; Nash is a static condition, evolutionary stability distinct.

### 4.6 Econometric estimands and data transformations

Use a specified design matrix X of shape n×p, response y, row IDs, weights if supported, intercept policy, units and transformation registry. Initial OLS is unweighted, full-column-rank, n>p; rank threshold from SVD relative to singular scale, record condition number, no automatic column removal or ridge substitution. Obtain coefficients with QR/SVD-backed least squares (statsmodels adapter), never normal-equation inversion as computation. The mathematical oracle may use rational normal equations for tiny exact fixtures. Residual e=y-Xb, SSE=e^Te, degrees of freedom n-p, classical variance s²=SSE/(n-p). Classical covariance s²(X^TX)^-1 computed via stable factors, standard errors sqrt(diag), t intervals with t quantile. HC3 covariance `B X^T diag(e_i²/(1-h_i)²) X B`, B=(X^TX)^-1, h_i diagonal of projection. Reject leverage 1 for HC3 rather than invent finite errors. State whether t or normal reference distribution is used. Intercept is explicit, never automatically inferred from an imported column name. R²=1-SSE/SST for intercept models; SST=0 gives undefined, not 1 by convention. Without intercept use explicitly labeled uncentered statistic or omit. Adjusted R² only for supported intercept model. In-sample confidence bands for mean use x0^T Cov(b)x0; classical prediction interval adds s², do not report robust prediction interval from HC3 covariance alone. p-values do not measure probability of null or causal validity. Fitted coefficients, robust covariance, diagnostics and data lineage remain separate records. Tests include exact fit with s²=0 (zero SE, undefined t if zero/zero), rank deficiency, missing values, duplicated columns and large offsets. No default causal label; even perfect fit can be confounded. For model comparison report identical samples or explicit differing n; do not rank R² across different response scales or transformed targets without explaining.

Time series require monotonic unique period IDs and explicit frequency; integer indices for abstract time, ISO dates with period label for calendar time. Gaps are explicit; lag maps exact prior periods rather than previous row for regular calendar data. Never shuffle series train/test by default. Transformation fitting (scalers, imputation if later admitted) uses training partition only; causal data as-of joins use publication availability dates if supplied. In A–F simple returns/growth, differences, lagged columns, moving average with specified trailing window and minimum periods; no implicit centered smoothing. Advanced AR/VAR require stable model diagnostics, innovation and lag order definitions; forecasts report conditional model intervals and evaluation baseline. Data revisions include original raw bytes digest, import schema, drop/retain counts, source and license, transformation DAG; raw text formula cells exported as safe spreadsheet text or typed data, never executed. Numeric missing values may be dropped by explicit complete-case mask, with row IDs and counts. Do not silently coerce invalid cells into missing.

### 4.7 Distribution, inequality and experiment semantics

For nonnegative x with positive sum, unweighted Gini `sum_i sum_j |x_i-x_j|/(2 n sum_i x_i)`. Stable O(n log n) sorted formula `2 sum_i i*x_(i)/(n sum x) - (n+1)/n`, indices 1..n; use normalized scales to avoid overflow. No negative-wealth Gini by this formula, no zero-total value invented; for signed financial net worth report quantiles and debt/negative shares instead. Distinguish cash, disposable income, wealth proxy, market-valued net worth and accounting book value. CIVITAS metrics are read according to the engine's exact semantic version. Do not silently pool per-household with per-person values or compare historical metrics with changed definitions. Lorenz curve includes origin and endpoint; source population, weighting and tie treatment declared. Aggregate across stochastic replicate runs, not periods treated as independent samples. Matched-seed experiment estimates differences within a declared pair; matching seeds alone is not proof of identical initialization or random draws; check initial state hash if available and report coupling limits. Sample SD uses n-1; no SD for n=1. Monte Carlo SE=sample SD/sqrt(n) for independent replicate units. Paired t intervals rely on independent pairs and appropriate distribution assumptions, label model-run uncertainty not real-world confidence. Predefine estimand, horizon, seed list, stopping rule, contrasts and missing-run policy; a failed run is not zero. No adaptive cherry-picking of seeds. Report all attempts and denominator; if incomplete, suppress primary complete-design inference or label sensitivity with explicit subset. Simulated trajectories are conditional model observations, not empirical causal effects. For parameter sweeps, record exact coordinates and units, not only favorable cells. Sensitivity designs in K must define measures, prior/range, correlations and uncertainty.

## 5. Data, APIs and interoperability

### 5.1 Project and model schema

Normative JSON structure (example is valid conceptual contract; implementation must ship complete JSON Schema 2020-12 and runtime cross-field validation). `schema_version` governs migrations independently of app version. Stable identifier strings are opaque, not executable paths. Use UUID or restricted alphanumeric IDs. Hash content of canonical UTF-8 JSON with sorted keys, exact documented float serialization, no NaN, no duplicate keys; canonicalize negative zero consistently for identity if declared. Hash data payload bytes separately. Revision ID derives from content identity (excluding timestamp and revision field); lineage separately records parents. Do not equate hash with author authentication. Unknown fields rejected except versioned extension object ignored only if explicitly nonsemantic. No silent schema downgrade.

```json
{
  "schema_version": 1,
  "project_id": "market-study",
  "title": "Linear market with tax",
  "model": {"family":"linear_market", "parameters":{
    "a":100.0,"b":2.0,"c":20.0,"d":2.0,"tax":20.0},
    "units":{"quantity":"bundle","currency":"CU","period":"abstract"},
    "assumptions":["price-taking","linear schedules","no fixed costs"]},
  "datasets": [],
  "experiment": {"kind":"single","seeds":[42],"replicates":1,
    "limits":{"wall_seconds":60,"max_output_bytes":67108864},
    "observations":{"kind":"equilibrium"}},
  "views":[{"id":"market","kind":"market_curves","result_ref":"latest"}],
  "sources":[{"kind":"synthetic","description":"Analytic teaching fixture"}],
  "extensions":{}
}
```

Other families use discriminated unions: `consumer_cobb_douglas`, `consumer_leontief`, `consumer_substitutes`, `firm_quadratic`, `monopoly_linear`, `cournot_symmetric`, `leontief_io`, `solow_continuous`, `solow_discrete`, `keynesian_static`, `keynesian_adjustment`, `bimatrix`, `zero_sum`, `ols`, `time_transform`, `civitas_scenario`. Each parameter definition has type, default only where justified, allowed interval, units, validation and semantic version. A CIVITAS family holds an immutable raw scenario file hash, engine revision, capability set, steps and seed override. AetherEconomics may expose a typed scenario form generated from approved schema metadata but CIVITAS owns final validation; unsupported config keys fail. Never translate v0.2 field names into v0.1 by dropping them. Dataset descriptors: `{id, sha256, media_type, relative_path, row_count, columns:[{id,name,dtype,unit,nullable,role}], index:{kind,frequency}, sources, transformations}`. Strings and categorical levels stable; no object arrays in NPZ. Enforce file/row/column/byte caps before parsing; reject path traversal, archive bombs, unexpected encodings, duplicate headers; import UTF-8 CSV with explicit delimiter/decimal policy. BOM handled deliberately. `dtype` includes int64, float64, string, category, bool, period; null distinct from zero.

Result manifest schema: `schema_version, run_id, project_digest, input_hashes, family, model_contract_version, method, backend_version, seed_plan, time_basis, execution_status, qualification_status, diagnostics, observations, files[{relative_path,sha256,bytes,media_type}], started_utc, elapsed_seconds, environment, assumptions, warnings, parent_run`. Observations carry `{id,value,unit,kind,validity,reason,reference}`; null requires reason; integers beyond JS safe range encode as decimal strings with encoding tag. Result data format CSV with explicit column types or NPZ numeric arrays + metadata JSON, no pickle. External model references record repository commit plus actual package/wheel digest, executable path and runtime versions; a declared version string alone is not sufficient. Run status separate from result qualification (COMPLETE + VERIFIED_RESIDUALS, COMPLETE + EXPLORATORY, COMPLETE + INCOMPLETE_CHARACTERIZATION, FAILED etc.). A result may contain a valid null or partial diagnostic; never use partial data as a complete time series. Manifest written last, directory moved atomically on same filesystem; immutable run outputs never overwritten. Inspect hash before opening a run or exporting evidence. Do not assume hashes of unstable timings match. Checkpoint ownership remains with origin engine, not copied into internal state.

### 5.2 Public API

Python SDK (names and behavior normative; exact dataclass vs pydantic choice implementation detail):

```python
from aethereconomics import Project, ExperimentPlan, validate, run, compare, export
from aethereconomics.adapters.civitas import discover_engine, validate_scenario
project = Project.load("market.econ.json")
validated = validate(project)  # diagnostics, no compute / no external effects
result = run(validated, workspace="runs", limits={"wall_seconds":60})
comparison = compare([result], metric="quantity", align="strict")
export(result, format="svg", view="market", output="market.svg")
```

`Project.load` preserves immutable data; `validate` returns typed validated project or raises typed errors with field paths. `run` is synchronous SDK call, CLI and API share execution primitives; worker status polled for asynchronous UI. `compare` validates units, model/time semantics, estimand and sample alignment; never silently align mismatched series, interpolation explicit. `export` takes an existing destination only with explicit overwrite flag for presentation file, never raw evidence. `discover_engine(executable, expected_revision, expected_digest)` probes only user-approved executable in separate environment with timeout; use fixed argv and `shell=False`. Scenario validation supports approved pinned schema and actual engine invocation as final authority; if no standalone validation command exists, do not claim upstream validation until controlled run checks. Explicit run plan lists immutable revision, seeds, steps, limits and output. SDK accepts trusted in-process arrays only through validated copy; arbitrary callbacks excluded from project execution. Public versioned schema and API compatibility docs; no monkey patching of neighbor internals.

CLI commands, usable from installed package and both wrappers:

```text
aetherecon doctor [--json]
aetherecon examples list
aetherecon new --template linear-tax --out market.econ.json
aetherecon validate market.econ.json
aetherecon run market.econ.json --out runs/market
aetherecon compare runs/market runs/market2 --metric quantity --out comparison.json
aetherecon import-data local.csv --schema columns.json --out datasets/one
aetherecon civitas probe --engine /explicit/path/to/civitas --revision <pinned-sha>
aetherecon civitas import-run ./existing-run --out runs/imported
aetherecon civitas run --engine /explicit/path/to/civitas --scenario market.json --seed 42 --steps 24 --out runs/civitas
aetherecon civitas resume --engine /explicit/path/to/civitas --checkpoint runs/civitas/checkpoint.npz --steps 12 --out runs/resumed
aetherecon export runs/market --view market --format svg --out market.svg
aetherecon video runs/market --timeline timeline.json --out video.mp4
aetherecon serve --workspace workspace --port 8776
```

CLI exit 0 only for successful requested operation (valid result may include explicitly undefined derived metrics), 2 invalid input, 3 unsupported/dependency, 4 numerical or engine failure, 5 limits/canceled, 6 integrity; consistent JSON error envelope and human stderr. `doctor` returns nonzero for required dependency unavailable, optional features listed separately. `serve` loopback by default, reject non-loopback binding for initial release; do not disclose local filesystem in errors. HTTP `/api/v1/capabilities`, `/examples`, `/projects` POST and GET by ID, `/projects/{id}/revisions` POST with expected revision, `/datasets` POST bounded upload, `/validate` POST, `/jobs` POST with revision and plan, `/jobs/{id}` GET, `/jobs/{id}/cancel` POST, `/runs/{id}` GET, `/runs/{id}/view/{view}` GET, `/runs/{id}/export` POST, `/artifacts/{id}` GET. No arbitrary path in API. Job creation idempotency key binds payload digest; duplicate same request returns prior ID, mismatched digest conflict 409. Revision conflict 409, invalid field 422, capability unavailable 409/503 with reason, unexpected error 500 sanitized. All mutable routes require session capability, origin/host checks, restrictive CORS, content-type and body limits; avoid serving untrusted SVG scripts. Browser uses same validated SDK. API project IDs cannot escape workspace. No arbitrary subprocess arguments, commands, environment overrides or executable upload over API.

### 5.3 CIVITAS adapter — normative separate-engine boundary

Supported core target is `85d9671978df6ce40a58e895aee5cb1d2a938a58` (v0.1.0). Build a wheel from reviewed pinned source in a separate venv, store digest in a user-approved local engine registry. No install or download at runtime. Use path-resolved executable, compare exact registry digest and installed distribution metadata, record source revision based on verified build manifest (don't infer from `--version`, which need not exist). CLI supports `run --scenario <path> --steps N --seed S --output <new dir>`, `resume --checkpoint <path> --steps N --output <new dir>`, `suite --scenarios ... --seeds ... --steps ... --output ...`. Use per-seed run invocations rather than relying on suite folder naming; reject duplicate seeds and scenario IDs. Child process cwd isolated, absolute paths and allowlisted argv, stdout/stderr bounded and preserved. No `shell=True`. Keep engine output unchanged, wrap with independent AetherEconomics manifest. Parse `config.json`, `metrics.csv`, `journals.jsonl`, `metadata.json`, `checkpoint.npz`, optional `transactions.jsonl`, `experiments.sqlite3`; optional or version-specific files detected by capability and explicit schema. Treat SQLite as read-only, preferably parse only known tables if needed, not arbitrary SQL. Preserve original bytes and record parse version. Missing mandatory outputs, malformed rows, duplicated periods, nonfinite metrics, mismatched config/seed/step count, accounting residual violations or timeout mean run cannot be marked qualified. Zero steps handled explicitly according to observed engine behavior; no fabricated rows. A resumed run starts at actual recorded step, retains origin run/hash, only stitches contiguous periods under same compatible model and units; never overwrite checkpoint. NPZ inspection uses `allow_pickle=False`, validates archive names/sizes and refuses unsupported format; actual restoration delegated to engine. Checkpoint from an unknown revision is import-only unless verified compatible.

CIVITAS model contract: time unit abstract period; household demand per sector bundle per household; wages not skill-dependent in baseline; skill affects output; no issuance, currency exact cents; resource logistic zero absorbing; cash Gini not net-worth Gini. v0.1 baseline accounting discrepancy columns must equal zero as defined in source, not a floating tolerance. Verify exact integer parse and sign; when trace off, do not claim per-account audit. Comparison between v0.1 and v0.2 requires mapped definitions, not mere same header. v0.2 adapter initially in J gated to `77eed02ff5071e1914bb7403c3f181d7d248f3d3` or later explicitly qualified pin. Its features are experimental even if wrapper tests pass. Explicitly display no full current CI, no verified combined 268-test claim, no empirical calibration. Inspect combined source and rerun full upstream tests from an isolated checkout; run adapter smoke across Windows/Ubuntu and verify scenario/checkpoint compatibility. If upstream gates fail, J remains PARTIAL/FAILED and cannot silently fall back to v0.1 while reporting v0.2. Read-only archival import of v0.2 results remains allowed with source and capability warnings; active execution feature enabled only on successful qualification. Do not modify, fork, merge or publish CIVITAS from this handoff. Upstream changes require separate authorization/session. Full economic liquidation reform is upstream scope, not a blocker for standalone Economics or v0.1 read-only analysis. For v0.2 stable promotion require explicit upstream release gate, separately authorized. Do not hide current instability behind a UI.

### 5.4 Neutral Aether exchange

`aether.exchange.economic-results.v1` includes producer, software revision, schema, dataset descriptors, source hashes, time and currency basis, estimands, semantic metric IDs, provenance and file manifest. AetherGrid receives CSV + schema, exact integer cents as decimal strings, no raw executable model. AetherStatistics receives tables with declared analysis units, grouping, paired seed keys, missingness and transformation lineage; advanced inference delegated only after adapter admission. AetherOptimization receives typed objective/constraint definitions with units, solution domain and proof/residual obligations; not a Python callback in portable file. AetherMathStudio receives sampled function curves, axes, timeline and annotation payload as a proposed neutral scene format; no claim of native compatibility without actual round-trip. AetherScholar receives evidence packet: claim scope (synthetic/empirical/analytic), assumptions, model equations, reference IDs, reproducibility manifest and data license; no fabricated quotations. AetherGraph receives input–output or trade-network edge weights with explicit direction and economic units; no inference of causality from edges. AetherAtlas geographic views only when locations/CRS and source verified; no geographic inference from CIVITAS synthetic regional labels. AetherNumerics future service owns general numerical routines; use current scientific dependencies until native contract verified. All adapters optional, absent backend yields unsupported status without blocking core.

## 6. Studio and scientific visual quality

Local browser 3-pane layout: left model/gallery and experiment navigator; center linked scientific views; right inspector with input units, parameter domains, assumptions, run settings, diagnostic badges. Bottom collapsible job timeline and numeric tables. Desktop 1280×800 target, usable at 1024×768; keyboard navigation, focus visible, contrast WCAG AA as target, no color-only states, scalable labels. Light/dark scientific themes, restrained accents, accessible diverging maps centered at zero where warranted, sequential scales for magnitudes, no deceptive 3D bars. Typography system: title 20–24, section 14–16, axes/legend 11–13 CSS px minimum at HD. Export scales separate from UI. All charts link table selection to actual records; selection highlights not mutation. Invalid edits inline, preserve last valid result with stale badge; rerun explicit. Undo/redo revision-aware. A play button animates existing output; run starts worker. Single model comparison views use common scales or explicit independent axes, never unlabeled dual y-axis. Uncertainty bands only when result contains defined uncertainty; distinguish sample SD, confidence interval, prediction interval and Monte Carlo variation. Missing data gaps rather than zero-fill. Show all failed seeds count and reason. No in-browser financial projections invented by interpolation. Time-index labels display abstract period versus calendar date.

Visual modes: market demand/supply, equilibrium point/tax wedge and labeled surplus polygons; budget line/indifference curves with feasible region; cost/revenue/profit and oligopoly reaction lines; growth transition/phase arrows/steady state; IO Sankey only for nonnegative coherent flows, otherwise signed matrix and table; payoff heatmaps with best-response markers, mixed simplex for 2×2, trajectory only recorded; residual/fitted, QQ, coefficient intervals, actual/forecast with split line; CIVITAS small multiples for employment, production, resources, cash distribution and ledger discrepancy, seed ensemble ribbons with defined quantiles; Lorenz with equal line and units; trade networks with directed edge and legend, no implying geographic truth. Chart geometry derives from authoritative results, not manually drawn results. Deterministic axes domains and explicit limits; no clipping important outliers without annotation. A chart inspector shows original value and unit; scientific plot spec versioned, contains dataset and selected rows, transforms, axes scale, legend, annotations, renderer version. Matplotlib Agg/SVG is canonical publication renderer, browser consumes same plot data; semantic parity rather than exact raster equality across font engines. Bundle fonts only with verified redistribution license. Export SVG sanitize external references and scripts, PNG metadata and DPI; CSV safe for spreadsheet import, separate raw machine data if sanitization modifies display values; JSON/NPZ complete numeric data. MP4 external FFmpeg fixed argv, even dimensions, exact frame count/time base, no audio requirement; ffprobe verifies codec, duration tolerance <= one frame, frame count and dimensions. Frame timeline maps integer frame to model state or explicit visual interpolation; labels indicate interpolated between observations, not a new economic measurement. Render 16:9 1920×1080, 9:16 1080×1920, draft 960×540; 24/30 fps. Bounded queue, staging and manifest, PNG frame fallback without FFmpeg. Use actual screenshots and exported assets in README; no mockups labeled actual. Visual acceptance includes semantic label/series assertions, nonblank images, clipping checks for each theme/ratio and human inspection on release contact sheet; pixel equality only within pinned environment and stable fonts. No requirement for Blender or WebGL.

### 6.1 Editable demonstration registry (minimum A–F)

| ID | Model | Editing controls and expected evidence |
|---|---|---|
| linear-tax | Competitive market | a,b,c,d,t; q=15 and DWL=50 default fixture |
| market-no-trade | Corner | a<=c+t; no fabricated price, all flows zero |
| price-ceiling | Explicit efficient ration | price, allocation rule; excess demand separate |
| cobb-douglas | Consumer | p, income, alpha; budget identity |
| leontief-choice | Complements | coefficients and price; kink solution |
| perfect-substitutes | Choice set | equal utility-per-money tie, continuum |
| firm-cost | Quadratic cost | p,c,k,F; optimum and sunk-cost label |
| monopoly | Linear monopoly | a,b,c,k; MR=MC interior |
| cournot | Symmetric firms | n,a,b,c; best-response residual |
| input-output | Two-sector requirements | A,d; x=[100,100], productive guard |
| solow | Continuous growth | s,A,alpha,delta,n,k0; analytic trajectory |
| keynesian | Teaching model | C0,c,T,I,G,NX; fixed point, multiplier label |
| matching-pennies | Zero-sum | payoff entries; p=q=.5, zero value |
| coordination | Bimatrix | multiple pure candidates, mixed support diagnostics |
| ols-synthetic | Regression | local bundled deterministic data, design and covariance choices |
| growth-series | Period transforms | missing/zero cases; exact lag mapping |
| civitas-market | Optional engine | pin, scenario, seeds/steps; full source metrics and ledger |
| civitas-compare | Optional engine | four baseline scenarios, paired seed design and failure counts |

Every example distributed as editable JSON and required synthetic data, with model notes and reference expectations. Optional CIVITAS examples use reviewed pinned scenarios or user-supplied local sources; do not invent upstream config fields. If dependency absent, example can be inspected but run disabled. A–F release requires CI proving the installed pinned adapter runs both examples; core release without upstream runtime must still open and inspect all other examples. No dataset downloads on startup. Advanced examples in relevant campaigns are additional, not part of initial gate.

## 7. Campaign execution graph — 60 mandatory individually specified packages

Implement only A–F in initial session. Each package starts OPEN. The listed direct dependencies are mandatory; transitive dependencies follow automatically. No forward prerequisites in initial release. Every package must add its own implementation, tests, evidence record and documentation, not simply create files. Scope branches and test impacted surfaces before full candidate qualification. Use small independent review batches, retain failed counterexamples and invalidate downstream evidence after relevant changes. For each acceptance criterion record observed command, environment, exact revision, result, artifact hash and reviewer/oracle identity. All criteria below are prospective application tests, not executed results in this handoff.

### Campaign A — Foundation and scientific contracts

#### A1 — Package and dependency qualification

**Dependencies:** None.

**Implementation requirements:** Create the installable src-layout package, Python entry point, dependency groups, per-platform lock generation and reproducible development bootstrap. Select tested versions rather than latest guesses; separate optional CIVITAS and video dependencies. Define capability registry entries for each initial model family and fail absent optional backends without import failure.

**Deliverables:** pyproject, requirements locks, LICENSE/NOTICE draft, package initialization, doctor registry, install skeleton.

**Acceptance criteria:** Build wheel and install into clean Python 3.11 and 3.12 environments; import SDK without CIVITAS, network or FFmpeg; doctor returns actual installed versions; compare lock inventory with package metadata and reject unresolved mandatory license.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### A2 — Typed economic contracts

**Dependencies:** A1.

**Implementation requirements:** Implement discriminated model schemas, units, time basis, finite numeric domains, explicit null reason and semantic metric IDs. Enforce integer seed and steps, positive price and denominator domains, matrix shape and size caps, unknown field rejection. Distinguish percentages, ratios, currency, flow and stock; no implicit annualization.

**Deliverables:** contracts/, project and model schemas, validation error map, documentation of domains.

**Acceptance criteria:** Validate all 18 gallery schema examples when E5 is available; initially valid analytic fixtures for each family; reject bool-as-number, NaN, duplicate JSON keys, negative prices, bad payoff shapes and unsupported model fields; roundtrip unit tags unchanged.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### A3 — Immutable project and data storage

**Dependencies:** A1,A2.

**Implementation requirements:** Implement canonical project hashing, revision parents, optimistic save, raw dataset hash, atomic writes and safe relative artifact resolver. Store schema version independent of package; implement explicit migration registry with unknown-version refusal. Bound bytes, row count and JSON depth; protect NPZ read against pickle and archive traversal. Separate user edits from frozen execution state.

**Deliverables:** project/, schemas/project.json and dataset.json, recovery and migration tests.

**Acceptance criteria:** Identical canonical content hashes equal across insertion orders; change a parameter changes digest; stale save rejected; interrupted write preserves old revision; path traversal and duplicate keys fail; corrupt manifest cannot appear as complete; original files unchanged.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### A4 — SDK and execution registry

**Dependencies:** A2,A3.

**Implementation requirements:** Define Project, ExperimentPlan, validated family registry and run/compare/export public interfaces. Implement typed error outcomes and synchronous computation entry point; no UI-specific model code. Registry explicitly lists supported methods, budgets and versions, with absent optional backend error. Freeze input arrays before dispatch and preserve model assumptions in result records.

**Deliverables:** sdk.py, execution/registry.py, typed result objects and schemas.

**Acceptance criteria:** Mock-free end-to-end analytic fixture through SDK; invalid and unsupported family errors distinct; mutation after validation cannot alter submitted digest; verify result records contain method, units and model contract version. API parity subsequently checked F2.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### A5 — Worker isolation and result integrity

**Dependencies:** A3,A4.

**Implementation requirements:** Implement Windows spawn-compatible process jobs, bounded event queues, cancellation and staging publication; specify deadline and memory preflight, process-tree termination for external commands, monotonic event ordering and atomic manifest. No retries that change scientific parameters. Separate complete, failed and canceled execution from qualification states.

**Deliverables:** execution/jobs.py, manifest builder, job states, recovery procedure.

**Acceptance criteria:** Kill worker mid-write and confirm no complete manifest; deadline and cancel tested on real worker; repeat same job key yields same ID or conflict for changed input; old revision completion cannot overwrite latest; bounded logs and output enforced.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

### Campaign B — Microeconomic laboratory

#### B1 — Competitive market equilibrium

**Dependencies:** A2,A4.

**Implementation requirements:** Implement inverse linear demand/supply, interior and no-trade regimes, quantity, buyer/seller prices, signed elasticities, surplus integrals and zero-tax baseline. Use explicit corner status for no trade, null prices and elasticities; calculate using stable algebra and reject unsupported negative price domain. Include curve sampling over valid nonnegative domain.

**Deliverables:** models/market.py, analytic fixtures, plot data series.

**Acceptance criteria:** Tax fixture q=15,pb=70,ps=50,CS=PS=225,R=300,DWL=50; no-trade q=0 and null prices; sweep nonnegative taxes confirms nonincreasing q and W; residual and area checks on 100 seeded feasible schedules.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### B2 — Price controls and rationing

**Dependencies:** B1.

**Implementation requirements:** Implement fixed ceiling/floor teaching scenarios as constrained-price, not automatic clearing; report attempted demand and offered supply separately from actual trade. Allow only explicit efficient-rationing case for surplus integrals, exclude policy with unspecified allocation from welfare totals. No government surplus purchases unless modeled. Regime indicates binding versus nonbinding and counterfactual.

**Deliverables:** models/controls.py, allocation rule schema, chart overlays.

**Acceptance criteria:** For a=100,b=2,c=20,d=2 ceiling 40, demand=30 supply=10 trade=10; no government purchases; nonbinding ceiling 80 returns original q=20; unspecified rationing yields undefined welfare; never negative quantities.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### B3 — Consumer choice and demand

**Dependencies:** A2,A4.

**Implementation requirements:** Implement Cobb–Douglas, Leontief and linear substitutes with typed prices/income and preference coefficients. Return allocations and expenditure residual; zero income and tied substitutes have explicit statuses. Use log utility for numerical stability; support utility contours within model domains, not interpersonal welfare comparisons. Keep tie set as interval description.

**Deliverables:** models/consumer.py, budget and utility plot spec, oracle fixtures.

**Acceptance criteria:** Cobb–Douglas I=120,p=[2,4],alpha=.5 gives [30,15]; Leontief coefficients [1,2], I=100,p=[2,4] gives [10,20]; equal substitutes preserve continuum; no MRS at zero; compare random positive cases with feasible grid oracle.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### B4 — Firm cost and monopoly

**Dependencies:** A2,A4.

**Implementation requirements:** Implement quadratic total and marginal cost, price-taking operation, sunk vs avoidable fixed cost mode, linear-demand monopoly candidate and corner. Derive revenue/profit and record feasible domain; no profit-to-wealth reinterpretation. Avoid optimizing over negative quantity or price. Use direct closed form and independent bounded objective reference.

**Deliverables:** models/firm.py, cost and revenue diagrams, tests.

**Acceptance criteria:** For F=10,c=20,k=2,p=40, q=10, profit=90; monopoly a=100,b=2,c=20,k=0 gives q=20,p=60 (allow k=0 only monopoly); p<c yields q=0; compare candidates with dense grid and bounded scalar minimization.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### B5 — Symmetric Cournot and micro comparisons

**Dependencies:** B1,B3,B4.

**Implementation requirements:** Implement symmetric constant marginal cost n-firm competition and best-response residual, finite n cap; monopoly at n=1 and competitive limit as n grows. Include micro counterfactual comparison retaining assumptions and units, not policy rankings. Test comparative statics and corner. Store individual and total output separately.

**Deliverables:** models/competition.py, micro comparison report and scientific tests.

**Acceptance criteria:** For a=100,b=2,c=20,n=3, q_i=10,total=30,p=40; unilateral best response matches every firm; a<=c yields zero; n=1 equals constant-MC monopoly; 100 n values show monotone total q bounded by competitive q.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

### Campaign C — Macroeconomics and strategic interaction

#### C1 — Leontief production requirements

**Dependencies:** A2,A4.

**Implementation requirements:** Implement column-oriented IO matrices, named sectors, nonnegative coefficients/final demand, spectral radius estimate, stable linear solve, residual and conditioning. Refuse nonproductive or numerically ambiguous cases rather than display negative supply. Export gross requirements and direct/indirect decomposition; physical versus monetary valuation explicit.

**Deliverables:** models/input_output.py, matrix table, flow chart input.

**Acceptance criteria:** A=[[.2,.1],[.3,.2]],d=[70,50] produces [100,100]; permutation invariance; A=I rejected; rho close to 1 reported; nonnegative productive random matrices compared to convergent Neumann sums; zero final demand remains zero.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### C2 — Growth and dynamic equilibrium

**Dependencies:** A2,A4.

**Implementation requirements:** Implement continuous Solow using analytic transformed solution and optional numerical solve; separate discrete model and time units. Handle s=0 and k=0 absorbing convention, positivity, steady state and convergence diagnostics. Sample actual observation times. Distinguish per-worker output from aggregate output; do not infer welfare from saving.

**Deliverables:** models/growth.py, phase and trajectory series, fixtures.

**Acceptance criteria:** For A=1,s=.2,alpha=.5,delta+n=.1, k*=4, k0=1 yields k(t)=(2-exp(-.05t))²; compare SciPy integration at fixed times with 1e-8 scaled tolerance; zero absorbing and s=0 exponential decay; discrete fixed point tested separately.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### C3 — Macro accounts and transformations

**Dependencies:** C1,A2.

**Implementation requirements:** Implement declared expenditure identity, nominal/real deflation, growth and log-growth, stock-flow reconciliation and simple Keynesian static and adjustment model. No implicit causality or GDP synthesis from unlike goods. Store denominator and base period metadata. Report undefined rates when denominator zero and invalid negative equilibrium.

**Deliverables:** models/macro.py, macro account tables and transformation fixtures.

**Acceptance criteria:** Y=C+I+G+NX example 100+20+30-10=140; index 125 base100 converts 250 nominal to 200 real; Keynesian a=20,c=.8 gives 100, recurrence converges; zero denominator null, mismatched period or currency rejected.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### C4 — Finite games and pure equilibria

**Dependencies:** A2,A4.

**Implementation requirements:** Implement bimatrix validation, pure best responses, pure Nash enumeration and strict dominance with explicit tie tolerance. Retain all strategies and explain no-pure-equilibrium result; no automatic deletion via weak dominance. Compute expected payoffs from supplied valid distributions. Render matrix markers with correct row/column direction.

**Deliverables:** games/bimatrix.py, payoff schema, best-response tables.

**Acceptance criteria:** Exhaustively enumerate 2x2 integer payoff matrices in {-1,0,1} for both players (6561 games) against independent deviation oracle; coordination has two pure equilibria; matching pennies none; permuting strategies maps results; invalid simplex rejected.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### C5 — Zero-sum and bounded mixed games

**Dependencies:** C4.

**Implementation requirements:** Use two HiGHS LPs with free value variables for zero-sum; verify simplex and maximin gap. Implement general 2x2 interior indifference candidate only when denominators finite nonzero and probabilities strictly interior, report regret. Degenerate cases yield incomplete characterization, not invented uniqueness. Return raw solver status and verified gap.

**Deliverables:** games/minimax.py, mixed candidate records, fixtures.

**Acceptance criteria:** Matching pennies value zero,p=q=[.5,.5]; all-negative matrix verifies free v; non-zero-sum input rejected by zero-sum route; Battle of Sexes A=[[2,0],[0,1]], B=[[1,0],[0,2]] gives p=[2/3,1/3], q=[1/3,2/3]; compare random small zero-sum games via primal/dual gap <=1e-8 scaled.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

### Campaign D — Econometrics and CIVITAS integration

#### D1 — Dataset import and design matrices

**Dependencies:** A2,A3,A4.

**Implementation requirements:** Implement local bounded CSV import, column schema, row IDs, explicit intercept and categorical encoding policy (initial numeric only unless declared one-hot reference), missingness mask, train/test period handling. Report original and kept n, singular values/rank and condition estimate. No silent type coercion, automatic feature deletion or imputation.

**Deliverables:** data/importer.py, econometrics/design.py, synthetic data files.

**Acceptance criteria:** Duplicate columns rejected when rank deficient; null and invalid tokens distinguished; row ID mask exactly reproduced; duplicate period keys fail; formula-injection-safe export preserves raw numeric data; large-offset test exposes condition warning.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### D2 — OLS and covariance inference

**Dependencies:** D1,A4.

**Implementation requirements:** Use statsmodels OLS and stable rank validation; classical and HC3 covariance with explicit reference distribution. Implement fit, coefficient table, residuals, confidence intervals, classical mean/prediction intervals, R² with constant response handling, leverage and influence diagnostics. Do not equate significance with causality. Preserve full design and row lineage.

**Deliverables:** econometrics/ols.py, diagnostic records, plots and reference tests.

**Acceptance criteria:** x=[0,1,2,3], y=[1,3,4,8] with intercept yields beta=[.7,2.2], SSE=1.8; compare rational oracle and direct HC3 formula; rank deficient and n<=p rejected; zero-variance response R² null; leverage-one HC3 refused; CI labels and units checked.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### D3 — Time series and evaluation transforms

**Dependencies:** D1,C3.

**Implementation requirements:** Implement exact calendar/abstract period lag mapping, simple and log growth, differences, trailing moving average, explicit split. No interpolation or lookahead; gaps and zero denominators yield reasons. Add naïve last-value and seasonal-naïve when period present, forecast score only on aligned heldout observations; no learned time-series estimator until G.

**Deliverables:** econometrics/timeseries.py, split and alignment manifest.

**Acceptance criteria:** For periods 1,2,4 values 10,20,40, lag1 at 4 null, not 20; trailing mean never uses future values; train/test overlap rejected; MAE/RMSE checked on hand-computed vector; missing observations excluded only with recorded mask.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### D4 — Pinned CIVITAS v0.1 execution

**Dependencies:** A3,A5.

**Implementation requirements:** Implement local engine registry and version/digest verification, fixed argv run/resume subprocess, explicit scenario import and engine-owned validation. Pin main revision 85d9671... exact full SHA in section 5.3; build separate local venv, no network on execution. Preserve engine output bytes, bounded logs, cancellation and immutable run origin. Do not duplicate its rules.

**Deliverables:** adapters/civitas.py, install/probe guide, pinned upstream fixture and subprocess tests.

**Acceptance criteria:** Actually install pinned engine in CI on Windows/Ubuntu and execute 2 seeds × 4 steps on small scenario; compare direct CLI output to wrapper excluding timing/path; compare uninterrupted versus resumed metric sequence; wrong digest, unsupported version, timeout fail; no writes to upstream checkout.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### D5 — CIVITAS import, comparison and accounting

**Dependencies:** D4,D1.

**Implementation requirements:** Parse mandatory manifests, metrics, journal and optional trace, exact integer cents with explicit versioned metrics. Validate seed, config, period continuity, required residuals and provenance. Import existing run read-only; compute paired comparison at fixed horizon and report failure count. Do not claim granular audit without trace or turn wealth proxy into wealth.

**Deliverables:** adapters/civitas_artifacts.py, metrics registry, comparison SDK and fixtures.

**Acceptance criteria:** Corrupt hash, duplicated period, missing metric, nonzero required discrepancy, incompatible model/time basis fail qualification; int >2^53 preserved through JSON transport; pair differences match manual calculations; import byte hashes unchanged; no seed pairing implied without declared coupling.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

### Campaign E — Interactive workstation and publishing

#### E1 — Workbench shell and project editing

**Dependencies:** A3,A5,B5,C5,D2,D3,D5.

**Implementation requirements:** Implement local FastAPI endpoints, bundled static workbench with family forms, dataset import, revision history, job lifecycle, validation and capability states. No JavaScript computation of authoritative economic results. Add CSRF/origin/host checks and bounded payload. Preserve last valid output while edits invalidate current result.

**Deliverables:** studio/api.py, static assets, API schema, browser smoke tests.

**Acceptance criteria:** Browser creates, edits, validates, executes and saves market and OLS; stale revision conflict visible; cancellation works; absent CIVITAS disables run but opens examples; remote origin/malicious path rejected; no CDN requests.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### E2 — Linked scientific views

**Dependencies:** E1,B2,B3,B4,C1,C2,C4,C5,D2,D3,D5.

**Implementation requirements:** Implement market polygons, consumer contours, firm curves, growth/phase and IO matrix, game heatmap, OLS residual/coefficient and time-series plots, CIVITAS multi-panel metrics with linked data table. Explicit units, source and diagnostics, no smoothing by default. Share versioned plot specs with static exporter.

**Deliverables:** rendering/plot_spec.py, studio chart components and semantic tests.

**Acceptance criteria:** Every chart corresponds to actual result fields and units; tax areas and points correct; no-trade and undefined metrics visibly distinct; missing data gap, multi-equilibrium markers and failed seeds visible; browser keyboard selection maps correct source rows.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### E3 — Publication-quality still exports

**Dependencies:** E2.

**Implementation requirements:** Implement Matplotlib Agg and SVG renderer consuming same plot spec; light/dark themes, legends, annotation, source notes, axis labels, safe SVG and PNG metadata. Export CSV, JSON, NPZ with schemas; preserve raw data and distinguish sanitized spreadsheet presentation. No external fonts or images fetched at runtime.

**Deliverables:** rendering/static.py, export API and gallery contact sheet.

**Acceptance criteria:** Render all initial plot families in two themes, inspect nonblank and unclipped output; parse SVG labels, series and bounds; read CSV/NPZ/JSON back and compare numerical values; zero/null distinction retained; unsafe SVG inputs rejected.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### E4 — Animation and video

**Dependencies:** E3,A5.

**Implementation requirements:** Implement frame-indexed timeline, actual observations and explicit visual-only interpolation, camera/view transitions and captions. Render PNG frames headlessly and optional MP4 via ffmpeg fixed argv. Support landscape and portrait, 24/30 fps and bounded frame counts. Missing FFmpeg gives actionable unsupported result without losing frames.

**Deliverables:** rendering/timeline.py, video.py, demo timelines and video manifest.

**Acceptance criteria:** Render 48 frames from growth trajectory and 24 from market parameter sweep; compare first/last data hashes and frame indices; ffprobe verifies dimensions, codec and duration within one frame; no unrecorded economic state; interrupted render cannot publish complete video.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### E5 — Editable scientific gallery

**Dependencies:** E1,E2,E3,E4.

**Implementation requirements:** Ship 18 editable examples in section 6.1, with local dataset/notes, expected results, model provenance and default views. Include neutral synthetic data and separate CIVITAS examples cloned from approved source. Gallery edit and rerun creates new revision; no fixed screenshots posing as experiment output.

**Deliverables:** examples/, data licenses, gallery index, curated tutorial and browser tests.

**Acceptance criteria:** All 16 non-CIVITAS examples run from installed wheel; 2 CIVITAS examples run with qualified optional adapter; edited parameter changes actual output; every example has model assumptions, unit tags and reference value/status; sample exports and animation are actual engine products.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

### Campaign F — Initial release qualification

#### F1 — Native install and offline operation

**Dependencies:** A1,E5.

**Implementation requirements:** Complete Windows PowerShell and Ubuntu shell scripts, local venv wrappers, wheelhouse instructions and native OS dependency locks. Separate browser-test deps and optional ffmpeg/CIVITAS paths; no auto-download at run time. Installers never overwrite user project files or system interpreter.

**Deliverables:** install.sh, install.ps1, wrappers, install/doctor docs, wheel and locks.

**Acceptance criteria:** Clean Windows/Ubuntu × Python3.11/3.12 installs and doctor; documented paths work from non-root cwd; network-denied core demo and pinned CIVITAS wheel smoke; no GPU or Node required; optional missing dependency behavior demonstrated.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### F2 — API/CLI/SDK parity and exchange

**Dependencies:** A4,D5,E5,F1.

**Implementation requirements:** Finalize CLI exits, SDK packaging, OpenAPI and neutral exchange formats. Exercise Grid/Scholar/MathStudio/Statistics handoff without assuming actual consuming API. Use data hashes, semantic metric IDs, units, licensing and synthetic tags. No modifications to neighbor repos.

**Deliverables:** CLI, schemas/exchange.json, API contract tests, sample exchange bundles.

**Acceptance criteria:** Same project via CLI/SDK/API yields equal normalized numeric results and input digest; error codes consistent; exchange validates and reimports independent parser; large cents exact; optional native adapters unverified until real roundtrip.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### F3 — Mathematical assurance and adversarial CI

**Dependencies:** B5,C3,C5,D2,D3,D5,E4,F1,F2.

**Implementation requirements:** Implement analytic fixtures and independent oracles, property tests, adversarial numeric, schema, process and lifecycle cases. Preserve counterexample seeds. Native matrix includes unit/integration, wheel install, browser and optional CIVITAS smoke; no weakening via skips. Distinguish source-level reference checks in this handoff from executed application tests.

**Deliverables:** tests/, .github/workflows/ci.yml, evidence ledger and reproducible commands.

**Acceptance criteria:** All hard A–F contracts mapped to tests; executable reference fixture groups reproduced; seeded property cases and full 2x2 enumeration pass; no nonzero balance residual ignored; CI head-specific outcomes recorded; unsupported optional platform not represented as pass.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### F4 — Performance, licenses and documentation

**Dependencies:** F1,F2,F3.

**Implementation requirements:** Benchmark validated core workloads with fixed inputs, warmups, raw repeats, peak memory and machine metadata. Compare same semantics and limits against direct SciPy/statsmodels/CIVITAS CLI; report wrapper overhead not claimed superiority. Produce SBOM, notices, provenance, README actual screenshots and method limits.

**Deliverables:** benchmarks/, THIRD_PARTY.md, release notes, README, raw benchmark manifest.

**Acceptance criteria:** Run workloads in section 8 and publish medians/dispersion with actual measurements; check output parity before timing; inspect license transitive closure and dataset rights; no fabricated benchmark or mock screenshot; document unmet targets.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### F5 — Initial release gate

**Dependencies:** F1,F2,F3,F4.

**Implementation requirements:** Review every A–F requirement, exact source revision and evidence ancestry; independently re-run critical oracle and native install checks. Freeze release candidate artifact and retain known limitations, failure reproducers and compatibility matrix. Preserve G–L as open advanced scope. Do not merge or tag without authority.

**Deliverables:** release ledger, CI artifact links, qualification report and successor checkpoint.

**Acceptance criteria:** All 30 initial packages reachable, hard evidence VERIFIED or explicit user-accepted deviation; no unexplained failures; core and adapter capability statuses correct; benchmark targets measured; release label only if CI matches candidate, otherwise PARTIAL with next action.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

### Campaign G — Advanced econometrics

#### G1 — Advanced regression and robust time-series covariance

**Dependencies:** F5.

**Implementation requirements:** Extend statsmodels adapter with WLS for explicitly positive analytic weights, HC0–HC3, HAC Newey–West with declared lag/kernel and reference distribution, influence measures and residual diagnostics. Do not equate frequency, probability and precision weights. Reject unsupported cluster covariance and nonunique design. Keep all original OLS metrics stable.

**Deliverables:** econometrics/robust.py, weighting and covariance contracts, diagnostics view.

**Acceptance criteria:** WLS coefficients match transformed least squares; unit weights reproduce OLS; HAC lag zero matches defined HC0 convention with correction disabled; lag and order recorded; finite-sample and leverage edge cases tested independently.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### G2 — Time-series modeling and backtesting

**Dependencies:** G1,D3.

**Implementation requirements:** Add bounded AR(p), VAR and ARIMA adapter using statsmodels; stationary/invertible assumptions and lag selection only on training data. Provide residual autocorrelation, root diagnostics, forecast intervals and expanding-window evaluation against naive baseline. No claim forecast is externally valid or trading strategy profitable.

**Deliverables:** econometrics/forecast.py, time-series model schemas and backtest plans.

**Acceptance criteria:** Simulated AR(1) with phi=.6 recovers within predeclared Monte Carlo tolerance; AR coefficient outside stationarity reported; rolling origins never consume future data; score identical heldout rows; failed fit recorded not silently replaced.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### G3 — Panel and instrumental-variable models

**Dependencies:** G1,D1.

**Implementation requirements:** Qualify linearmodels optional adapter for entity fixed effects and 2SLS; define panel entity/time uniqueness, within variation, rank and instruments. Display identification assumptions, weak-instrument warnings, clustered covariance limits, no automatic causal label. Use synthetic data with known generating process and no personal identifiers.

**Deliverables:** econometrics/panel.py, iv.py, identification record and tests.

**Acceptance criteria:** Within estimator agrees with dummy-variable OLS on balanced fixture; 2SLS matches independent projection formula; duplicate panel keys rejected; zero first-stage rank rejected; weak instruments flagged without fabricated causal confidence.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### G4 — Price indices and economic data alignment

**Dependencies:** G1,D3,C3.

**Implementation requirements:** Implement Laspeyres, Paasche, Fisher and chain-linked indices with explicit base weights, matching products and positive price denominators. Do not impute entry/exit goods without declared methodology. Add as-of joins, revision vintages and seasonal aggregation with explicit stock/flow rules; preserve missingness and index base.

**Deliverables:** data/indices.py, vintage alignment and aggregation contracts.

**Acceptance criteria:** Identical prices produce index 1; uniform price multiplication k produces k for all indexes; Fisher equals geometric mean; changing composition flagged; future publication dates excluded; flow sum versus stock end value tested.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### G5 — Econometric experiment and uncertainty suite

**Dependencies:** G1,G2,G3,G4.

**Implementation requirements:** Integrate robust inference and model comparison across declared estimands, bootstrap by valid replicate/cluster units where implemented, predeclared resampling and heldout evaluation. Delegate generic inference to AetherStatistics only after API qualification; statsmodels reference remains. Include multiple-testing correction with declared family; no post-hoc p-value hunting.

**Deliverables:** econometrics/experiments.py, comparison UI, G evidence package.

**Acceptance criteria:** Fixed seed resampling reproducible within lock; cluster bootstrap retains whole groups; comparison rejects different target/units unless explicit; Holm adjustment verified manually; synthetic calibration checks and complete heldout metrics recorded.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

### Campaign H — Advanced microeconomics and games

#### H1 — Nonlinear markets and constrained consumer duality

**Dependencies:** F5,B5.

**Implementation requirements:** Add approved monotone nonlinear demand/supply families, bracketed root with existence/regime checks, Hicksian expenditure minimization for Cobb–Douglas and Slutsky decomposition. Reuse SciPy and optionally AetherOptimization; no generic unverified convexity assertion. Report corner and discontinuity explicitly.

**Deliverables:** models/nonlinear_market.py, consumer_dual.py, residual and decomposition tests.

**Acceptance criteria:** Linear case matches B1; positive Cobb–Douglas expenditure at reference utility reproduces budget; compensated demand homogeneity and Slutsky identity numerically checked away from corners; discontinuous unsupported schedule rejected.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### H2 — Asymmetric oligopoly and market equilibrium

**Dependencies:** H1,B5.

**Implementation requirements:** Implement bounded asymmetric Cournot with nonnegative quantities and capacities; solve complementarity or convex potential only for supported linear demand and convex quadratic costs. Verify unilateral best responses in original units, active bounds and existence conditions. Do not claim general Bertrand equilibrium or uniqueness without proof.

**Deliverables:** models/oligopoly.py, reaction curves, solver evidence.

**Acceptance criteria:** Symmetric case equals B5; high-cost firm inactive; compare tiny grids and independent optimization; best-response regret <= scaled tolerance; invalid cost curvature refused; solver time limit does not certify equilibrium.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### H3 — General finite two-player games

**Dependencies:** F5,C5.

**Implementation requirements:** Qualify Nashpy or QuantEcon support enumeration on bounded nondegenerate games, retain strategy order and independently verify regret. Enumerate pure solutions separately; label degenerate sets incomplete. Allow explicit support budget and time limit, record returned candidates and excluded characterization.

**Deliverables:** games/support.py, support metadata and gallery.

**Acceptance criteria:** Nondegenerate 2x2 candidates agree with C5; 3x3 rock-paper-scissors uniform equilibrium; rectangular games supported; degenerate all-zero game reports continuum/incomplete not finite exhaustive set; every candidate passes simplex and regret checks.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### H4 — Repeated, evolutionary and cooperative games

**Dependencies:** H3.

**Implementation requirements:** Implement bounded repeated payoff evaluation for declared fixed strategies and horizon/discount; replicator dynamics for symmetric games on simplex; cooperative transferable-utility games with exact small Shapley enumeration and core feasibility LP. No claim repeated strategy is optimal or evolutionary simulation proves stability.

**Deliverables:** games/dynamics.py, cooperative.py, trajectory views.

**Acceptance criteria:** Constant per-period payoff matches geometric sum including discount=1 finite horizon; symmetric equal-payoff replicator stationary; simplex conservation and positivity tests; Shapley efficiency and symmetry on small games; infeasible core status demonstrated.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### H5 — Microeconomic and game research qualification

**Dependencies:** H1,H2,H3,H4.

**Implementation requirements:** Create reproducible comparison suite for consumer duality, capacity competition, game equilibria and dynamics; compare solver families and preserve regimes. Export parameter maps only for valid cells and show ambiguity/multiplicity. Add advanced gallery and mathematical proofs or explicitly limited oracle claims.

**Deliverables:** research/micro_games/, H test ledger and views.

**Acceptance criteria:** Analytic and differential fixtures for each admitted family; discontinuity and degeneracy adversaries; no unsupported completeness claim; exact input and output hashes for all advanced examples; all H gates pass independently before H capabilities enabled.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

### Campaign I — Dynamic macroeconomics and equilibrium

#### I1 — Dynamic programming and Markov models

**Dependencies:** F5,C2.

**Implementation requirements:** Implement finite discounted MDP/value iteration with stochastic row matrices, gamma in [0,1), bounded reward, termination and Bellman residual. Reuse QuantEcon if qualified. Record policy ties and finite horizon separately; no inference of preferences. Bound iterations based on contraction only for declared model.

**Deliverables:** models/dynamic_programming.py, Markov inspector and policy tables.

**Acceptance criteria:** One-state reward r=2,gamma=.9 yields 20; two-state analytic policy evaluation agrees with solve; residual/(1-gamma) bound checked; invalid transition sums and gamma=1 infinite horizon rejected; ties retained.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### I2 — Intertemporal saving and growth

**Dependencies:** I1,C2.

**Implementation requirements:** Implement discrete-grid deterministic growth/saving example with resource budget, nonnegative consumption, explicit utility domain, feasible action set and boundary diagnostics. Use finite-grid Bellman solution, compare grid refinements and disclose truncation; no automatic continuous optimum claim.

**Deliverables:** models/intertemporal.py, policy/value curves and refinement experiment.

**Acceptance criteria:** Known finite grid enumeration matches Bellman solution; infeasible consumption rejected; gamma and horizon conventions checked; refinements reported rather than guaranteed monotonic convergence; policy feasible for each state.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### I3 — Stock-flow-consistent macro model

**Dependencies:** F5,C3.

**Implementation requirements:** Implement bounded three-sector household/firm/government teaching model with explicit transaction-flow matrix, opening and closing balances, flows and valuation adjustments. Exact integer cents for ledger fixture or documented float residual for analytic model; no hidden money creation. Distinguish accounting identity and behavioral law. Not a second CIVITAS ABM.

**Deliverables:** models/sfc.py, transaction matrix and balance dashboard.

**Acceptance criteria:** Each transfer debits/credits same amount; row/column and sector balances reconcile; deliberate missing transaction fails; valuation change not counted as cash; no GDP inference from internal transfers; source and stock/flow units explicit.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### I4 — General equilibrium and input-output extensions

**Dependencies:** I2,I3,C1,H1.

**Implementation requirements:** Implement bounded exchange economy with positive endowments and Cobb–Douglas preferences, declared numeraire, root solve on positive prices, market clearing and Walras residual. Add IO price dual and productive guards, optional constrained allocation via AetherOptimization. Do not claim general equilibrium existence for unsupported preferences.

**Deliverables:** models/exchange_equilibrium.py, io_extensions.py, diagnostics.

**Acceptance criteria:** Two identical agents with equal endowments and alpha=.5 yield price ratio1; verify aggregate excess demand and budget identities; rescaling numeraire leaves allocation unchanged; IO p^Td=v^Tx fixture; near-singular and corner unsupported conditions explicit.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### I5 — Macro research and model comparison

**Dependencies:** I1,I2,I3,I4.

**Implementation requirements:** Build dynamic macro laboratory with actual trajectories, comparative-static versus dynamic results and calibration boundaries. Use parameter sweeps, equilibrium continuation with branch labels, explicit instability conditions and grid refinement. Optional external Dynare/QuantEcon bridge only if compatible, never claim full DSGE support.

**Deliverables:** research/macro/, advanced macro gallery, model comparison panels.

**Acceptance criteria:** All admitted equilibrium residuals pass independent oracle; grid and horizon changes reported; unstable recurrence not marked converged; inconsistent period conversions rejected; export reproducible model-specific results with no empirical forecast claims.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

### Campaign J — CIVITAS research edition

#### J1 — CIVITAS v0.2 admission and evidence reconciliation

**Dependencies:** F5,D4,D5.

**Implementation requirements:** Read exact dev source pin 77eed02... and checkpoint, verify source/wheel digest, run entire combined upstream suite in isolated checkout without modifications, report historical 260 and 255 tests separately. Validate capability and schema versions; keep stable main default. If failure or no platform support, adapter stays disabled, archive inspection still allowed.

**Deliverables:** adapters/civitas_v02.py, engine qualification ledger and platform evidence.

**Acceptance criteria:** Actual combined tests and Windows/Ubuntu smoke tied to pin; no fabricated 268 count; full result and failure logs; wrong version/digest rejected; no upstream writes; experimental status never promoted by wrapper success.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### J2 — Capital, savings, credit and historical-cost visualization

**Dependencies:** J1,D5.

**Implementation requirements:** Map actual v0.2 metric definitions and event streams: cash, savings, capital units/basis, principal claims/liabilities, current earnings proxy and book equity. Preserve exact integers and separately label monetary versus noncash events. Use engine audit outputs, do not implement a replacement ledger or reinterpret defaults.

**Deliverables:** adapters/civitas_v02_metrics.py, linked financial/physical dashboards.

**Acceptance criteria:** Import real pinned engine artifacts; reconcile loan principal roll-forward, exact paired accounts and capital changes; trace-off cannot claim account audit; old metric names mapped by version; corrupted noncash default event detected by qualification check or explicitly marked unaudited.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### J3 — World Genesis and lifecycle research interface

**Dependencies:** J1,J2.

**Implementation requirements:** Expose approved genesis plan and verify-world commands, preserve source plans and checkpoints; use balance-sheet command, lifecycle event inspection and explicit firm re-entry semantics. No new incorporation or salvage market invented. Surface zero-salvage and creditor-protection assumptions, capability warning and engine constraints.

**Deliverables:** studio/civitas_genesis views, plan import/export and event inspection.

**Acceptance criteria:** Run actual genesis/verify-world and reproduce checkpoint; tampered hash refused; actual lifecycle event chart maps fixed firm ID; missing command disables control; no labels implying new legal firm or stable insolvency law; raw source unchanged.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### J4 — Agent economy experiments and archived research

**Dependencies:** J2,J3,G5.

**Implementation requirements:** Support paired seed plans, treatment cells, horizon, replicate-level estimands and immutable experiment manifests. Import archived CIVITAS research outputs with hashes and exact source version; avoid claims of independent runs when only reading archives. Compare price/hiring, capital and resource regimes without normative ranking.

**Deliverables:** research/civitas/, experiment runner and archive inspector.

**Acceptance criteria:** Run small actual factorial smoke and verify all seed-cell attempts; paired differences independently recomputed; incompatible initial state/coupling flagged; failed cell not zero; archive source preserved; no empirical claims from synthetic output.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### J5 — CIVITAS integration release gate

**Dependencies:** J1,J2,J3,J4.

**Implementation requirements:** Review exact engine and adapter combinations, original output parity, version-specific semantics, cancellation and reproducibility. Stable v0.1 and experimental v0.2 coexist in independent environments; no upgrade or upstream merge. Document remaining CIVITAS gates (salvage, genuine entry, overflow and CI) and preserve optional fallback only through explicit user choice.

**Deliverables:** adapter compatibility matrix, qualification report, J end-to-end examples.

**Acceptance criteria:** Both supported pins independently tested where capability admitted; no silent cross-version execution; known upstream failure blocks affected capability, not unrelated core; import-only path works for unqualified artifacts; verify original repos unchanged.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

### Campaign K — Research orchestration and ecosystem integration

#### K1 — Policy experiment design and uncertainty

**Dependencies:** F5,G5,H5,I5.

**Implementation requirements:** Implement model-conditional counterfactual plans with explicit intervention, baseline, fixed assumptions, outcome/estimand, horizon, replicate design, and failure policy. Support sensitivity grids and Latin hypercube through SciPy with seed. No automatic normative choice or real-world policy recommendation.

**Deliverables:** research/design.py, experiment plan schema, comparison panels.

**Acceptance criteria:** Complete design coverage checked; deterministic plan replay; paired seeds and independent units correctly labeled; changing outcome after run produces new analysis revision; all missing cells visible; sensitivity summary matches hand fixture.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### K2 — Model calibration and economic identification

**Dependencies:** K1,G5.

**Implementation requirements:** Fit supported benign synthetic economic models using least squares or likelihood with declared objective, bounds, noise assumptions and holdout. Use AetherOptimization when qualified, otherwise SciPy; report parameter correlation, rank, profile or local uncertainty only when justified. Do not claim inferred mechanisms from observational fit.

**Deliverables:** research/calibration.py, fit evidence, objective diagnostics.

**Acceptance criteria:** Recover known synthetic linear parameters within tolerance; nonidentifiable two-parameter model flagged by Jacobian rank; heldout excluded from fit; residual and bound checks; failed convergence cannot be marked calibrated; original dataset immutable.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### K3 — Trade and production-network integration

**Dependencies:** K1,I4.

**Implementation requirements:** Export IO and trade graphs to neutral AetherGraph format; compute directed edge weights, direct/indirect requirements and concentration metrics with denominator scope. Use actual graph backend only after contract tests, no network-specific clone. Geography requires verified coordinates and separate Atlas adapter.

**Deliverables:** adapters/graph.py, exchange schemas, network plots.

**Acceptance criteria:** Permutation maps edge IDs and values; graph weights reproduce original A matrix orientation; zero total shares null; no invented geography for regional labels; actual adapter optional absent gives neutral export; data provenance retained.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### K4 — Scholar, Grid, Statistics and Optimization exchange

**Dependencies:** K1,K2,K3,F2.

**Implementation requirements:** Qualify actual neighboring SDK versions if available, maintain neutral formats and independent parsers otherwise. Export scholarly evidence with source references, model-derived claim scope and complete numeric tables; no citation hallucination. Exchange optimizer constraints/solutions and stats estimands with semantic checks. No repo modification.

**Deliverables:** adapters/ecosystem.py, integration contract tests and version matrix.

**Acceptance criteria:** Round-trip neutral bundles independently; reject mismatched currency/time/metric version; verify imported solution residuals against original problem; preserve row IDs and missingness; native adapters only marked verified with observed compatibility evidence.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### K5 — Advanced scientific authoring and comparison

**Dependencies:** K1,K2,K3,K4,E4.

**Implementation requirements:** Add multi-panel report templates, linked sensitivity heatmaps, strategic/game and macro narratives, frame-addressed scenario comparisons and reproducible export bundles. Uncertainty type and experimental status shown on every figure; no animation of unobserved mechanism. Include editable advanced examples and actual evidence screenshots.

**Deliverables:** rendering/reports.py, advanced gallery, video projects and source manifest.

**Acceptance criteria:** Create actual multi-panel report and 30s animation on admitted models; all captions tied to data rows; incomplete cells visibly distinct; semantic figure/table parity and ffprobe checks; no invented data or empirical conclusions.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

### Campaign L — Scalability and advanced qualification

#### L1 — Scalable data and experiment execution

**Dependencies:** F5,K1.

**Implementation requirements:** Profile data ingestion and experiment runner, introduce bounded chunking, optional Parquet and process scheduling only with measurable need. Preserve exact IDs, units, result order and seed partition. Prevent oversized matrix allocation and nested BLAS oversubscription. No mandatory distributed framework.

**Deliverables:** execution/batch.py, data/chunked.py, resource contracts.

**Acceptance criteria:** Chunked and reference outputs equal for integer data, tolerance for floats; deterministic seed IDs across worker counts; resource budget enforced before allocation; actual peak RSS recorded; interrupted batch resumes only validated shards.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### L2 — Optional acceleration and solver interoperability

**Dependencies:** L1,K4.

**Implementation requirements:** Profile supported numeric bottlenecks before selecting Numba/CuPy or other GPU path; no GPU for small OLS/LP by default. Require CPU reference, explicit precision, transfer cost and resource limits; qualify only supported domain. Optional external backend must not alter model semantics or evidence classification.

**Deliverables:** adapters/acceleration.py, benchmark and differential harness.

**Acceptance criteria:** CPU always works without optional libs; accelerated path matches numerical and regime statuses on adversarial cases; include end-to-end transfer overhead; no speedup claim without raw measured data; if no justified workload, document N/A and preserve CPU reference.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### L3 — Reproducible research archive and recovery

**Dependencies:** L1,K5,J5.

**Implementation requirements:** Implement portable signed-off (hash manifest, not cryptographic authorship) experiment bundle, atomic shards, resume with input/engine/seed and code identity verification. Preserve raw runs and rejected hypotheses; do not merge divergent histories by latest timestamp. Support schema migration with backup, no pickle.

**Deliverables:** research/archive.py, migrations, replay CLI and failure recovery docs.

**Acceptance criteria:** Tampered hash, wrong pin, mixed dataset and duplicate seed refused; interrupted shard rerun yields equivalent normalized results; backup/restore verified; old versions readable or actionable migration; no evidence supersession without lineage.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### L4 — Advanced performance and supply-chain review

**Dependencies:** L1,L2,L3.

**Implementation requirements:** Run benchmark matrix for admitted workloads including import/compute/export, CIVITAS adapter overhead, optional backend and large experiments. Measure CPU, memory, process and artifact size; compare equal outputs. Review locks, license obligations, optional packages, external engine provenance and dataset rights. Document limits of portability.

**Deliverables:** benchmarks/advanced/, SBOM, notices and operations report.

**Acceptance criteria:** Raw repeat timings with environment and hashes; no unqualified performance extrapolation; same tolerances across competitors; licenses checked per artifact; clean native install and offline tests with admitted extras; no mandatory cloud or GPU.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

#### L5 — Integrated advanced qualification and successor handoff

**Dependencies:** G5,H5,I5,J5,K5,L1,L2,L3,L4.

**Implementation requirements:** Audit every A–L requirement, evidence and dependency closure; ensure optional failures isolated and clearly represented, no weakening baseline. Re-execute independent core scientific references, CIVITAS integration only for admitted pins, advanced native/browser/export tests. Prepare frozen candidate and explicit next research priorities; do not claim empirical validity.

**Deliverables:** final release ledger, integrated CI links, artifact manifests, advanced execution checkpoint.

**Acceptance criteria:** All 60 packages reachable; each hard applicable gate observed VERIFIED or explicit user-accepted deviation; unavailable upstream gates remain unverified and block corresponding advanced completion; no fabricated CI; report exact head, open risks and next action, do not alter neighbor repositories.

**Evidence status:** OPEN; run scoped tests and preserve concrete artifacts; failure invalidates dependent gates.

## 8. Implementation operations and assurance

### 8.1 Build, install, run and recover

Target initial release version 1.0.0 only after F5. During implementation use a pre-release version such as 0.1.0.dev0, and do not conflate package metadata with qualification. The package console command is `aetherecon`. `install.sh` uses POSIX-compatible shell, resolves its directory, checks Python 3.11/3.12, creates `.venv` without modifying system Python, installs from a tested lock, then installs local package without uncontrolled dependency resolution. `install.ps1` resolves `$PSScriptRoot`, detects `py -3.12`/`py -3.11` or configured interpreter, validates version, creates `.venv`, executes pip and propagates failures. Never change global execution policy or request elevation. Both support explicit wheelhouse path and `--no-index`; verify lock hashes before installation. Lock requirements must cover transitive wheels; use platform-specific hashed lock or documented exact wheel manifest, not an unpinned editable install for release. Local development may use editable install with constraints. Wrappers resolve their own root and forward args verbatim; preserve nonzero exit status. On Windows call `&` with argument array; never build PowerShell command string from user input. Ubuntu venv dependency may be installed by user; no automatic sudo.

Document these exact natural invocations and test them from a different cwd:

```bash
# Ubuntu, from repository root
bash install.sh
./aetherecon.sh doctor
./aetherecon.sh new --template linear-tax --out workspace/market.econ.json
./aetherecon.sh run workspace/market.econ.json --out workspace/runs/market
./aetherecon.sh export workspace/runs/market --view market --format svg --out workspace/market.svg
./aetherecon.sh serve --workspace workspace --port 8776
```

```powershell
# Windows, from repository root
powershell -ExecutionPolicy Bypass -File .\install.ps1
.\aetherecon.ps1 doctor
.\aetherecon.ps1 new --template linear-tax --out workspace\market.econ.json
.\aetherecon.ps1 run workspace\market.econ.json --out workspace\runs\market
.\aetherecon.ps1 export workspace\runs\market --view market --format svg --out workspace\market.svg
.\aetherecon.ps1 serve --workspace workspace --port 8776
```

PowerShell invocation uses per-process bypass only. Browser opens local address; no browser auto-start required; no background daemon after user shutdown. Install FFmpeg separately from trusted source and configure PATH; doctor must validate both ffmpeg and ffprobe. For core offline install, prepare wheelhouse on connected matching platform with exact resolved dependencies and project wheel; copy manifest and wheels; installer verifies every artifact before install. Install optional CIVITAS in separate environment from reviewed pinned source: clone `ProjectCivitas` manually, checkout exact detached revision, inspect license, build wheel with pinned build tools, hash and install to separate venv. Record upstream commit and actual installed distribution and wheel digest in adapter registry. This is future implementation procedure, not performed during handoff. No default dependency on a Git branch or moving tag; no hidden network during probe/run. CI tests exact command line. Do not fetch any optional engine on startup. If package version differs, refuse registration unless explicitly qualified. Data, config, results, jobs and research are user-owned; update software without deleting workspaces. Interrupted runs preserve temporary diagnostics; recovery tool validates hashes, refuses mixed results and only resumes through verified origin engine. Backups and migration operate on copies, never destructive by default.

### 8.2 Sprint plan and CI

Implementation day 1 target: A1–A5 then B/C in independent scoped branches, D1–D3, D4/D5 using pinned v0.1 with direct and wrapped smoke. Day 2 target E1–E5 and F1–F5, with integrated native tests and visual evidence. Parallelizable domain work may be split only after A contracts fixed; avoid concurrent edits to shared registry without explicit integration. Scope test each subcampaign and maintain causal ledger. F3 native matrix Python3.11/3.12 × Windows/Ubuntu; test wheel not only source tree, run actual CLI commands, core offline network-denied mode, browser Chromium smoke, optional pinned CIVITAS lane and FFmpeg lane. Browser automation can use Playwright installed only in test environment; runtime uses existing browser. Use bounded artifact upload, fail on missing mandatory evidence, no blanket continue-on-error. Run complete matrix at candidate revision, after any relevant fixes rerun invalidated gates. Cross-platform floating results use declared tolerances, exact integer cents use equality; record BLAS and threads. Record precise revision and command for every observed pass. Unit tests alone do not satisfy install/browser/engine gates. No target CI result was observed during specification.

Scientific verification strategy: derive analytic solutions where possible; use exact rational oracle for tiny examples, direct integration for surplus, exhaustive finite enumeration for games, independent primal/dual LP residuals, numerical versus closed form growth, independently formed covariance matrix, sorted versus pairwise inequality. Reject circular tests that call production helper to derive expected values. Test scale and permutation metamorphisms; unit changes require explicit conversion and equivalent result. Property cases include zero income/trade, ties, singular matrices, collinearity, negative payoffs, ill-conditioned fits, unsupported covariance, time gaps, duplicate seeds, large integers, zero denominators, null values, cancellation, path traversal, corrupt hashes and unknown upstream versions. Preserve failing seeds and minimized witnesses. Fixed thresholds stated before measuring; if tolerance is wrong, record scientific justification and independent verification, never loosen for convenience. For finite stochastic tests define independent replicate unit, deterministic seed schedule, variance bounds and distributional assumptions. Tests of synthetic models are not empirical validation. No peer review or independent external assurance is claimed.

### 8.3 Performance budgets (targets, not measurements)

Reference qualification profile: report CPU model, cores, RAM, OS, Python, BLAS, threads, versions, thermal/power mode, wheel and source hashes. A suggested ordinary 4-core x86-64 CPU, 8GB RAM; not guaranteed. Avoid timing small kernels with inadequate timer resolution. Run three warmups and ten measured repeats (at least five for long runs), preserve each sample, median, p95 as empirical sample quantile, memory peak and output size. Report cold import and warm run separately, include I/O/render when claim is end-to-end. Validate equality and status before timing; direct library baselines include same validation or report wrapper overhead separately. No speed claim from analytic reference harness.

| Workload | Proposed budget on disclosed reference machine | Baseline / scientific gate |
|---|---|---|
| Market 10,000 parameter points | <2 s kernel, <128 MiB extra | direct NumPy, same corner results |
| IO dense 100 sectors, productive matrix | <2 s | SciPy direct solve; residual/conditioning identical |
| OLS 100,000 rows × 20 predictors | <5 s fit, <512 MiB extra | statsmodels direct OLS same covariance and design |
| 2×2 games × 1,000 pure evaluations | <2 s | vectorized maxima and same ties |
| zero-sum 20×20 | <2 s | direct HiGHS dual pair, same tolerance |
| local dataset import 100,000×10 | <5 s, <512 MiB extra | pandas same types/validation scope |
| CIVITAS 10,000 agents × 24 periods | report observed engine and wrapper separately; wrapper <= max(2s,20% direct wall) target | exact pinned CLI same scenario/seed/trace; don't impose unmeasured upstream throughput |
| 1080p static figure | <2 s warm per view | same figure, labels and data |
| 240 1080p animation frames | report actual render and encode, <2 GiB peak target | same plot/frame count, no skipping |

Resource admission uses conservative limits: initial dataset max 256 MiB raw, 1,000,000 rows, 128 columns subject to smaller worker budget; dense matrix max 2,000×2,000, games max 100×100 for pure, advanced supports much smaller based on combinatorics; max 1,000 seeds per plan, default 10, worker concurrency default 1, configurable cap 4 with memory budget; default wall 60s for small local computations, explicit larger budget for CIVITAS or rendering; cap output and frame count, preflight matrix products and frame storage. These are design limits, not performance certifications. Never silently subsample, truncate, change precision or skip seeds to fit budget. Resource limit returns actionable status. Advanced scaling only on qualified workloads; profile before GPU or parallelization; retain exact CPU path. Native optional backend absence is not a reason to block unrelated methods.

### 8.4 Licensing, provenance and evidence ledger

Proposed original license Apache-2.0 subject to owner's existing repository policy. Preserve MIT license and copyright for CIVITAS if code/wheel distributed; preferably require separately installed upstream wheel. Verify exact upstream license files and all transitive binary components for each shipped wheel, JS library, font and FFmpeg distribution. No license declaration based solely on memory. Produce SPDX/CycloneDX SBOM plus THIRD_PARTY.md and NOTICE; record source URL, exact version, hash, license, modifications and redistribution obligations. Incompatible or unresolved optional dependency may be separately user-installed only after evaluating obligations; process boundary alone is not legal clearance. Dataset rights are separate: every bundled synthetic fixture generated in repository with documented algorithm/seed/license; user data never redistributed automatically. External datasets only explicitly acquired with license, version, raw hash, release date and source. No paid API or network service required. No embedded secrets; local environment paths and logs sanitized when publishing. Telemetry off by default; no cloud transfer. No claim of comprehensive security certification.

Each package evidence record includes ID, contract IDs, status, source SHA, parent revision and branch, exact command, runtime/dependency versions, scope, oracle provenance, observed outputs and hash, acceptance predicate, blockers, invalidation triggers. Use `VERIFIED` only for actually observed evidence; `PARTIAL` when incomplete; `UNVERIFIED` when unavailable; `FAILED` when contrary evidence; `N/A` only with explicit rationale. Reference fixture calculations here are not application evidence. A failed gate must retain reproducer, diagnose earliest invalidated contract, repair only affected surface and rerun descendants. Three same-cause failed repair cycles without changed premise stop and report blocker. Preserve user-approved deviations explicitly rather than hiding them. No strong SOTA, commercial or empirical validity claim. No automatic push, merge, tag, release or change to other projects without user authority. In the actual implementation session follow explicit repository authorization and host controls.

## 9. Agent operating instructions — complete proposed files

### AGENTS.md

```markdown
# AetherEconomics engineering contract

## Scope and authority
Work only in this repository unless the user separately authorizes another. Read current main, branch, CI and existing instructions before changes. This is a local-first CPU scientific economics workstation, not a financial or political decision engine. Preserve CIVITAS as an independent repository and external engine. Do not modify its source, merge its branches or claim upstream release qualification. Initial release A–F, advanced G–L. Read Master Implementation Handoff and current evidence ledger; reconcile branch ancestry and supersession before resuming. No framework modifications.

## Build and test
Python 3.11/3.12 native Windows/Ubuntu. Use local venv, approved dependency locks and bundled assets. Commands: bash install.sh / PowerShell install.ps1, aetherecon doctor, aetherecon examples list, aetherecon run, aetherecon serve. Use pytest scoped to affected module, then full native release matrix at candidate. Run installed wheel and real CLI/browser/exports. No mandatory GPU, Blender, cloud, account, LLM or network. Never download or execute dependencies automatically at runtime. FFmpeg and CIVITAS optional external capabilities, qualify explicitly.

## Scientific invariants
Typed finite inputs, units and period basis; distinct stocks/flows, prices, ratios and currency; exact cents for CIVITAS. Null and zero distinct. Do not silently clamp, round, impute, alter schema, remove rank-deficient columns or substitute models. Record model regime, assumptions, numerical method, residuals, backend status and provenance. Market no-trade has no unique transaction price. Utility ordinal; economic model output is not empirical proof. Solver success is not equilibrium or optimality certificate; independently check feasibility/regret/residuals. OLS significance not causality. Paired seeds not necessarily identical random draws. No unlabelled welfare rankings or forecasts. Keep original results and all failed attempts; no fabricated benchmark, screenshot, test or CI claim.

## Architecture
UI/CLI/SDK share validated core and typed result schemas. Versioned immutable projects and datasets, atomic run manifests, bounded process execution. No arbitrary Python/JS expressions or shell input. Explicit local executable registry, fixed argv, pinned engine wheel digest. CIVITAS stable v0.1 main revision 85d9671978df6ce40a58e895aee5cb1d2a938a58; experimental v0.2 candidate 77eed02ff5071e1914bb7403c3f181d7d248f3d3 only after independent qualification. Do not confuse historical test counts with combined current execution. Preserve engine output bytes and checkpoint ownership. Neutral ecosystem adapters, never assume native compatibility from handoff. Core scientific libraries rather than duplicate solvers. No mandatory Node build.

## Verification and release
Maintain per-package requirement/evidence ledger, dependency graph, observed revision, command, environment, output hashes, counterexamples and open blockers. Independently validate analytic fixtures, exhaustive small games, minimax residuals, covariance, time alignment, exact accounting, and stochastic replicate semantics. Adversarial tests: invalid/nonfinite/oversized input, singular matrices, degenerate games, zero-trade, missingness, duplicate seeds, cancellation, corrupted output, path traversal and incompatible engine versions. Keep old evidence scoped to its exact premise. Scoped tests during development, full native CI before release, do not weaken gates or suppress failing tests. No placeholders. If blocked mark exact scope and continue unaffected work; no fake PASS. Record actual numerical and visual artifacts. Performance target not measurement. License and data provenance per artifact. No push/merge/release unless authorized. A–F gate F5, A–L gate L5.
```

### CLAUDE.md

```markdown
# AetherEconomics session instructions

AGENTS.md and the Master Implementation Handoff define the engineering requirements. Start with current repository head, branch, existing tests, CI and evidence ledger; do not re-read entire historical experiment archives without a specific reason. Recover only current relevant state, preserve previously qualified behavior, and avoid resurrection of superseded requirements. No repository mutation outside this project. Execute assigned campaign scope, no unrelated redesign.

Use core-code-first: typed economic model and tests, then SDK/API, then UI/export and native qualification. Use SciPy, NumPy, statsmodels and approved libraries rather than reimplement mature algorithms. CIVITAS is an optional pinned external engine; never duplicate its agent logic or alter the upstream repository. v0.1 is default candidate; v0.2 is experimental and needs full combined tests and native adapter qualification. Do not claim 268 combined tests passed from historical counts. Failed engine capability remains disabled, not silently mapped to older semantics.

Scientific contract: explicit units, regimes, provenance, null status, numerical tolerance and uncertainty. No hidden model substitutions, no automatic causal or empirical claim. Check independent reference formulas and original-model residuals. Scientific visuals derive from actual computation, not fabricated images or interpolation disguised as observation. Preserve exact integer accounting and immutable inputs. No network/GPU/cloud/Blender required. Run scoped tests, record real evidence; full native CI once integrated and after relevant failures. Fix root causes, not symptoms. No placeholders, artificial benchmark wins or skipped acceptance. Output concise progress, exact files/branch/commit, tests run and observed status, unresolved gates and next action. Use no consequential external action absent user authorization.
```

## 10. Executed numerical reference harness and audit

The following standalone script was executed in the handoff environment. It checks the specification's expected mathematical quantities and library behaviors, not the future implementation. The library comparison is not independent external certification; independent formulas and brute-force enumeration provide alternative mathematical representations where practical. The CIVITAS creditor-cap check is an arithmetic toy based on the observed source contract, not execution of CIVITAS. QuantEcon and linearmodels were not installed; no advanced backend, upstream integration, browser, installation, benchmark or CI is claimed. Preserve this script under `tests/fixtures/reference_economics.py` or equivalent; write separate production-path tests against these values. The test implementation must not import future production calculations to construct expected outputs.

```python
import sys, platform, itertools, math
from fractions import Fraction as F
import numpy as np
import scipy
from scipy.integrate import solve_ivp
from scipy.optimize import linprog, minimize_scalar
import statsmodels.api as sm
import statsmodels
import nashpy

checks=[]
def check(name, actual, expected=True, tol=1e-9):
    if isinstance(expected,(bool,np.bool_)):
        assert bool(actual)==bool(expected),(name,actual,expected)
    else:
        np.testing.assert_allclose(actual,expected,rtol=tol,atol=tol,err_msg=name)
    checks.append(name)
    print(f'{len(checks):02d} PASS {name}')

# Closed-form market plus independent area integration via polynomial primitives.
a,b,c,d,t=100.,2.,20.,2.,20.
q0=(a-c)/(b+d); q=(a-c-t)/(b+d)
pb=a-b*q; ps=c+d*q
cs=b*q*q/2; pss=d*q*q/2; rev=t*q
w=lambda z:(a-c)*z-(b+d)*z*z/2
check('market quantity, prices, surplus and DWL',[q0,q,pb,ps,cs,pss,rev,cs+pss+rev,w(q0)-w(q)],[20,15,70,50,225,225,300,750,50])
check('no trade and tax monotonicity', np.all(np.diff(np.maximum(0,(a-c-np.arange(0,101))/(b+d)))<=0))
check('ceiling rationing quantities',[max(0,(a-40)/b),max(0,(40-c)/d),min((a-40)/b,(40-c)/d)],[30,10,10])
rng=np.random.default_rng(42)
for _ in range(100):
    a,c,b,d,t=rng.uniform(1,100,5);q=max(0,(a-c-t)/(b+d));q0=max(0,(a-c)/(b+d))
    assert 0<=q<=q0 and (a-c)*q-(b+d)*q*q/2<=(a-c)*q0-(b+d)*q0*q0/2+1e-8
    if q>0: assert abs((a-b*q)-(c+d*q)-t)<1e-9
check('100 randomized market welfare and wedge identities',True)
I=120.; px,py=2.,4.; alpha=.5
x,y=alpha*I/px,(1-alpha)*I/py
check('Cobb Douglas closed form',[x,y,px*x+py*y],[30,15,120])
r=minimize_scalar(lambda z:-(z**alpha*((I-px*z)/py)**(1-alpha)),bounds=(0,I/px),method='bounded')
check('Cobb Douglas independent scalar optimum',r.x,x,tol=1e-5)
I=100.; u=I/(2+4*2)
check('Leontief complement choice',[u,2*u],[10,20])
check('perfect substitutes tied utility per currency',2/2==4/4)
q=(40-20)/2
check('quadratic firm quantity and profit',[q,40*q-(10+20*q+q*q)],[10,90])
r=minimize_scalar(lambda q:-(100-2*q)*q+20*q,bounds=(0,50),method='bounded')
check('monopoly independent bounded optimum',[r.x,100-2*r.x],[20,60],tol=1e-7)
qi=80/(2*(3+1)); Q=3*qi
check('Cournot best response and market price',[qi,Q,100-2*Q,(100-20-2*(Q-qi))/4],[10,30,40,10])
check('Cournot limit monotonicity',np.all(np.diff([80*n/(2*(n+1)) for n in range(1,101)])>0))
A=np.array([[.2,.1],[.3,.2]]); dem=np.array([70.,50.]); sol=np.linalg.solve(np.eye(2)-A,dem)
check('IO requirements',sol,[100,100])
term=dem.copy(); series=term.copy()
for i in range(100): term=A@term;series+=term
check('IO independent Neumann expansion',series,sol)
v=np.array([.5,.7]); p=np.linalg.solve(np.eye(2)-A.T,v)
check('IO dual value identity',p@dem,v@sol)
check('IO nonproductive unit spectral radius',max(abs(np.linalg.eigvals(np.eye(2)))),1)
times=np.linspace(0,50,51); exact=(2-np.exp(-.05*times))**2
r=solve_ivp(lambda t,y:.2*np.sqrt(y)-.1*y,(0,50),[1.],t_eval=times,rtol=1e-11,atol=1e-12)
check('Solow exact versus numerical trajectory',r.y[0],exact,1e-8)
check('Solow steady state and discrete equilibrium',[.2*math.sqrt(4)-.1*4,((1-.1)*4+.2*math.sqrt(4))/(1+0)],[0,4])
check('macro account, deflation and multiplier',[100+20+30-10,250/(125/100),20/(1-.8)],[140,200,100])
Y=0
for _ in range(150):Y=20+.8*Y
check('Keynesian recurrence converges',Y,100)
# Exhaustive two-player pure equilibria: independent loops versus vectorized maxima.
mats=[np.array(z).reshape(2,2) for z in itertools.product((-1,0,1),repeat=4)]
for A in mats:
    for B in mats:
        mask=(A==A.max(axis=0))&(B==B.max(axis=1)[:,None])
        oracle={(i,j) for i in range(2) for j in range(2) if all(A[i,j]>=A[k,j] for k in range(2)) and all(B[i,j]>=B[i,k] for k in range(2))}
        assert set(map(tuple,np.argwhere(mask)))==oracle
check('6561 bimatrix pure-equilibrium comparisons',True)

def minimax(A):
    m,n=A.shape
    rp=linprog(np.r_[np.zeros(m),-1.],A_ub=np.c_[-A.T,np.ones(n)],b_ub=np.zeros(n),A_eq=[np.r_[np.ones(m),0]],b_eq=[1],bounds=[(0,None)]*m+[(None,None)],method='highs')
    rq=linprog(np.r_[np.zeros(n),1.],A_ub=np.c_[A,-np.ones(m)],b_ub=np.zeros(m),A_eq=[np.r_[np.ones(n),0]],b_eq=[1],bounds=[(0,None)]*n+[(None,None)],method='highs')
    assert rp.success and rq.success
    p,q=rp.x[:-1],rq.x[:-1]
    assert min(p)>=-1e-10 and min(q)>=-1e-10 and abs(p.sum()-1)<1e-9 and abs(q.sum()-1)<1e-9
    assert max(A@q)-min(p@A)<1e-8*max(1,np.max(abs(A)))
    return p,q,rp.x[-1],rq.x[-1]
p,q,v,w=minimax(np.array([[1.,-1.],[-1.,1.]]))
check('matching pennies primal/dual',[*p,*q,v,w],[.5,.5,.5,.5,0,0])
p,q,v,w=minimax(np.array([[-2.,-3.],[-4.,-1.]]))
check('negative zero-sum value', [v,w],[-2.5,-2.5])
for _ in range(40):minimax(rng.normal(size=(3,4)))
check('40 randomized rectangular minimax gaps',True)
A=np.array([[2.,0.],[0.,1.]]); B=np.array([[1.,0.],[0.,2.]])
interior=[(p,q) for p,q in nashpy.Game(A,B).support_enumeration() if np.min(p)>0 and np.min(q)>0]
assert len(interior)==1
p,q=interior[0];check('coordination mixed equilibrium',[*p,*q],[2/3,1/3,1/3,2/3])
check('mixed equilibrium unilateral regret',[max(A@q)-p@A@q,max(p@B)-p@B@q],[0,0])
x=np.arange(4.); y=np.array([1.,3.,4.,8.]); X=np.c_[np.ones(4),x]; r=sm.OLS(y,X).fit()
check('OLS coefficients and SSE',[*r.params,r.ssr],[.7,2.2,1.8])
# Rational tiny independent oracle for classical variance.
check('OLS exact classical covariance',r.cov_params(),[[.63,-.27],[-.27,.18]])
B=np.linalg.inv(X.T@X); e=y-X@r.params; h=np.sum((X@B)*X,axis=1); hc3=B@X.T@np.diag(e**2/(1-h)**2)@X@B
check('HC3 covariance differential',r.get_robustcov_results(cov_type='HC3').cov_params(),hc3)
check('OLS residual orthogonality',X.T@e,[0,0])
check('rank-deficient design oracle',np.linalg.matrix_rank(np.c_[X,x]),2)
series={1:10.,2:20.,4:40.}
check('calendar lag gap reference',series.get(4-1) is None and series.get(2-1)==10)
check('MAE and RMSE',[np.mean(abs(np.array([1.,-2.,3.]))),np.sqrt(np.mean(np.array([1.,-2.,3.])**2))],[2,math.sqrt(14/3)])
x=np.array([0.,1.,3.,4.]);g1=np.abs(x[:,None]-x).sum()/(2*len(x)*x.sum());g2=2*np.dot(np.arange(1,5),np.sort(x))/(4*x.sum())-5/4
check('Gini pairwise versus sorted',g1,g2)
check('paired treatment differences and MC SE',[np.mean([1,3,5]),np.std([1,3,5],ddof=1)/math.sqrt(3)],[3,2/math.sqrt(3)])
check('exact large cents arithmetic', (2**53+1)-(2**53)==1)
check('creditor protection toy',min(90,max(0,100+1000+500-80),max(0,100-80)),20)
check('Bellman one-state value',2/(1-.9),20)
p0=np.array([1.,2.]);p1=1.5*p0;q0=np.array([3.,4.]);q1=np.array([5.,6.]);L=p1@q0/(p0@q0);P=p1@q1/(p0@q1)
check('price index uniform scaling',[L,P,math.sqrt(L*P)],[1.5,1.5,1.5])
print('TOTAL',len(checks),'groups; Python',sys.version.split()[0],platform.system(),platform.machine(),'NumPy',np.__version__,'SciPy',scipy.__version__,'statsmodels',statsmodels.__version__,'Nashpy',nashpy.__version__)
```

Observed output from `OPENBLAS_NUM_THREADS=1 python /tmp/econ_reference.py`:

```text
01 PASS market quantity, prices, surplus and DWL
02 PASS no trade and tax monotonicity
03 PASS ceiling rationing quantities
04 PASS 100 randomized market welfare and wedge identities
05 PASS Cobb Douglas closed form
06 PASS Cobb Douglas independent scalar optimum
07 PASS Leontief complement choice
08 PASS perfect substitutes tied utility per currency
09 PASS quadratic firm quantity and profit
10 PASS monopoly independent bounded optimum
11 PASS Cournot best response and market price
12 PASS Cournot limit monotonicity
13 PASS IO requirements
14 PASS IO independent Neumann expansion
15 PASS IO dual value identity
16 PASS IO nonproductive unit spectral radius
17 PASS Solow exact versus numerical trajectory
18 PASS Solow steady state and discrete equilibrium
19 PASS macro account, deflation and multiplier
20 PASS Keynesian recurrence converges
21 PASS 6561 bimatrix pure-equilibrium comparisons
22 PASS matching pennies primal/dual
23 PASS negative zero-sum value
24 PASS 40 randomized rectangular minimax gaps
25 PASS coordination mixed equilibrium
26 PASS mixed equilibrium unilateral regret
27 PASS OLS coefficients and SSE
28 PASS OLS exact classical covariance
29 PASS HC3 covariance differential
30 PASS OLS residual orthogonality
31 PASS rank-deficient design oracle
32 PASS calendar lag gap reference
33 PASS MAE and RMSE
34 PASS Gini pairwise versus sorted
35 PASS paired treatment differences and MC SE
36 PASS exact large cents arithmetic
37 PASS creditor protection toy
38 PASS Bellman one-state value
39 PASS price index uniform scaling
TOTAL 39 groups; Python 3.13.5 Linux x86_64 NumPy 2.3.5 SciPy 1.17.0 statsmodels 0.14.6 Nashpy 0.0.43
```

### 10.1 Structural audit

Executed parser verified ordered IDs A1–L5, exactly five per campaign, required fields per record (ID, title, dependency, implementation, deliverable, acceptance; OPEN evidence marker checked by final parser), all dependency IDs valid and strictly earlier, no cycles, F5 transitive closure exactly 30 initial packages, L5 transitive closure all 60. Count 171 direct prerequisite edges. Structural validation is not proof of implementation feasibility or completeness of mathematical coverage. Audit command may be recreated with this script against delivered Markdown:

```python
import re
from pathlib import Path
s=Path('AetherEconomics-Master-Implementation-Handoff.md').read_text(encoding='utf-8')
rows=re.findall(r'^#### ([A-L][1-5]) — (.+)\n\n\*\*Dependencies:\*\* (.+)\.\n\n\*\*Implementation requirements:\*\* (.+)\n\n\*\*Deliverables:\*\* (.+)\n\n\*\*Acceptance criteria:\*\* (.+)\n\n\*\*Evidence status:\*\* OPEN;',s,re.M)
ids=[r[0] for r in rows]
assert ids==[f'{l}{n}' for l in 'ABCDEFGHIJKL' for n in range(1,6)]
assert all(all(field.strip() for field in r) for r in rows)
deps={r[0]:set(r[2].split(',')) if r[2]!='None' else set() for r in rows}
for i in ids: assert deps[i]<=set(ids[:ids.index(i)])
def ancestors(i): return {i}|set().union(*(ancestors(j) for j in deps[i]))
assert ancestors('F5')==set(ids[:30])
assert ancestors('L5')==set(ids)
print(len(ids),sum(map(len,deps.values())),len(ancestors('F5')),len(ancestors('L5')))
```

Observed initial structural output: `packages 60 links 171 initial coverage 30 advanced coverage 60`. The stricter final parser including the OPEN marker is rerun before delivery. Scientific review also checked market corner semantics, IO column convention and dual, OLS rank and covariance, negative payoff LP value free variable, calendar lag gaps, exact cents and upstream pin boundaries. The target AetherEconomics, AetherStatistics, AetherOptimization and AetherGrid repo requests returned 404 during this turn; actual native APIs and target state remain unknown. User-authorized design choice: distinct workstation with CIVITAS adapter, not duplicate ABM. Other choices (stack, schema, performance budgets, proposed license and port) are autonomous design defaults, subject to actual target inspection. No repository writes performed. No proof that the ambitious two-day schedule can be met; if implementation scope exceeds time, report incomplete packages rather than declare release prematurely.

## 11. Initial implementation prompt

Attach this exact document in a separate implementation session:

> Execute the attached AetherEconomics Master Implementation Handoff end to end. Activate Trillion Protocol. Use UCS-Pro R7, Trillion Developer++, Algorithm Foundry, Cognitive Expansion Operator v2.0, OmO Controller, Aether Synthesis, Adversarial Reviewer, Assurance Kernel and any relevant available skills.
>
> Target repository: https://github.com/SaridakisStamatisChristos/AetherEconomics
>
> Inspect the actual repository, current branch, code, instructions and CI. Implement Campaigns A–F, all 30 packages A1–F5, in full. Follow core-code-first. Reuse mature scientific libraries and implement the pinned optional CIVITAS v0.1 adapter; do not duplicate or modify ProjectCivitas. Keep experimental v0.2 qualification in G–L. Deliver a genuinely usable local-first, offline, CPU-capable economic research workstation, native Windows/Ubuntu, CLI, SDK, editable models, high-quality scientific visualization and animation. Preserve all economic, mathematical, econometric, accounting, unit, reproducibility, numerical, provenance and interpretation contracts. Run independent reference, adversarial, property and regression tests; scoped checks during development and full native CI at release gate. No placeholders, fabricated benchmarks, superficial functionality or weakened verification gates. Clearly distinguish synthetic simulations, empirical data and causal claims. Report any unavailable upstream gate explicitly. Preserve G–L for subsequent expansion; no changes to neighboring repos. Qualify release only after F5 evidence.

## 12. Advanced expansion execution prompt

> Continue AetherEconomics from the verified A–F checkpoint using the attached Master Implementation Handoff. Activate Trillion Protocol and the requested engineering skills. Target https://github.com/SaridakisStamatisChristos/AetherEconomics. Inspect actual current main, branch ancestry, evidence and CI. Reconcile all initial gates and preserve verified behavior. Implement G–L (30 packages G1–L5) in dependency order, respecting optional backend qualification and original model semantics. In J, independently verify exact pinned CIVITAS v0.2 combined branch and native adapter; do not change or merge upstream and do not report 268 tests from historical counts. If upstream cannot qualify, keep affected capability explicitly unavailable/import-only and report partial advanced gate while continuing unaffected work. Reuse AetherStatistics, AetherOptimization and other actual qualified SDKs; if absent, use neutral contracts and record limitations. Verify every mathematical, economic, accounting, numerical, visualization, reproducibility and license obligation with real tests, adversarial oracles and native CI. Do not weaken baseline or invent evidence. Preserve immutable artifacts, exact version references and causal ledger; conclude only with observed scope and next action.

## 13. Continuation state

Specification delivered, no implementation initiated. A–F 30 packages OPEN, G–L 30 OPEN; reference harness 39 groups observed passing in local Linux container; structural audit 60 packages / 171 edges, no cycles, complete F5/L5 closure. CIVITAS main pin and development pin inspected in earlier turn, no current Actions runs returned; no full combined-tree execution. Optional advanced backend and cross-platform qualification OPEN. Next action in this conversation: Continue to AetherNumerics specification. In separate implementation session, inspect actual target and execute A1 onward; do not treat this handoff as proof of repository state or completed release.