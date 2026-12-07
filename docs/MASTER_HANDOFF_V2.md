# AetherEconomics — Independent Master Implementation Handoff

**Wave III / 09 · Revision 2.0 · 2026-12-06**  
**Target:** https://github.com/SaridakisStamatisChristos/AetherEconomics  
**Status:** Proposed replacement specification; all new implementation and application evidence OPEN.  
**Release:** A–F (30 packages); advanced development G–L (30 packages).  
**Scope authority:** This standalone handoff supersedes the December 4 v1.0 specification for the proposed independent edition. It is not a claim that implementation has occurred. Preserve the earlier document as historical design evidence. Repository changes require the user's implementation instruction.

## 1. Product decision

Build an independent local-first computational economics laboratory, focused on mathematical economic theory, empirical economic analysis, strategic interaction, aggregate models, and transparent counterfactual research. CIVITAS owns evolving populations of autonomous economic agents, household/firm lifecycle, transaction ledgers, endogenous institutions and artificial societies. AetherEconomics owns analytical models and their solutions, reduced-form estimation, empirical evidence, finite strategic games, and aggregate economic experiments. Neither product depends on the other.

No CIVITAS dependency, import, clone, subprocess, adapter, version pin, smoke test or release gate. Do not modify the CIVITAS repository or duplicate its agent engine. A future separate interoperability package may exchange neutral files, but no such package is required or authorized by this handoff. A generic dataset importer is not a CIVITAS adapter. Aggregate dynamical equations, sectoral accounting and finite games are permitted; they are not populations of autonomous agents.

The principal change from v1 is to replace simulation-adapter work with applied econometrics, forecasting, economic measurement and reproducible economic scenario analysis. Preserve the spirit of v1's independent analytical capabilities, not its obsolete campaign dependency graph. This is a new bounded release contract, not a line-by-line rewrite of all v1 acceptance tests.

## 2. Non-negotiable engineering and scientific contracts

- Python 3.11/3.12 initially; native Windows and Ubuntu, CPU-only, offline after installing dependencies. Use NumPy, SciPy, statsmodels, pandas and a local browser UI (choose and justify a mature stack). Optional dependencies only where capability warrants them. No cloud, account, GPU, Blender or mandatory API. Use qualified versions and review redistribution rights.
- Core-code-first: typed economic models and scientific algorithms before UI. Provide Python SDK, CLI, editable project JSON and local browser workbench. Use shared model contracts, not parallel calculations inside views.
- Explicit units: nominal/real, stock/flow, price basis, frequency, currency, percent/ratio, annualization and index base. Distinguish equations, identities, estimated associations, causal estimates and normative assumptions. Do not infer causation from a regression or real-world policy validity from a toy model.
- Every run has schema version, immutable input hashes, model ID/version, parameter domain, solver/estimator settings, dependency versions, seed if relevant, warnings, convergence status, and numeric results. Preserve missingness, failed runs, infeasibility, nonidentification, nonunique equilibria and unsupported cases instead of manufacturing answers.
- Use safe parsing, bounded input sizes, path containment, atomic writes, no arbitrary code evaluation or pickle loading, and local-only network binding by default. Local execution must never send private datasets to a service.
- Use synthetic fixtures with known generating processes and legally redistributable examples. External datasets are optional user imports; document sources and licenses. No live downloads in core tests or on startup.
- Tolerances, numerical conditioning, floating-point limits, stability checks, finite sample assumptions and failure policy must be explicit. Test independent mathematical oracles, not only wrapper parity. Where optional models fail to fit, record failure instead of silently substituting another model.
- Every package below requires working implementation, tests, documentation and an evidence record with exact revision, command, environment, result and relevant artifact hashes. All are OPEN at handoff. A test-only patch cannot satisfy absent functionality.

## 3. Architecture

Recommended boundaries: `contracts`, `project`, `micro`, `macro`, `games`, `econometrics`, `measurement`, `research`, `visualization`, `exports`, `cli`, `workbench`. Use one model registry for capabilities, schema validation and execution. Stable SDK and CLI share the same engine as the UI. Separate raw data, transformed datasets, project revisions and immutable run artifacts. Use named model-specific schemas rather than a universal expression evaluator.

