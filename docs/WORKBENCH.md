# Local scientific workbench

Install with the documented Python dependency constraints, then run:

    aethereconomics serve --root .aethereconomics --port 8765

Open http://127.0.0.1:8765/ in a local browser. The workbench binds exclusively to IPv4 loopback; no CDN, remote fonts, accounts or telemetry.

- Search the model library or choose an editable guided example. Scalar fields, enum controls, booleans and structured JSON array/object fields use the same named schemas as the SDK.
- Import UTF-8 CSV files, explicitly map names/types/date formats/units, inspect missingness, and bind a dataset vector or row matrix to a model parameter. Original bytes are retained under their SHA-256.
- Save named experiments as immutable project revisions; stale optimistic updates are rejected. Opening a saved experiment loads its current revision.
- Pin a baseline, edit an alternative, compare compatible metrics, or sweep a scalar parameter. Distinct evidence classes remain distinct; failures are not silently omitted.
- Scientific charts use the stored model values. Lines break at missing observations, and large-series display is explicitly sampled as scatter. Hover over points for coordinates; zoom and pan the horizontal domain. Heatmaps use stored matrix cells.
- Jobs run in a bounded thread pool. Queued jobs can be cancelled; a sweep can cancel at safe cell boundaries. A running numerical library kernel is not forcibly interrupted. Results are stored before job completion; interrupted jobs are disclosed after restart.

This is a local single-user workstation, not a multi-user server. Do not expose it through a network proxy. The filesystem is trusted local storage; the web interface does not allow arbitrary path access. Use separate roots for separate concurrent sessions.
