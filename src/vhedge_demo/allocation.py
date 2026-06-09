from __future__ import annotations

import pandas as pd


def drawdown(equity: float, peak: float) -> float:
    if peak <= 0:
        return 0.0
    return equity / peak - 1.0


def risk_scale_from_drawdown(current_drawdown: float, soft_limit: float, hard_limit: float, min_scale: float) -> float:
    if current_drawdown > soft_limit:
        return 1.0
    if current_drawdown <= hard_limit:
        return min_scale
    progress = (soft_limit - current_drawdown) / (soft_limit - hard_limit)
    return 1.0 - progress * (1.0 - min_scale)


def risk_scale_from_volatility(recent_returns: pd.Series, target_volatility: float, min_scale: float) -> float:
    if len(recent_returns) < 5:
        return 1.0
    realized = float(recent_returns.std() * (252.0 ** 0.5))
    if realized <= 0:
        return 1.0
    return max(min_scale, min(1.0, target_volatility / realized))


def build_target_weights(config: dict, prices_window: pd.DataFrame, risk_scale: float) -> dict[str, float]:
    assets = config["assets"]
    allocation = config["allocation"]

    risk_assets = [name for name, params in assets.items() if params["sleeve"] == "risk"]
    defensive_assets = [name for name, params in assets.items() if params["sleeve"] == "defensive"]
    cash_assets = [name for name, params in assets.items() if params["sleeve"] == "cash"]

    risk_budget = float(allocation["base_risk_weight"]) * risk_scale
    defensive_budget = float(allocation["defensive_weight"])
    cash_budget = 1.0 - risk_budget - defensive_budget

    weights: dict[str, float] = {}

    if risk_assets:
        momentum = prices_window[risk_assets].iloc[-1] / prices_window[risk_assets].iloc[0] - 1.0
        positive = momentum.clip(lower=0.0)
        if float(positive.sum()) <= 0:
            for asset in risk_assets:
                weights[asset] = risk_budget / len(risk_assets)
        else:
            for asset in risk_assets:
                weights[asset] = risk_budget * float(positive[asset] / positive.sum())

    for asset in defensive_assets:
        weights[asset] = defensive_budget / max(1, len(defensive_assets))

    for asset in cash_assets:
        weights[asset] = cash_budget / max(1, len(cash_assets))

    total = sum(weights.values())
    return {asset: weight / total for asset, weight in weights.items()}


def apply_turnover_limit(current: dict[str, float], target: dict[str, float], max_turnover: float) -> dict[str, float]:
    names = sorted(set(current) | set(target))
    turnover = sum(abs(target.get(name, 0.0) - current.get(name, 0.0)) for name in names)
    if turnover <= max_turnover or turnover == 0:
        return target
    scale = max_turnover / turnover
    adjusted = {name: current.get(name, 0.0) + scale * (target.get(name, 0.0) - current.get(name, 0.0)) for name in names}
    total = sum(adjusted.values())
    return {name: weight / total for name, weight in adjusted.items() if weight > 1e-12}
