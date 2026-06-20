"""量化交易策略系统 - 主入口"""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from quant.data.data_loader import load_stock_data, load_multi_etf_data
from quant.strategy.ma_cross import MACrossStrategy
from quant.strategy.etf_rotation import ETFRotationStrategy
from quant.backtest.engine import BacktestEngine
from quant.backtest.report import print_report


def run_ma_cross(code: str, start: str, end: str, short: int, long: int, capital: float):
    """运行双均线策略回测"""
    print(f"\n{'='*60}")
    print(f"  双均线策略回测 (MA{short}/MA{long})")
    print(f"  标的: {code} | 期间: {start} ~ {end} | 初始资金: {capital:,.0f}")
    print(f"{'='*60}")

    df = load_stock_data(code, start, end)
    strategy = MACrossStrategy(short_window=short, long_window=long)
    df = strategy.generate_signals(df)

    engine = BacktestEngine(initial_capital=capital)
    result = engine.run(df, strategy)
    print_report(result)


def run_etf_rotation(start: str, end: str, momentum_days: int, freq: str, capital: float):
    """运行 ETF 趋势轮动策略回测"""
    print(f"\n{'='*60}")
    print(f"  ETF 趋势轮动策略回测")
    print(f"  期间: {start} ~ {end} | 动量: {momentum_days}日 | 调仓: {freq} | 初始资金: {capital:,.0f}")
    print(f"{'='*60}")

    strategy = ETFRotationStrategy(momentum_days=momentum_days, rebalance_freq=freq)
    df_dict = load_multi_etf_data(strategy.etf_codes, start, end)

    engine = BacktestEngine(initial_capital=capital)
    result = engine.run_etf(df_dict, strategy)
    print_report(result)


def main():
    parser = argparse.ArgumentParser(description="小资金量化交易策略回测系统")
    parser.add_argument("--strategy", "-s", choices=["ma", "etf"], default="ma",
                        help="策略类型: ma=双均线, etf=ETF轮动 (默认: ma)")
    parser.add_argument("--code", "-c", default="000001",
                        help="股票代码 (仅双均线策略, 默认: 000001 平安银行)")
    parser.add_argument("--start", default="20230101",
                        help="回测起始日期 (默认: 20230101)")
    parser.add_argument("--end", default="20240101",
                        help="回测结束日期 (默认: 20240101)")
    parser.add_argument("--short", type=int, default=5,
                        help="短期均线窗口 (默认: 5)")
    parser.add_argument("--long", type=int, default=20,
                        help="长期均线窗口 (默认: 20)")
    parser.add_argument("--momentum", type=int, default=20,
                        help="ETF轮动动量天数 (默认: 20)")
    parser.add_argument("--freq", choices=["M", "W"], default="M",
                        help="ETF轮动调仓频率: M=月频, W=周频 (默认: M)")
    parser.add_argument("--capital", type=float, default=15000.0,
                        help="初始资金 (默认: 15000)")

    args = parser.parse_args()

    if args.strategy == "ma":
        run_ma_cross(args.code, args.start, args.end,
                     args.short, args.long, args.capital)
    elif args.strategy == "etf":
        run_etf_rotation(args.start, args.end,
                         args.momentum, args.freq, args.capital)


if __name__ == "__main__":
    main()