from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def summarize(daily: pd.DataFrame) -> dict[str, float]:
    equity = daily["equity"].astype(float)
    returns = equity.pct_change().fillna(0.0)
    peak = equity.cummax()
    dd = equity / peak - 1.0
    return {
        "total_return": float(equity.iloc[-1] / equity.iloc[0] - 1.0),
        "max_drawdown": float(dd.min()),
        "annualized_volatility": float(returns.std() * (252.0 ** 0.5)),
    }


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
