# Independent v2.0 closure register

All acceptance criteria derive from the 2026-12-06 independent master handoff. A package is VERIFIED only once every criterion has observed evidence. No release label or merge without approval.

| ID | Depends | Acceptance anchor | State |
|---|---|---|---|
| A1 | — | Installable src package, constraints, registry, doctor, clean wheel Windows/Ubuntu, offline and independent | IMPLEMENTED_UNVERIFIED |
| A2 | A1 | Typed contracts, domain/boolean/NaN/unknown/duplicate/unit rejection, roundtrip | IMPLEMENTED_UNVERIFIED |
| A3 | A2 | Atomic revisions, hashes, raw provenance, bounded imports, explicit migrations, tamper/traversal/conflict/interruption | IMPLEMENTED_UNVERIFIED |
| A4 | A2,A3 | Unified execution, settings, seeds, failure taxonomy, comparisons, replay and failed cells | IMPLEMENTED_UNVERIFIED |
| A5 | A1–A4 | SDK/CLI, fixture, parity, offline diagnostics | IMPLEMENTED_UNVERIFIED |
| B1 | A5 | Supply/demand, no trade, taxes/subsidies, price controls, rationing, welfare identities | IMPLEMENTED_UNVERIFIED |
| B2 | B1 | Cobb–Douglas demand, compensation, elasticities, boundary and numerical oracle | IMPLEMENTED_UNVERIFIED |
| B3 | B1 | Firm costs, supply, monopoly, Cournot, nonnegative KKT and best responses | IMPLEMENTED_UNVERIFIED |
| B4 | A5 | Pure Nash, dominance, 2x2 mixed support, ties and degeneracy | IMPLEMENTED_UNVERIFIED |
| B5 | B1–B4 | Comparative statics, sweeps, sensitivity, visualization data, failed cells | IMPLEMENTED_UNVERIFIED |
| C1 | A5 | National income, deflator, growth accounting, discrepancy | IMPLEMENTED_UNVERIFIED |
| C2 | A5 | Leontief, productivity, conditioning, residuals, permutation | IMPLEMENTED_UNVERIFIED |
| C3 | A5 | Discrete Solow steady state and transition, positivity and residuals | IMPLEMENTED_UNVERIFIED |
| C4 | A5 | Multiplier, linear IS-LM, dynamics, eigenvalues, impulse response | IMPLEMENTED_UNVERIFIED |
| C5 | B1,C2 | Comparative advantage, autarky, bounded trade/tariff welfare | IMPLEMENTED_UNVERIFIED |
| D1 | A5 | CSV schema, dates, missingness, joins, immutable transformations | IMPLEMENTED_UNVERIFIED |
| D2 | D1 | OLS/WLS, HC3, intervals, influence, rank/conditioning, independent oracle | IMPLEMENTED_UNVERIFIED |
| D3 | D1,C1 | Price indices, rebasing, growth, logs, deflation, weighted inequality | IMPLEMENTED_UNVERIFIED |
| D4 | D1,D2 | Naive/seasonal/AR, rolling and expanding evaluation, leakage and failures | IMPLEMENTED_UNVERIFIED |
| D5 | D1,D2 | 2x2 DiD and randomized difference in means, design limits | IMPLEMENTED_UNVERIFIED |
| E1 | A5,B5,C5,D5 | Local browser, model search, forms, dataset import/preview, persistence, parity | IMPLEMENTED_UNVERIFIED |
| E2 | E1 | Scientific graphics for every model family and numeric parity | IMPLEMENTED_UNVERIFIED |
| E3 | E1,E2 | Compatible comparison, deltas, sweeps, distinct evidence classes | IMPLEMENTED_UNVERIFIED |
| E4 | E1,E2 | Bounded responsive runs, cancellation/recovery, accessible errors | IMPLEMENTED_UNVERIFIED |
| E5 | E1–E4 | 18+ editable examples, every model covered, browser smoke | IMPLEMENTED_UNVERIFIED |
| F1 | E5 | JSON/CSV/SVG/PNG/self-contained HTML, semantic replay | IMPLEMENTED_UNVERIFIED |
| F2 | E5,F1 | Research bundle, manifest, replay, optional trajectory FFmpeg | IMPLEMENTED_UNVERIFIED |
| F3 | A5,B5,C5,D5,E5,F1,F2 | Analytic/property/adversarial tests, native matrix, offline wheel, independence | IMPLEMENTED_UNVERIFIED |
| F4 | F1,F2,F3 | Repeat benchmarks, peak memory, graphical README, license and notices | IMPLEMENTED_UNVERIFIED |
| F5 | F1–F4 | Exact SHA full qualification, independent reruns, closure ledger and notes | IMPLEMENTED_UNVERIFIED |

## Assumptions
- Standard Python browser server with local-only binding planned; no SaaS infrastructure.
- Strict Pydantic contracts; NumPy/SciPy/pandas/statsmodels/Matplotlib for scientific work.
- Explicit failure states instead of silent substitution. The diagnostic model is infrastructure, not an economic result.
- Scoped Ubuntu CI during development; Windows/Ubuntu 3.11/3.12 wheel and browser matrix at F5.
- Candidate direct constraints are not a fully transitive lock. Native evidence and dependency notices remain open.
