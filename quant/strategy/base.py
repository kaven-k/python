import pandas as pd


class BaseStrategy:
    """策略基类"""

    def __init__(self, name: str = "BaseStrategy") -> None:
        self.name = name

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """生成交易信号，子类必须实现"""
        raise NotImplementedError