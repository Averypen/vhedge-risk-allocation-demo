import pandas as pd

from vhedge_demo.allocation import apply_turnover_limit, risk_scale_from_drawdown, risk_scale_from_volatility


def test_drawdown_scale_bounds():
    assert risk_scale_from_drawdown(-0.01, -0.10, -0.18, 0.35) == 1.0
    assert risk_scale_from_drawdown(-0.20, -0.10, -0.18, 0.35) == 0.35


def test_volatility_scale_bounds():
    returns = pd.Series([0.01, -0.01, 0.02, -0.02, 0.01])
    scale = risk_scale_from_volatility(returns, 0.10, 0.35)
    assert 0.35 <= scale <= 1.0


def test_turnover_limit():
    current = {"A": 1.0}
    target = {"B": 1.0}
    adjusted = apply_turnover_limit(current, target, 0.2)
    turnover = sum(abs(adjusted.get(k, 0.0) - current.get(k, 0.0)) for k in set(current) | set(adjusted))
    assert turnover <= 0.2000001
