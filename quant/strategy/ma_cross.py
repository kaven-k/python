import pandas as pd

from quant.strategy.base import BaseStrategy


class MACrossStrategy(BaseStrategy):
    """双均线交叉策略"""

    def __init__(self, short_window: int = 5, long_window: int = 20) -> None:
        super().__init__(name="MACross")
        self.short_window = short_window
        self.long_window = long_window

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """生成交易信号

        Args:
            df: 必须包含 'close' 列

        Returns:
            新增列 short_ma, long_ma, signal（1=买入，-1=卖出，0=无操作）
        """
        if "close" not in df.columns:
            raise ValueError("DataFrame 必须包含 'close' 列")

        df = df.copy()

        # 计算短期和长期均线
        df["short_ma"] = df["close"].rolling(window=self.short_window).mean()
        df["long_ma"] = df["close"].rolling(window=self.long_window).mean()

        # 初始化信号列为 0
        df["signal"] = 0

        # 前一天的均线关系
        prev_short_ma = df["short_ma"].shift(1)
        prev_long_ma = df["long_ma"].shift(1)

        # 金叉：前一天 short_ma <= long_ma，当天 short_ma > long_ma → 买入
        golden_cross = (prev_short_ma <= prev_long_ma) & (df["short_ma"] > df["long_ma"])

        # 死叉：前一天 short_ma >= long_ma，当天 short_ma < long_ma → 卖出
        dead_cross = (prev_short_ma >= prev_long_ma) & (df["short_ma"] < df["long_ma"])

        df.loc[golden_cross, "signal"] = 1
        df.loc[dead_cross, "signal"] = -1

        return df