from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml

from vhedge_demo.allocation import apply_turnover_limit, build_target_weights, drawdown, risk_scale_from_drawdown, risk_scale_from_volatility
from vhedge_demo.data import generate_prices
from vhedge_demo.reporting import summarize, write_json


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    args = parser.parse_args()

    config_path = Path(args.config)
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))

    run_id = f"{config['run']['run_id_prefix']}_{pd.Timestamp.now(tz='UTC').strftime('%Y%m%dT%H%M%SZ')}"
    run_dir = Path("runs") / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    prices = generate_prices(config)
    returns = prices.pct_change().fillna(0.0)
    allocation = config["allocation"]
    rebalance_dates = set(pd.date_range(config["run"]["start_date"], config["run"]["end_date"], freq=allocation["rebalance_frequency"]))

    equity = float(config["run"]["initial_capital"])
    peak = equity
    current_weights = {asset: 1.0 / len(prices.columns) for asset in prices.columns}
    portfolio_returns = []
    daily_rows = []
    weight_rows = []

    lookback = int(allocation["lookback_days"])

    for index, (date, row) in enumerate(returns.iterrows()):
        if index >= lookback and date in rebalance_dates:
            current_dd = drawdown(equity, peak)
            dd_scale = risk_scale_from_drawdown(
                current_dd,
                float(allocation["drawdown_soft_limit"]),
                float(allocation["drawdown_hard_limit"]),
                float(allocation["min_risk_scale"]),
            )
            vol_scale = risk_scale_from_volatility(pd.Series(portfolio_returns[-lookback:]), float(allocation["volatility_target"]), float(allocation["min_risk_scale"]))
            risk_scale = min(dd_scale, vol_scale)
            target = build_target_weights(config, prices.iloc[index - lookback:index + 1], risk_scale)
            current_weights = apply_turnover_limit(current_weights, target, float(allocation["max_turnover_per_rebalance"]))

            for asset, weight in current_weights.items():
                weight_rows.append({"date": str(date.date()), "asset": asset, "weight": weight, "risk_scale": risk_scale})

        daily_return = float(sum(current_weights.get(asset, 0.0) * float(row[asset]) for asset in prices.columns))
        equity *= 1.0 + daily_return
        peak = max(peak, equity)
        portfolio_returns.append(daily_return)
        daily_rows.append({"date": str(date.date()), "equity": equity, "daily_return": daily_return, "drawdown": drawdown(equity, peak)})

    daily = pd.DataFrame(daily_rows)
    weights = pd.DataFrame(weight_rows)
    summary = summarize(daily)

    daily.to_csv(run_dir / "daily_portfolio.csv", index=False)
    weights.to_csv(run_dir / "weights.csv", index=False)
    write_json(run_dir / "performance_summary.json", summary)
    write_json(run_dir / "manifest.json", {"run_id": run_id, "config_path": str(config_path), "synthetic_data": True, "summary": summary})

    print("RUN_OK")
    print(f"run_id={run_id}")
    print(f"run_dir={run_dir}")
    print(summary)


if __name__ == "__main__":
    main()
