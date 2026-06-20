"""
统一数据加载器：封装缓存检查与数据获取逻辑，对外提供简洁的数据加载接口。
"""

from typing import Dict

import pandas as pd

from .cache import load_cache, save_cache
from .fetcher import fetch_etf_daily, fetch_stock_daily


def load_stock_data(
    code: str,
    start: str,
    end: str,
    use_cache: bool = True,
) -> pd.DataFrame:
    """加载 A 股日线数据，优先使用缓存。

    Parameters
    ----------
    code : str
        股票代码，纯数字格式，如 "000001"。
    start : str
        起始日期，格式 "YYYYMMDD"。
    end : str
        结束日期，格式 "YYYYMMDD"。
    use_cache : bool
        是否使用缓存，默认为 True。

    Returns
    -------
    pd.DataFrame
        标准化后的日线数据，包含列：date, open, close, high, low, volume。
    """
    if use_cache:
        cached = load_cache(code, start, end)
        if cached is not None and not cached.empty:
            return cached

    df = fetch_stock_daily(code, start, end)

    if use_cache:
        save_cache(df, code, start, end)

    return df


def load_etf_data(
    code: str,
    start: str,
    end: str,
    use_cache: bool = True,
) -> pd.DataFrame:
    """加载 ETF 日线数据，优先使用缓存。

    Parameters
    ----------
    code : str
        ETF 代码，如 "510050"。
    start : str
        起始日期，格式 "YYYYMMDD"。
    end : str
        结束日期，格式 "YYYYMMDD"。
    use_cache : bool
        是否使用缓存，默认为 True。

    Returns
    -------
    pd.DataFrame
        标准化后的日线数据，包含列：date, open, close, high, low, volume。
    """
    if use_cache:
        cached = load_cache(code, start, end)
        if cached is not None and not cached.empty:
            return cached

    df = fetch_etf_daily(code, start, end)

    if use_cache:
        save_cache(df, code, start, end)

    return df


def load_multi_etf_data(
    codes: list,
    start: str,
    end: str,
    use_cache: bool = True,
) -> Dict[str, pd.DataFrame]:
    """批量加载多个 ETF 的日线数据。

    Parameters
    ----------
    codes : list of str
        ETF 代码列表，如 ["510050", "159915"]。
    start : str
        起始日期，格式 "YYYYMMDD"。
    end : str
        结束日期，格式 "YYYYMMDD"。
    use_cache : bool
        是否使用缓存，默认为 True。

    Returns
    -------
    dict
        键为代码，值为对应 DataFrame 的字典。
    """
    result = {}
    for code in codes:
        try:
            result[code] = load_etf_data(code, start, end, use_cache=use_cache)
        except Exception as e:
            result[code] = pd.DataFrame()
            print(f"[警告] 获取 {code} 数据失败：{e}")
    return result