Example CLI surface (names may be adapted consistently): `aethereconomics doctor`, `models`, `validate`, `run`, `compare`, `dataset inspect`, `export`, `serve`. SDK offers equivalent typed operations. All commands expose clear diagnostics and meaningful exit codes; machine-readable outputs are available.

## 4. Initial release: 30 mandatory subcampaigns

### Campaign A — Scientific foundation

| ID | Depends on | Implementation and minimum acceptance |
|---|---|---|
| A1 | — | Installable src-layout package, dependency locks/constraints, capability registry and doctor. Clean wheel installs on both target platforms; imports succeed without unrelated ecosystem projects or internet access. |
| A2 | A1 | Typed model, dataset, unit, time and result contracts; reject NaN inputs, invalid domains, booleans as numbers, unknown fields, inconsistent units and duplicate keys. Schema roundtrip preserves values and labels. |
| A3 | A2 | Atomic project revisions, canonical hashes, raw-data provenance, bounded safe file import and explicit migrations. Test tampering, traversal, optimistic revision conflict and interrupted writes. |
| A4 | A2,A3 | Unified execution, solver settings, deterministic seeds, failure taxonomy and comparison plans. Test deterministic replay, incompatible metric comparison rejection and preservation of failed cells. |
| A5 | A1–A4 | Functional SDK and CLI foundation, executable fixture projects and contract gate. SDK/CLI same-input result parity; offline workflow test and complete diagnostics. |

### Campaign B — Microeconomics and strategic interaction

| ID | Depends on | Implementation and minimum acceptance |
|---|---|---|
| B1 | A5 | Linear supply/demand, no-trade regime, taxes/subsidies and price controls with explicit rationing assumptions. Compute prices, quantity, surplus, government revenue and deadweight loss where defined; verify closed-form interior and corner fixtures, units and surplus identities. |
| B2 | B1 | Cobb–Douglas consumer choice, budget constraints, demand, compensated/uncompensated changes and elasticities; qualify interior and supported boundary preferences, reject invalid prices; compare numerical optimum and analytical demand; verify adding-up. Utility remains ordinal. |
| B3 | B1 | Firm costs, marginal cost, competitive supply, monopoly and Cournot with nonnegative quantities. Validate KKT or piecewise optimum conditions and best-response residuals; test symmetric/asymmetric and zero-output cases. |
| B4 | A5 | Finite normal-form games: pure Nash, dominance and 2x2 mixed equilibrium support enumeration, including ties and degenerate cases. Report continuum/unsupported sets explicitly; independently verify unilateral deviations and probability constraints. |
| B5 | B1–B4 | Microeconomic comparative statics, parameter sweeps, sensitivity and model-specific visualization data. Test discontinuities, infeasible cells, baseline equality and reproducibility; no interpolation across undefined regimes. |

### Campaign C — Macroeconomics, accounting and trade

| ID | Depends on | Implementation and minimum acceptance |
|---|---|---|
| C1 | A5 | National income identities, nominal/real measures, GDP deflator and growth accounting. Validate expenditure identities on consistent synthetic datasets, separate transfers from production, expose statistical discrepancy instead of silently balancing. |
| C2 | A5 | Leontief input-output model, technical coefficients and final-demand shocks; check nonnegativity, productivity and conditioning; solve rather than invert explicitly; verify residual and direct/indirect requirements under sector permutation. |
| C3 | A5 | Solow growth with explicit discrete timing, steady state and transition, comparative scenarios and growth accounting. Test fixed points, positivity, initial conditions, limiting cases and transition equation residuals. |
| C4 | A5 | Stylized Keynesian multiplier and explicitly specified linear IS-LM or equivalent aggregate demand model; add simple linear dynamic macro system, eigenvalue stability and impulse response. Detect singular/inconsistent systems; verify analytic solutions, recurrences and unstable cases. |
| C5 | B1,C2 | Two-good comparative advantage, opportunity costs, autarky and bounded tariff/partial-equilibrium trade scenarios. Test feasible production and trade balances, price regime switches, and explicitly conditional welfare calculations; no invented general equilibrium. |

### Campaign D — Applied econometrics and economic measurement

