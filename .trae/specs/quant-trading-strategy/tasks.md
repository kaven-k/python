# Tasks

- [ ] Task 1: 搭建量化交易项目结构
  - [ ] 创建 `quant/` 模块目录，包含 `data/`、`strategy/`、`backtest/` 子包
  - [ ] 创建 `requirements.txt`，添加 akshare、pandas、numpy、matplotlib 依赖
  - [ ] 创建 `quant/__init__.py` 及各子包 `__init__.py`

- [ ] Task 2: 实现数据获取模块 (`quant/data/`)
  - [ ] 实现 `fetcher.py`：通过 akshare 获取 A 股日线数据（`stock_zh_a_hist`）
  - [ ] 实现 `fetcher.py`：获取可转债日线数据（`bond_cb_jsl`）
  - [ ] 实现 `fetcher.py`：获取 ETF 日线数据（`fund_etf_hist_em`）
  - [ ] 实现 `cache.py`：本地 CSV 缓存机制，按股票代码+日期范围命名缓存文件
  - [ ] 实现 `data_loader.py`：统一数据加载接口，自动处理缓存

- [ ] Task 3: 实现策略基类与双均线策略 (`quant/strategy/`)
  - [ ] 实现 `base.py`：策略基类，定义 `generate_signals(df) -> DataFrame` 抽象接口
  - [ ] 实现 `ma_cross.py`：双均线策略，支持可配置的短期/长期均线参数
  - [ ] 编写 `main.py` 入口脚本，调用双均线策略对指定股票生成信号并打印

- [ ] Task 4: 实现可转债日内策略 (`quant/strategy/`)
  - [ ] 实现 `cb_intraday.py`：可转债 T+0 日内策略
  - [ ] 支持突破买入逻辑（价格突破开盘价 + N% 且放量）
  - [ ] 支持止损卖出逻辑（持仓亏损超过阈值）
  - [ ] 在 `main.py` 中添加可转债策略的调用入口

- [ ] Task 5: 实现 ETF 趋势轮动策略 (`quant/strategy/`)
  - [ ] 实现 `etf_rotation.py`：ETF 轮动策略
  - [ ] 支持动量计算（N 日收益率排名）
  - [ ] 支持候选 ETF 池配置（如沪深300ETF、创业板ETF、科创50ETF 等）
  - [ ] 在 `main.py` 中添加 ETF 轮动策略的调用入口

- [ ] Task 6: 实现回测引擎 (`quant/backtest/`)
  - [ ] 实现 `engine.py`：回测引擎核心逻辑
  - [ ] 支持初始资金配置（默认 15000 元）
  - [ ] 支持手续费模拟（佣金万2.5、印花税千1、过户费万0.1）
  - [ ] 实现 `metrics.py`：计算累计收益率、年化收益率、最大回撤、夏普比率、胜率
  - [ ] 实现 `report.py`：回测报告生成，输出交易明细表和核心指标

- [ ] Task 7: 完善主入口与使用示例
  - [ ] 完善 `main.py`，支持命令行参数选择策略和股票代码
  - [ ] 为每种策略添加回测示例，输出回测报告

# Task Dependencies
- Task 2 依赖 Task 1
- Task 3、Task 4、Task 5 依赖 Task 2（可并行开发）
- Task 6 依赖 Task 3（需要至少一个策略用于回测验证）
- Task 7 依赖 Task 3、Task 4、Task 5、Task 6