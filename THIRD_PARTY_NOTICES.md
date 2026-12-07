# Third-party notices and redistribution boundary

AetherEconomics original source is MIT. The repository does not vendor third-party runtime wheels, browser binaries, FFmpeg or external datasets. Each installed distribution retains its upstream license and notices; the MIT license does not relicense these components.

| Direct runtime dependency | Upstream project license |
|---|---|
| NumPy | BSD-3-Clause; bundled numerical library notices may apply |
| SciPy | BSD-3-Clause; bundled numerical library notices may apply |
| pandas | BSD-3-Clause |
| statsmodels | BSD-3-Clause |
| Pydantic | MIT |
| Matplotlib | Matplotlib license (PSF-derived); bundled font and component notices apply |

Optional development dependencies: pytest (MIT), Playwright (Apache-2.0), Chromium (BSD-style and component-specific notices). FFmpeg is an independently installed optional executable; its build may be LGPL or GPL with additional codec/patent considerations. No FFmpeg binary is redistributed. Do not treat this inventory as legal advice or permission to strip upstream notices. Native qualification records installed metadata, versions, and license-file hashes; any future bundled installer requires separate redistribution review.

All supplied economic examples are synthetic original fixtures; no externally sourced proprietary dataset is included.