| ID | Depends on | Implementation and minimum acceptance |
|---|---|---|
| D1 | A5 | CSV import, column mapping, types, dates, frequencies, missingness, joins and immutable data transformations. Deterministic parsing, explicit decimal/date ambiguity, duplicate timestamp rejection for single-series input, no automatic forward fill. |
| D2 | D1 | OLS and WLS with standard errors, confidence intervals, HC3 covariance, residual/influence diagnostics and rank/conditioning checks. Verify against independent least squares/transformed design; reject nonunique coefficients and invalid weights. |
| D3 | D1,C1 | CPI/deflator, Laspeyres/Paasche/Fisher, rebasing, growth, log differences, real-value conversion and inequality measures (Lorenz, Gini with declared weight and nonnegative-income convention). Verify hand calculations, weight conventions, zero-total and missing cases; flag incompatible bases. |
| D4 | D1,D2 | Naive and seasonal-naive forecasts, bounded autoregression and rolling/expanding origin evaluation. Train preprocessing on training data only; compare on common held-out timestamps, preserve failed folds, verify against known AR fixture and leakage tests. |
| D5 | D1,D2 | Introductory causal-design laboratory: two-group/two-period difference-in-differences and randomized difference in means on explicit synthetic/user data. Report estimand, design assumptions, aggregation level and limits; no automatic causal verdict. Test hand 2x2 and known effect; reject missing cells and ambiguous treatment assignments. No unjustified standard errors. |

### Campaign E — Editable scientific workstation

| ID | Depends on | Implementation and minimum acceptance |
|---|---|---|
| E1 | A5,B5,C5,D5 | Local browser workbench, model search, validated forms, dataset import/preview and editable project persistence. User can run each admitted core model without editing source files. Test UI/CLI parity. |
| E2 | E1 | Interactive supply/demand, utility contours, cost curves, payoff matrices, growth trajectories, IO heatmaps, regression residuals, forecast intervals where supported, price indices and Lorenz curves. Plot values match numeric artifacts; axes/units/warnings correct; no misleading line across missing values. |
| E3 | E1,E2 | Side-by-side scenarios, baseline deltas, parameter sweeps and empirical versus model-derived views. Validate compatible units/time/definitions, no implied equivalence of evidence; failed runs remain visible. |
| E4 | E1,E2 | Responsive run lifecycle, cancellation where safe, bounded workers, recovery, accessible error messages and saved experiments. Test cancellation, concurrent revisions, invalid input and restart without losing completed results. |
| E5 | E1–E4 | At least 18 editable offline examples covering B–D, with numerical references, assumptions and guided explanations. Native browser smoke covers representative flows and registry verifies that every admitted model has an example. |

### Campaign F — Evidence, packaging and qualification

| ID | Depends on | Implementation and minimum acceptance |
|---|---|---|
| F1 | E5 | Export canonical JSON, CSV, SVG/PNG and self-contained HTML reports with numerical tables, metadata and warnings. Deterministic semantic roundtrip, no hidden dependencies on remote fonts/CDNs; reproduce figures from exported data. |
| F2 | E5,F1 | Research evidence bundles, replay manifest, report generation and optional offline animation export via FFmpeg if installed (declare capability and use actual model trajectories). Core works without FFmpeg. Test import/export integrity, recovery and replay. |
| F3 | A5,B5,C5,D5,E5,F1,F2 | Analytic fixtures, independent oracles, property and adversarial tests, regression counterexamples, native Windows/Ubuntu matrix and clean wheel qualification. Verify offline use and independence from CIVITAS. Every hard criterion mapped to observed evidence. |
| F4 | F1,F2,F3 | Measure representative workloads (parameter sweeps, IO solves, regressions, forecast folds and report exports); publish raw repeat timings, environment and peak memory where available; verify parity before timing. Produce graphical README from actual outputs, license and third-party notices, install docs and known limits. MIT recommended subject to rights review. |
| F5 | F1–F4 | Audit all 30 packages, freeze candidate and run full release qualification at exact SHA. Independent reruns of critical fixtures, native install and UI smoke; publish requirement/evidence ledger, qualification report, release notes and checkpoint. No release label or merge based on stale CI or unverified claims. |

