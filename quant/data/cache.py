"""
缓存模块：将数据缓存到本地 CSV 文件，避免重复请求。
"""

import os

import pandas as pd

# 缓存目录，相对于当前模块所在目录
_CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_cache")


def get_cache_path(code: str, start: str, end: str) -> str:
    """生成缓存文件的完整路径。

    Parameters
    ----------
    code : str
        标的代码，如 "000001" 或 "510050"。
    start : str
        起始日期，格式 "YYYYMMDD"。
    end : str
        结束日期，格式 "YYYYMMDD"。

    Returns
    -------
    str
        缓存文件的完整路径。
    """
    filename = f"{code}_{start}_{end}.csv"
    return os.path.join(_CACHE_DIR, filename)


def load_cache(code: str, start: str, end: str) -> pd.DataFrame | None:
    """从缓存中读取数据。

    Parameters
    ----------
    code : str
        标的代码。
    start : str
        起始日期，格式 "YYYYMMDD"。
    end : str
        结束日期，格式 "YYYYMMDD"。

    Returns
    -------
    pd.DataFrame or None
        缓存命中时返回 DataFrame，未命中时返回 None。
    """
    path = get_cache_path(code, start, end)
    if not os.path.exists(path):
        return None
    try:
        df = pd.read_csv(path, index_col=0)
        return df
    except Exception:
        return None


def save_cache(df: pd.DataFrame, code: str, start: str, end: str) -> None:
    """将 DataFrame 保存到缓存文件。

    Parameters
    ----------
    df : pd.DataFrame
        要缓存的数据。
    code : str
        标的代码。
    start : str
        起始日期，格式 "YYYYMMDD"。
    end : str
        结束日期，格式 "YYYYMMDD"。
    """
    path = get_cache_path(code, start, end)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=True)