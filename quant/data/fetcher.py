"""
数据获取模块：使用 akshare 获取 A 股和 ETF 日线数据。
"""

import pandas as pd

try:
    import akshare as ak
    _AKSHARE_AVAILABLE = True
except ImportError:
    _AKSHARE_AVAILABLE = False
    ak = None


def _check_akshare():
    """检查 akshare 是否已安装，未安装则抛出友好的错误提示。"""
    if not _AKSHARE_AVAILABLE:
        raise ImportError(
            "akshare 未安装，请运行以下命令安装：\n"
            "    pip install akshare\n"
            "或：\n"
            "    pip install akshare -i https://pypi.tuna.tsinghua.edu.cn/simple"
        )


# 预期从 akshare 返回的原始列名映射（英文小写）
_COLUMN_MAP = {
    "日期": "date",
    "开盘": "open",
    "收盘": "close",
    "最高": "high",
    "最低": "low",
    "成交量": "volume",
}


def _standardize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """将 akshare 返回的 DataFrame 列名标准化为英文小写。

    Parameters
    ----------
    df : pd.DataFrame
        akshare 返回的原始 DataFrame。

    Returns
    -------
    pd.DataFrame
        列名标准化后的 DataFrame，仅保留 date, open, close, high, low, volume 列。
    """
    # 先将所有列名转为字符串
    df.columns = [str(c) for c in df.columns]
    # 按映射重命名
    df = df.rename(columns=_COLUMN_MAP)
    # 只保留需要的列
    required_cols = ["date", "open", "close", "high", "low", "volume"]
    available_cols = [c for c in required_cols if c in df.columns]
    df = df[available_cols]
    return df


def fetch_stock_daily(
    code: str,
    start: str,
    end: str,
) -> pd.DataFrame:
    """获取 A 股日线数据（前复权）。

    Parameters
    ----------
    code : str
        股票代码，纯数字格式，如 "000001"。
    start : str
        起始日期，格式 "YYYYMMDD"，如 "20230101"。
    end : str
        结束日期，格式 "YYYYMMDD"，如 "20231231"。

    Returns
    -------
    pd.DataFrame
        标准化后的日线数据，包含列：date, open, close, high, low, volume。
    """
    _check_akshare()
    df = ak.stock_zh_a_hist(
        symbol=code,
        period="daily",
        start_date=start,
        end_date=end,
        adjust="qfq",
    )
    return _standardize_dataframe(df)


def fetch_etf_daily(
    code: str,
    start: str,
    end: str,
) -> pd.DataFrame:
    """获取 ETF 日线数据（前复权）。

    Parameters
    ----------
    code : str
        ETF 代码，如 "510050"。
    start : str
        起始日期，格式 "YYYYMMDD"，如 "20230101"。
    end : str
        结束日期，格式 "YYYYMMDD"，如 "20231231"。

    Returns
    -------
    pd.DataFrame
        标准化后的日线数据，包含列：date, open, close, high, low, volume。
    """
    _check_akshare()
    df = ak.fund_etf_hist_em(
        symbol=code,
        period="daily",
        start_date=start,
        end_date=end,
        adjust="qfq",
    )
    return _standardize_dataframe(df)