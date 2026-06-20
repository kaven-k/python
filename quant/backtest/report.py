"""回测报告生成模块"""

import pandas as pd


def print_report(result: dict) -> None:
    """打印回测报告

    Args:
        result: BacktestEngine.run() 返回的字典，
                包含 equity_curve, trades, metrics
    """
    metrics = result.get("metrics", {})
    trades = result.get("trades", pd.DataFrame())

    print("=" * 60)
    print("                    回 测 报 告")
    print("=" * 60)

    # 绩效指标
    print("\n【绩效指标】")
    print(f"  累计收益率:   {metrics.get('cumulative_return', 0):.2%}")
    print(f"  年化收益率:   {metrics.get('annual_return', 0):.2%}")
    print(f"  最大回撤:     {metrics.get('max_drawdown', 0):.2%}")
    print(f"  夏普比率:     {metrics.get('sharpe_ratio', 0):.2f}")
    print(f"  胜率:         {metrics.get('win_rate', 0):.2%}")
    print(f"  交易次数:     {metrics.get('total_trades', 0)}")

    # 交易明细
    if trades.empty:
        print("\n【交易明细】")
        print("  无交易记录")
    else:
        total_pnl = trades["pnl"].sum()
        avg_pnl = trades["pnl"].mean()
        max_pnl = trades["pnl"].max()
        min_pnl = trades["pnl"].min()

        print(f"\n【交易汇总】")
        print(f"  总盈亏:       {total_pnl:,.2f}")
        print(f"  平均盈亏:     {avg_pnl:,.2f}")
        print(f"  最大盈利:     {max_pnl:,.2f}")
        print(f"  最大亏损:     {min_pnl:,.2f}")

        print(f"\n【交易明细】（前 10 条）")
        display_cols = ["buy_date", "buy_price", "sell_date", "sell_price",
                        "shares", "pnl", "pnl_pct"]
        display_trades = trades[display_cols].head(10).copy()

        # 格式化输出
        display_trades["buy_price"] = display_trades["buy_price"].apply(
            lambda x: f"{x:.3f}"
        )
        display_trades["sell_price"] = display_trades["sell_price"].apply(
            lambda x: f"{x:.3f}"
        )
        display_trades["pnl"] = display_trades["pnl"].apply(
            lambda x: f"{x:,.2f}"
        )
        display_trades["pnl_pct"] = display_trades["pnl_pct"].apply(
            lambda x: f"{x:.2%}"
        )

        print(display_trades.to_string(index=True))

        if len(trades) > 10:
            print(f"\n  ... 共 {len(trades)} 条交易记录，仅显示前 10 条")

    print("\n" + "=" * 60)