# Checklist

- [x] 项目结构包含 `quant/data/`、`quant/strategy/`、`quant/backtest/` 三个子包
- [x] `requirements.txt` 包含 akshare、pandas、numpy、matplotlib 依赖
- [x] 数据获取模块能通过 akshare 获取 A 股日线数据并返回 DataFrame
- [x] 数据获取模块能获取 ETF 日线数据并返回 DataFrame
- [x] 本地 CSV 缓存机制正确工作（缓存命中时跳过网络请求）
- [x] 双均线策略能正确生成金叉买入和死叉卖出信号
- [x] 双均线策略的均线参数可配置
- [x] ETF 趋势轮动策略能计算多 ETF 动量并选出最强标的
- [x] 回测引擎支持初始资金 15000 元配置
- [x] 回测引擎正确扣除佣金、印花税、过户费
- [x] 回测报告包含累计收益率、年化收益率、最大回撤、夏普比率、胜率
- [x] 回测报告包含完整交易明细表
- [x] `main.py` 支持命令行参数选择策略和股票代码
- [x] 每种策略均有可运行的回测示例