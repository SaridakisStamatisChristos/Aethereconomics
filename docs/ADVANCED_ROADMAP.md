# Advanced roadmap — G–L

Preserved from Independent Master Implementation Handoff v2.0, dated 2026-12-06. These 30 packages are OPEN and must not be executed before F5 and explicit continuation approval. Each inherits the engineering, evidence and acceptance contracts. No external simulator dependency.

| ID | Depends | Capability and acceptance anchor |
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
