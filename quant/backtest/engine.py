"""回测引擎核心模块"""

import math

import numpy as np
import pandas as pd

from typing import Dict

from quant.backtest.metrics import calc_all_metrics
from quant.strategy.base import BaseStrategy


class BacktestEngine:
    """回测引擎

    基于日线数据的逐日回测，支持 A 股交易费率模拟。
    """

    def __init__(
        self,
        initial_capital: float = 15000.0,
        commission_rate: float = 0.00025,      # 万2.5 佣金
        stamp_duty_rate: float = 0.001,         # 千1 印花税（仅卖出）
        transfer_fee_rate: float = 0.00001,     # 万0.1 过户费
    ) -> None:
        if initial_capital <= 0:
            raise ValueError(f"初始资金必须大于0，当前值: {initial_capital}")

        self.initial_capital = initial_capital
        self.commission_rate = commission_rate
        self.stamp_duty_rate = stamp_duty_rate
        self.transfer_fee_rate = transfer_fee_rate

    def _min_commission(self, fee: float) -> float:
        """佣金最低5元限制"""
        return max(fee, 5.0)

    def run(self, df: pd.DataFrame, strategy: BaseStrategy) -> dict:
        """运行回测

        Args:
            df: 行情数据，必须包含 'close' 列，index 为日期
            strategy: 策略对象，需实现 generate_signals 方法

        Returns:
            包含 equity_curve, trades, metrics 的字典
        """
        if "close" not in df.columns:
            raise ValueError("DataFrame 必须包含 'close' 列")

        if df.empty:
            raise ValueError("数据为空，无法运行回测")

        # 生成交易信号
        df = strategy.generate_signals(df)
        if "signal" not in df.columns:
            raise ValueError("策略必须生成 'signal' 列")

        # 初始化回测状态
        cash = self.initial_capital
        shares = 0                      # 持有股数
        equity_curve: list[dict] = []   # 每日权益记录
        trades: list[dict] = []         # 交易记录
        buy_date = None
        buy_price = 0.0
        buy_shares = 0
        buy_cost = 0.0

        for idx, row in df.iterrows():
            close_price = float(row["close"])
            signal = int(row["signal"])

            # 买入信号：signal=1 且无持仓
            if signal == 1 and shares == 0:
                buy_rate = 1 + self.commission_rate + self.transfer_fee_rate
                shares_to_buy = math.floor(cash / (close_price * buy_rate) / 100) * 100

                if shares_to_buy > 0:
                    gross_cost = shares_to_buy * close_price
                    commission = self._min_commission(
                        gross_cost * self.commission_rate
                    )
                    transfer_fee = max(
                        gross_cost * self.transfer_fee_rate, 0.0
                    )
                    total_cost = gross_cost + commission + transfer_fee

                    if total_cost <= cash:
                        cash -= total_cost
                        shares = shares_to_buy
                        buy_date = idx
                        buy_price = close_price
                        buy_shares = shares_to_buy
                        buy_cost = total_cost

            # 卖出信号：signal=-1 且有持仓
            elif signal == -1 and shares > 0:
                gross_income = shares * close_price
                commission = self._min_commission(
                    gross_income * self.commission_rate
                )
                stamp_duty = max(
                    gross_income * self.stamp_duty_rate, 0.0
                )
                transfer_fee = max(
                    gross_income * self.transfer_fee_rate, 0.0
                )
                total_income = gross_income - commission - stamp_duty - transfer_fee

                cash += total_income
                pnl = total_income - buy_cost

                trades.append({
                    "buy_date": buy_date,
                    "buy_price": buy_price,
                    "sell_date": idx,
                    "sell_price": close_price,
                    "shares": shares,
                    "buy_cost": buy_cost,
                    "sell_income": total_income,
                    "pnl": pnl,
                    "pnl_pct": (pnl / buy_cost) if buy_cost != 0 else 0.0,
                })

                shares = 0
                buy_date = None
                buy_price = 0.0
                buy_shares = 0
                buy_cost = 0.0

            # 记录每日权益
            market_value = shares * close_price
            equity = cash + market_value
            equity_curve.append({
                "date": idx,
                "cash": cash,
                "shares": shares,
                "close": close_price,
                "market_value": market_value,
                "equity": equity,
            })

        # 转换为 DataFrame
        equity_df = pd.DataFrame(equity_curve)
        if not equity_df.empty:
            equity_df.set_index("date", inplace=True)

        trades_df = pd.DataFrame(trades)

        # 计算指标
        if equity_df.empty or equity_df["equity"].empty:
            metrics = {
                "cumulative_return": 0.0,
                "annual_return": 0.0,
                "max_drawdown": 0.0,
                "sharpe_ratio": 0.0,
                "win_rate": 0.0,
                "total_trades": 0,
            }
        else:
            metrics = calc_all_metrics(equity_df["equity"], trades_df)

        return {
            "equity_curve": equity_df,
            "trades": trades_df,
            "metrics": metrics,
        }

    def run_etf(self, df_dict: Dict[str, pd.DataFrame], strategy) -> dict:
        """运行 ETF 轮动回测

        Args:
            df_dict: key 为 ETF 代码，value 为行情 DataFrame
            strategy: ETFRotationStrategy 实例

        Returns:
            包含 equity_curve, trades, metrics 的字典
        """
        signals = strategy.generate_signals(df_dict)
        if signals.empty:
            raise ValueError("策略未生成任何信号")

        # 构建各 ETF 收盘价映射（按日期索引）
        price_map: Dict[str, pd.Series] = {}
        for code, df in df_dict.items():
            df = df.copy()
            if "date" in df.columns:
                df["date"] = pd.to_datetime(df["date"])
                df = df.set_index("date")
            df = df.sort_index()
            price_map[code] = df["close"]

        cash = self.initial_capital
        current_etf = None
        shares = 0
        equity_curve = []
        trades = []
        buy_date = None
        buy_price = 0.0
        buy_cost = 0.0

        for _, row in signals.iterrows():
            date = row["date"]
            signal = int(row["signal"])
            target_etf = row.get("etf_code")

            # 获取当前持仓 ETF 的价格
            current_price = None
            if current_etf and current_etf in price_map:
                ts = price_map[current_etf]
                if date in ts.index:
                    current_price = float(ts.loc[date])

            # 调仓信号
            if signal == 1 and target_etf and target_etf in price_map:
                target_ts = price_map[target_etf]
                if date not in target_ts.index:
                    # 记录权益后跳过
                    market_value = shares * current_price if current_price else 0.0
                    equity_curve.append({
                        "date": date, "cash": cash, "shares": shares,
                        "market_value": market_value, "equity": cash + market_value,
                    })
                    continue

                target_price = float(target_ts.loc[date])

                # 如果当前持有的是目标 ETF，无需操作
                if current_etf == target_etf:
                    pass
                else:
                    # 先卖出当前持仓
                    if shares > 0 and current_price is not None:
                        gross_income = shares * current_price
                        commission = self._min_commission(gross_income * self.commission_rate)
                        stamp_duty = max(gross_income * self.stamp_duty_rate, 0.0)
                        transfer_fee = max(gross_income * self.transfer_fee_rate, 0.0)
                        total_income = gross_income - commission - stamp_duty - transfer_fee
                        cash += total_income
                        pnl = total_income - buy_cost
                        trades.append({
                            "buy_date": buy_date, "buy_price": buy_price,
                            "sell_date": date, "sell_price": current_price,
                            "shares": shares, "buy_cost": buy_cost,
                            "sell_income": total_income, "pnl": pnl,
                            "pnl_pct": (pnl / buy_cost) if buy_cost != 0 else 0.0,
                        })
                        shares = 0

                    # 买入目标 ETF
                    buy_rate = 1 + self.commission_rate + self.transfer_fee_rate
                    shares_to_buy = math.floor(cash / (target_price * buy_rate) / 100) * 100

                    if shares_to_buy > 0:
                        gross_cost = shares_to_buy * target_price
                        commission = self._min_commission(gross_cost * self.commission_rate)
                        transfer_fee = max(gross_cost * self.transfer_fee_rate, 0.0)
                        total_cost = gross_cost + commission + transfer_fee

                        if total_cost <= cash:
                            cash -= total_cost
                            shares = shares_to_buy
                            current_etf = target_etf
                            buy_date = date
                            buy_price = target_price
                            buy_cost = total_cost

            # 记录每日权益
            if current_price is not None:
                market_value = shares * current_price
            else:
                market_value = 0.0
            equity = cash + market_value
            equity_curve.append({
                "date": date, "cash": cash, "shares": shares,
                "market_value": market_value, "equity": equity,
            })

        equity_df = pd.DataFrame(equity_curve)
        if not equity_df.empty:
            equity_df.set_index("date", inplace=True)
        trades_df = pd.DataFrame(trades)

        if equity_df.empty or equity_df["equity"].empty:
            metrics = {
                "cumulative_return": 0.0, "annual_return": 0.0,
                "max_drawdown": 0.0, "sharpe_ratio": 0.0,
                "win_rate": 0.0, "total_trades": 0,
            }
        else:
            metrics = calc_all_metrics(equity_df["equity"], trades_df)

        return {"equity_curve": equity_df, "trades": trades_df, "metrics": metrics}