## 5. Advanced roadmap: 30 individually scoped packages

G–L are not initial release prerequisites. Execute only after F5 and explicit continuation approval. Each package inherits the engineering, evidence and acceptance contracts above. The former v1 CIVITAS integration campaign is replaced by economic dynamics and calibration. No advanced package requires any CIVITAS capability.

| ID | Depends on | Capability and acceptance anchor |
|---|---|---|
| G1 | F5 | HAC and additional robust covariance, rank/leverage diagnostics; compare independent covariance formulas and declared lag rules. |
| G2 | G1,D4 | ARIMA and bounded VAR; check stationarity/invertibility, forecast intervals, same-fold baseline scores and failed-fit visibility. |
| G3 | G1,D2 | Panel fixed effects and 2SLS using qualified linearmodels or equivalent; compare dummy-variable OLS and projection formulas; flag weak identification. |
| G4 | G1,D5 | Event-study and richer DiD diagnostics with explicit supported design; validate known simulated effects, pretrend assumptions and staggered-treatment limitations. |
| G5 | G1–G4 | Bootstrap and model diagnostics gate; seed reproducibility, coverage experiments with declared tolerance, clustering/time dependence constraints. |
| H1 | F5,B4 | General bounded finite-game support enumeration; validate every returned equilibrium and disclose incomplete enumeration. |
| H2 | H1 | Sequential extensive-form games under perfect information; backward induction, ties, subgame checks and explicit unsupported imperfect-information cases. |
| H3 | H1 | Cooperative games and Shapley values for bounded player count; verify efficiency, symmetry and dummy-player properties. |
| H4 | H1 | Replicator dynamics for aggregate strategy shares; simplex preservation and fixed-point/stability tests, no agent population. |
| H5 | H1–H4 | Game comparison and visualization gate, independent equilibrium fixtures and exact versus approximate result labels. |
| I1 | F5,B2 | Multigood constrained consumer optimization with explicit supported preference classes; primal feasibility and KKT diagnostics. |
| I2 | I1,B3 | Supported constrained production and cost minimization; analytical benchmark, feasibility and dual consistency where defined. |
| I3 | I1,I2,C2 | Small exchange equilibrium model, numeraire, excess-demand residual and Walras-law check; no unsupported uniqueness claim. |
| I4 | I3,C5 | Multisector trade/production network comparative analysis; balance checks, orientation and scenario sensitivity. |
| I5 | I1–I4 | Structural model gate: convergence, multiple-start sensitivity, corner behavior and validated welfare assumptions. |
| J1 | F5,C3 | Ramsey-style finite-horizon saving model with explicit terminal rule; compare small-grid brute force and Euler residuals. |
| J2 | J1 | Finite-state Bellman solver with discounting, policies and convergence bounds; verify hand MDP, ties and residuals. |
| J3 | J2,G2 | Aggregate stochastic growth or bounded Markov-state economic model; transition rows, stationary distribution conditions and seeded moment checks. |
| J4 | J1,J3,G5 | Stock-flow-consistent aggregate sector model with explicit balance-sheet identities and transaction-flow matrices; zero accounting residual within declared tolerance; no simulated households/firms or ledger engine. |
| J5 | J1–J4 | Dynamics gate: stability, terminal sensitivity, conservation/identities and parameter uncertainty. |
| K1 | G5,H5,I5,J5 | Reproducible research plans: counterfactual, baseline, estimand, horizon, seed and failure policy; deterministic plan coverage. |
| K2 | K1 | Calibration and identification diagnostics; synthetic recovery, Jacobian rank, holdout separation and failed optimization reporting. |
| K3 | K1,K2 | Global sensitivity and uncertainty analysis using qualified methods; known additive benchmark and uncertainty versus model-discrepancy distinction. |
| K4 | K1,K2 | Neutral economic data exchange for statistics, optimization, graph and scholarly workflows; typed units, provenance and roundtrip parity. No project-specific simulator adapter or required ecosystem installation. |
| K5 | K1–K4 | Research integrity gate: reproducible experiments, data licensing, estimand consistency, failure accounting and report regeneration. |
| L1 | K5 | Large-data and parameter-sweep profiling with bounded memory; compare identical semantics, preserve failures and publish raw benchmark data. |
| L2 | K5 | Advanced editable visualizations, animation and report layouts; numeric provenance and accessibility checks. |
| L3 | L1,L2 | Plugin/model extension contracts with explicit capability registration, validated inputs and version compatibility; no arbitrary untrusted code execution through UI. |
| L4 | L1–L3 | Native packaging, migration and long-term archival/recovery tests; licensing and offline compatibility. |
| L5 | L1–L4 | Final advanced qualification: verify all 60 package criteria, source revision, independent oracles, full matrix, release artifacts and unresolved limits. |

