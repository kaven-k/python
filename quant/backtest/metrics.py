"""回测绩效指标计算模块"""

import numpy as np
import pandas as pd


def calc_cumulative_return(equity_curve: pd.Series) -> float:
    """累计收益率

    Args:
        equity_curve: 权益曲线，index 为日期

    Returns:
        累计收益率（小数形式）
    """
    if equity_curve.empty:
        return 0.0
    return (equity_curve.iloc[-1] / equity_curve.iloc[0] - 1) if equity_curve.iloc[0] != 0 else 0.0


def calc_annual_return(equity_curve: pd.Series) -> float:
    """年化收益率，假设一年252个交易日

    Args:
        equity_curve: 权益曲线，index 为日期

    Returns:
        年化收益率（小数形式）
    """
    if equity_curve.empty or len(equity_curve) < 2:
        return 0.0

    total_return = equity_curve.iloc[-1] / equity_curve.iloc[0]
    if total_return <= 0:
        return -1.0

    trading_days = len(equity_curve)
    annual_return = total_return ** (252 / trading_days) - 1
    return annual_return


def calc_max_drawdown(equity_curve: pd.Series) -> float:
    """最大回撤

    Args:
        equity_curve: 权益曲线

    Returns:
        最大回撤（负数百分比，如 -0.15 表示 15% 回撤）
    """
    if equity_curve.empty:
        return 0.0

    cumulative_max = equity_curve.cummax()
    drawdown = (equity_curve - cumulative_max) / cumulative_max
    max_dd = drawdown.min()
    return float(max_dd) if not np.isnan(max_dd) else 0.0


def calc_sharpe_ratio(equity_curve: pd.Series, risk_free_rate: float = 0.03) -> float:
    """夏普比率，基于日收益率计算

    Args:
        equity_curve: 权益曲线
        risk_free_rate: 无风险利率（年化）

    Returns:
        年化夏普比率
    """
    if equity_curve.empty or len(equity_curve) < 2:
        return 0.0

    daily_returns = equity_curve.pct_change().dropna()
    if daily_returns.empty or daily_returns.std() == 0:
        return 0.0

    daily_rf = risk_free_rate / 252
    excess_returns = daily_returns - daily_rf
    sharpe = np.sqrt(252) * excess_returns.mean() / daily_returns.std()
    return float(sharpe) if not np.isnan(sharpe) else 0.0


def calc_win_rate(trades: pd.DataFrame) -> float:
    """胜率

    Args:
        trades: 交易记录 DataFrame，需包含 'pnl' 列，正值表示盈利

    Returns:
        胜率（小数形式，0~1 之间）
    """
    if trades.empty or "pnl" not in trades.columns:
        return 0.0

    total_trades = len(trades)
    if total_trades == 0:
        return 0.0

    winning_trades = (trades["pnl"] > 0).sum()
    return winning_trades / total_trades


def calc_all_metrics(equity_curve: pd.Series, trades: pd.DataFrame) -> dict:
    """计算所有指标

    Args:
        equity_curve: 权益曲线
        trades: 交易记录 DataFrame

    Returns:
        包含各项指标的字典
    """
    return {
        "cumulative_return": calc_cumulative_return(equity_curve),
        "annual_return": calc_annual_return(equity_curve),
        "max_drawdown": calc_max_drawdown(equity_curve),
        "sharpe_ratio": calc_sharpe_ratio(equity_curve),
        "win_rate": calc_win_rate(trades),
        "total_trades": len(trades),
    }