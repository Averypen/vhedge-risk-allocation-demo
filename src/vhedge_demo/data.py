from __future__ import annotations

import numpy as np
import pandas as pd


def generate_prices(config: dict) -> pd.DataFrame:
    rng = np.random.default_rng(int(config["run"]["seed"]))
    dates = pd.bdate_range(config["run"]["start_date"], config["run"]["end_date"])
    frames = []

    for asset, params in config["assets"].items():
        daily_mean = float(params["annual_return"]) / 252.0
        daily_vol = float(params["annual_volatility"]) / (252.0 ** 0.5)
        returns = rng.normal(daily_mean, daily_vol, len(dates))
        prices = 100.0 * np.exp(np.cumsum(returns))
        frames.append(pd.Series(prices, index=dates, name=asset))

    return pd.concat(frames, axis=1)