## 6. Execution and release discipline

Inspect actual repository/branches/instructions before changes; never assume the target exists. If it is empty, bootstrap only within the authorized target; if code exists, map and preserve validated behavior. Use scope-limited CI during development, commit coherent verified increments, and run the complete matrix at F5 (and L5 only if advanced execution is requested). Independently review numerical boundary conditions and evidence. Maintain `CHECKPOINT.md` with completed package IDs, exact tested SHA, actual commands/results, remaining risks and next dependency-ready work. Preserve history. Do not merge or tag without explicit authorization. Do not touch ProjectCivitas.

Use a requirement register with OPEN / IMPLEMENTED_UNVERIFIED / VERIFIED / BLOCKED / USER_ACCEPTED_DEVIATION states. A blocker in one model must not masquerade as success or prevent safe unrelated work. If actual session/tool limits intervene, return the durable checkpoint and next executable package. Do not invent background work, successful executions, commits, performance results, or green CI.

Release artifacts: package source, SDK/CLI, working local UI, model notes and schemas, editable examples, tests, reproducible reports, graphical README, license/notices, benchmark evidence, qualification report and exact tested commit. No mandatory external economic engine.

## 7. Implementation invocation (copy into a fresh coding session and attach this file)

Execute the attached AetherEconomics Independent Master Implementation Handoff v2 end to end for Campaigns A–F (all 30 subcampaigns). Activate Trillion Protocol. Use @UCS-Pro R7, @Trillion Developer++, @Algorithm Foundry, @Cognitive Expansion Operator v2.0, @OmO Controller, @Aether Synthesis, Adversarial Reviewer, Assurance Kernel and any other relevant available skills. Do not claim unavailable tools ran.

Target repository: https://github.com/SaridakisStamatisChristos/AetherEconomics

This v2 document replaces the earlier AetherEconomics implementation contract. Inspect actual repository state, instructions and CI. AetherEconomics is fully independent of CIVITAS. Do not add a CIVITAS dependency or adapter, clone its engine, change its repository or make any qualification gate depend on it. Replace integration work with genuine analytical, econometric, economic-measurement and forecasting functionality as specified.

Follow our core-code-first philosophy. Deliver an offline, CPU-capable, local-first economics workstation on native Windows and Ubuntu, with SDK, CLI, editable projects, real browser workbench, reproducible evidence, graphical README and a reviewed license. Reuse mature libraries; implement all missing functional requirements, not only tests and documentation. Run scoped CI during development and full native release qualification at F5. Fix actual failures, commit verified increments, and maintain checkpoints. No main merge or tag without explicit approval. G–L remain advanced open scope. Continue through dependency-ready work, report genuine blockers, and never claim unobserved evidence.

## 8. Provenance and limitations of this handoff

The redesign is based on the opening product scope, initial release requirements and advanced integration sections of `AetherEconomics-Master-Implementation-Handoff.md` (2026-12-04), and the program boundary in `CIVITAS_Master_Implementation_Handoff.md` and `CIVITAS_Continuation_Handoff_F-J.md` (2026-12-06). This replacement is intentionally self-contained and more compact, with newly selected package boundaries and acceptance anchors. It does not purport to reproduce every original formula, fixture, numeric threshold or acceptance clause. The agent should preserve relevant existing verified functionality and may consult historical mathematical notes, but not reinstate superseded integration requirements. No repository inspection, code changes, library installation, benchmark or CI execution was performed to author this proposal. All proposed capabilities require implementation and verification.
