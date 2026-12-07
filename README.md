# AetherEconomics

Independent, local-first computational economics laboratory.

**Development branch — not yet a qualified release.**

The v2 specification separates analytical economics, empirical estimation, economic measurement and finite games from autonomous-agent simulation. There is no dependency on another Aether product.

## Development

Python 3.11 or 3.12 (target platforms Windows and Ubuntu).

```sh
python -m pip install -c constraints.txt -e ".[test]"
aethereconomics doctor
aethereconomics models
aethereconomics run examples/diagnostic_sum.json
python -m pytest -q
```

Internet access is needed only for initial dependency acquisition; scientific execution is local. See CHECKPOINT.md and docs/REQUIREMENTS.md for actual evidence status.
