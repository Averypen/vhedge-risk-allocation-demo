# Runbook

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python examples/run_vhedge_demo.py --config configs/sample_config.yaml
```

Expected outputs:

```text
runs/<run_id>/
  manifest.json
  daily_portfolio.csv
  weights.csv
  performance_summary.json
```
