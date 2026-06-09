# vHedge Risk Allocation Demo

vHedge Risk Allocation Demo is a synthetic-data public demonstration of defensive multi-asset allocation.

The public version focuses on volatility targeting, defensive sleeve allocation, turnover-aware rebalancing, and drawdown-aware risk scaling. It does not disclose proprietary production parameters or private trading logic.

## What This Repository Demonstrates

- Synthetic multi-asset price generation
- Trend-aware risk allocation
- Volatility targeting
- Defensive sleeve and cash allocation
- Turnover-aware rebalancing
- Reproducible run manifest
- Risk and performance summary

## What Is Intentionally Excluded

- Proprietary production allocation logic
- Private parameters
- Live platform configuration
- Real trading logs
- Paid vendor data
- Broker-identifier information

## Quick Start

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python examples/run_vhedge_demo.py --config configs/sample_config.yaml
```
