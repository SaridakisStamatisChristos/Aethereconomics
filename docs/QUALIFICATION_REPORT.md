# AetherEconomics — v2.0 independent qualification report

**Date:** 2026-12-07  
**Candidate version:** 0.1.0 (existing package version; no tag or release created)  
**Qualified source:** `7dfeb40a76951ff3f1f35755e9f532e328b0734a`  
**Branch:** `feature/independent-economics-v2`  
**Main:** unchanged initialization commit `9a774507278ad66ed1e8fdccd16b82c5338a4731`

## Verdict

The bounded A–F implementation and mandatory native qualification gates passed. The 30-package register maps the accepted scope to the implementation and observed evidence. This is a qualified development candidate awaiting explicit merge/release authorization, not an installed end-user product or a claim that every possible economic model is supported. G–L remain open.

## Final observed native matrix

[Native release qualification #47793382185](https://github.com/SaridakisStamatisChristos/Aethereconomics/actions/runs/47793382185) — completed successfully, exact tested SHA above.

| Platform | Resolved Python | Mandatory suite | Critical rerun | Optional skip | Job |
|---|---|---:|---:|---:|---|
| Ubuntu / Python 3.11 | 3.11.18 | 60 passed | 45 passed | 1 | [146540966872](https://github.com/SaridakisStamatisChristos/Aethereconomics/actions/runs/47793382185/job/146540966872) |
| Ubuntu / Python 3.12 | 3.12.16 | 60 passed | 45 passed | 1 | [146540966735](https://github.com/SaridakisStamatisChristos/Aethereconomics/actions/runs/47793382185/job/146540966735) |
| Windows / Python 3.11 | 3.11.9 | 60 passed | 45 passed | 1 | [146540966821](https://github.com/SaridakisStamatisChristos/Aethereconomics/actions/runs/47793382185/job/146540966821) |
| Windows / Python 3.12 | 3.12.10 | 60 passed | 45 passed | 1 | [146540966244](https://github.com/SaridakisStamatisChristos/Aethereconomics/actions/runs/47793382185/job/146540966244) |

**Totals:** 240 mandatory test executions and 180 critical rerun executions, 0 failures, 4 optional FFmpeg skips. The scoped run [47793382144](https://github.com/SaridakisStamatisChristos/Aethereconomics/actions/runs/47793382144) passed 59 tests, skipped 1 optional encoding test and deselected the native browser test.

Each native job built a wheel; obtained binary dependencies; installed into a clean venv with `--no-index`; ran pip check; verified import from the installed wheel; ran the full scientific/HTTP/browser suite under the Python socket guard and browser route checks; ran CLI doctor, diagnostic experiment, research bundle export and replay; reran critical fixture modules; generated dependency license and resolved-version inventories. Browser workflow covered market plots, save/load, scenario comparison, research ZIP download, CSV upload with BOM, raw-byte SHA-256 identity, dataset bindings, regression and exact downloaded result/SDK parity. Native screenshots were generated, but no separate manual visual inspection of their pixels is claimed.

### Durable manifests and artifacts

- [Ubuntu / Python 3.11: command vectors, environment, artifact SHA-256s](evidence/native-7dfeb40-146540966872.json) — wheel SHA-256 `c025d540bc0adb9e71989b86c957baeac85f7432c2c308fdfe8321dde0e0abe3`
- [Ubuntu / Python 3.12: command vectors, environment, artifact SHA-256s](evidence/native-7dfeb40-146540966735.json) — wheel SHA-256 `f8e163fee6b6b21f304f9384db832dec0899c012ff66053f76fcfa6b56195bcb`
- [Windows / Python 3.11: command vectors, environment, artifact SHA-256s](evidence/native-7dfeb40-146540966821.json) — wheel SHA-256 `475599515b70318de727f8e8646a6434cf1753456580c09dc45b2c19774c4fd7`
- [Windows / Python 3.12: command vectors, environment, artifact SHA-256s](evidence/native-7dfeb40-146540966244.json) — wheel SHA-256 `8b54337a914438415d68571456449866f797c77b061118b10271f5d646ffe5fe`

[Artifact index](evidence/native-artifacts-7dfeb40.json) includes GitHub artifact IDs, archive hashes and expiration times. Download the actual wheel, test XML, license inventory, resolved versions, diagnostic research ZIP and workbench screenshots from the native run. Binary archives are retained by GitHub Actions subject to its retention policy; manifests are committed permanently. The connector returns text, not binary archive bodies, so their contents were not independently downloaded/rehashed in this session. The qualification script itself hashed the produced files.

## Scientific evidence

- 19 registered models including 18 scientific models and one infrastructure diagnostic; 22 guided editable experiments; every model exercised and each family chart exported.
- Independent oracles include numerical utility maximization and firm best-response optimization, exact rational 2x2 payoff geometry, Leontief Neumann series, least-squares and whitened HC3, pairwise weighted Gini, hand price indices, discrete dynamics, seasonal forecast and causal contrasts.
- Adversarial evidence includes nonfinite/invalid input, overflow, singular systems, invalid weights, missing cells, inconsistent treatment assignments, currency/base/time mismatch, leakage, revision conflict/interruption, tamper detection and unsupported schema version.
- Independence: inspected 24 runtime source files at 8f9afb7; none contained CIVITAS references. Exact current installed wheel independently checked by test_independent_dependency_boundary. Runtime requirements list only NumPy, SciPy, pandas, statsmodels, Pydantic and Matplotlib. No other ecosystem repository was modified.

## Measured workload evidence

[Raw benchmark record](evidence/benchmark-results.json), [actual figure data](evidence/preview-data.json), [run 47787263722](https://github.com/SaridakisStamatisChristos/Aethereconomics/actions/runs/47787263722). Source: `d6bd8cd9a048bc412f5e245b4adff8b59d394abe`, explicitly historical relative to the final scientific audit. These are not measurements of the final SHA or user hardware. The runner used Python 3.11.18, seed 42, one numerical library thread; three repeats after checking parity.

| Workload | Median ms | Python peak bytes |
|---|---:|---:|
| 50-scenario sweep | 630.1 | 2,325,571 |
| 80-sector IO | 47.8 | 1,469,653 |
| OLS 5,000 × 3 | 231.3 | 6,071,127 |
| Forecast 240 observations | 32.1 | 1,047,315 |
| Report export | 539.2 | 1,902,806 |

Peak memory measures Python allocations with tracemalloc and excludes some native allocations.

## Historical failures preserved

- First full native matrix [47787526265](https://github.com/SaridakisStamatisChristos/Aethereconomics/actions/runs/47787526265), source 0ff5dbf: browser harness attempted string evaluation forbidden by the deliberate CSP. Replaced with locator assertions, retained strict CSP, added attachment and client-disconnect handling.
- Repaired matrix [47787861451](https://github.com/SaridakisStamatisChristos/Aethereconomics/actions/runs/47787861451), source cced3f7, passed.
- Scientific audit matrix [47788484378](https://github.com/SaridakisStamatisChristos/Aethereconomics/actions/runs/47788484378), source 8f9afb7, passed 52 tests plus 24 critical reruns per cell; four optional skips. Its exact manifests remain in evidence/.
- Final closure tests at 7dfeb40 added symmetric/competitive/monopoly checks, floor/compensation, singular macro, rolling seasonal forecasts, invalid weights/assignments, nested CSV and independence, and native data import/binding. All four passed. No runtime source changes were made after 8f9afb7.

## Known limits and decisions

- FFmpeg absent on all four final runners; optional real video encoding was skipped. Absence and explicit capability failure are tested; real encoding is not certified. Core offline use is qualified without FFmpeg.
- Numerical and statistical results remain conditional on admitted model domains, declared units and design assumptions; no universal causal/policy interpretation, general equilibrium, arbitrary mixed-game solver, advanced econometrics or agent economy claimed.
- The socket guard and browser interception establish the tested offline execution path, not OS-level egress isolation. Dependency and browser installation initially require acquisition. GitHub-hosted runner evidence is not qualification on all physical machines.
- MIT was chosen for original source; native license metadata/hash inventories and third-party notices are provided. No bundled redistributable installer or legal review of third-party binary redistribution is asserted. Direct constraints are not a full transitive lock.
- Upstream Matplotlib/Pyparsing deprecation warnings (14 pytest warnings per suite) are visible in logs; no failures. No manual pixel inspection or independent human mathematical audit was performed. Independent numerical libraries and distinct calculations provide algorithmic oracles, not an external certification.
- The master v2.0 handoff is preserved at original verified blob 094ecdae7eef5a2bd7bb9a427f4cc54762400272. The earlier v1.0 document was recovered in all 1,326 rendered lines as historical text, not asserted byte-identical.
- Final documentation commits descend from the qualified SHA and do not modify executable code, tests, workflows, package metadata, dependency constraints or examples. They were not separately built into new wheel artifacts. Build from the qualified source for exact evidence correspondence.
- No merge, tag, or release was authorized. Campaigns G–L must await explicit continuation approval.

See [requirement register](REQUIREMENTS.md), [release notes](RELEASE_NOTES.md), [checkpoint](../CHECKPOINT.md), [advanced roadmap](ADVANCED_ROADMAP.md), [historical specification](historical/README.md), [license](../LICENSE) and [notices](../THIRD_PARTY_NOTICES.md).
