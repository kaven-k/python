import pandas as pd
from typing import Dict, List, Optional

from .base import BaseStrategy


class ETFRotationStrategy(BaseStrategy):
    """ETF 趋势轮动策略

    基于动量效应，在候选 ETF 池中按固定频率轮动，
    每次调仓选择近期动量最强的 ETF 持有。
    """

    def __init__(
        self,
        etf_codes: Optional[List[str]] = None,
        momentum_days: int = 20,
        rebalance_freq: str = "M",
        name: str = "ETFRotation",
    ) -> None:
        super().__init__(name=name)
        self.etf_codes = etf_codes or ["510050", "510300", "159915", "588000"]
        self.momentum_days = momentum_days
        self.rebalance_freq = rebalance_freq

    def generate_signals(self, df_dict: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """生成 ETF 轮动交易信号

        Parameters
        ----------
        df_dict : dict
            key 为 ETF 代码，value 为对应的 DataFrame，须包含 'close' 列。

        Returns
        -------
        pd.DataFrame
            包含 date、signal、etf_code、momentum 四列。
        """
        # 收集各 ETF 收盘价，构建统一价格表
        close_data: Dict[str, pd.Series] = {}
        for code in self.etf_codes:
            if code not in df_dict:
                continue
            df = df_dict[code].copy()
            # 确保索引为日期类型
            if not isinstance(df.index, pd.DatetimeIndex):
                if "date" in df.columns:
                    df["date"] = pd.to_datetime(df["date"])
                    df = df.set_index("date")
                else:
                    df.index = pd.to_datetime(df.index)
            df = df.sort_index()
            close_data[code] = df["close"]

        if not close_data:
            return pd.DataFrame(columns=["date", "signal", "etf_code", "momentum"])

        prices = pd.DataFrame(close_data).dropna()
        if prices.empty:
            return pd.DataFrame(columns=["date", "signal", "etf_code", "momentum"])

        # 计算每个 ETF 的动量（过去 momentum_days 的收益率）
        momentum = prices.pct_change(self.momentum_days)

        # 确定调仓日掩码：每个调仓周期的第一个交易日
        if self.rebalance_freq == "M":
            # 月频：每月第一个交易日
            month_period = prices.index.to_series().dt.to_period("M")
            rebalance = month_period != month_period.shift(1)
        elif self.rebalance_freq == "W":
            # 周频：每周第一个交易日（跨年周号需结合年份区分）
            year_week = (
                prices.index.to_series().dt.strftime("%Y-%W")
            )
            rebalance = year_week != year_week.shift(1)
        else:
            raise ValueError(
                f"不支持的调仓频率: {self.rebalance_freq}，可选 'M' 或 'W'"
            )

        # 逐日生成信号
        records = []
        current_etf: Optional[str] = None
        current_momentum: Optional[float] = None

        for i, date in enumerate(prices.index):
            if rebalance.iloc[i]:
                mom_row = momentum.iloc[i]
                if mom_row.notna().any():
                    best_etf = mom_row.idxmax()
                    best_mom = mom_row[best_etf]
                    if pd.notna(best_mom):
                        signal = 1
                        current_etf = best_etf
                        current_momentum = float(best_mom)
                    else:
                        signal = 0
                else:
                    signal = 0
            else:
                signal = 0

            records.append(
                {
                    "date": date,
                    "signal": signal,
                    "etf_code": current_etf,
                    "momentum": current_momentum,
                }
            )

        return pd.DataFrame(records)