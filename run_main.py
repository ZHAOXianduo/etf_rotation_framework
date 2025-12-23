import os
from program.function.core import run_main_flow, run_main_flow_corr


# -------------------------- 回测配置（主程序） --------------------------
CONFIG = {
    "data_folder": r"D:\quantclass-data\stock-etf-trading-data\全量ETF",
    "file_suffix": ".csv",
    "required_cols": [
        "交易日期", "基金代码", "开盘价", "收盘价", "最高价", "最低价", "后复权因子", "成交量", "成交额", "换手率"
    ],
    "start_time": "20090101",
    "min_valid_tickers_per_day": 10,  # 降低到3个，可以回测更早期的数据（原值：10）

    "transaction_cost": {
        "buy_rate": 0.86 / 10000,
        "sell_rate": 0.86 / 10000,
        "stamp_duty": 0
    },

    "factor_config": {
        # 指定因子与参数
        # "target_factors": ['nbc2', 'volume_surge', 'bias_increasing', 'ma_strength_m', 'reversal', 'etf_value', 'value_change', 'vol_closing'],
        # "target_factors": ['nbc2',  'reversal', 'bias_increasing', 'vol_closing'],
        "target_factors": ['reversal'],
        "factor_params_space": {
            "reversal": {"window": [3]},
            # "ma_strength_m": {"short_window": [5], "long_window": [90]},
            # "nbc2": {"long_window": [60], "short_window": [3]},
            # "value_change": {"window": [20]},
            # "vol_closing": {"window": [5]},
            # "volume_surge": {"window": [60],"history_window": [40]}, 
            # "bias_increasing": {"short_window": [3], "long_window": [120]},
            # 'etf_value':{}


            # "volume_surge": {"window": [3, 5, 10, 20, 40, 60, 90, 120, 180, 250],"history_window": [3, 5, 10, 20, 40, 60, 90, 120, 180, 250]},
            # "bias_increasing": {"short_window": [3, 5, 10, 20, 40], "long_window": [60, 90, 120, 180, 250]},
            # "ma_strength_m": {"short_window": [3, 5, 10, 20, 40], "long_window": [60, 90, 120, 180, 250]},
            # "nbc2": {"short_window": [20, 40], "long_window": [60, 120, 250]},
            # "reversal": {"window": [3, 5, 20, 40, 60, 120, 250]},
            # "vol_closing": {"window": [3, 5, 20, 40, 60, 120, 250]},
            # "bias_increasing": {"short_window": [3, 5, 20, 40], "long_window": [60, 120, 250]},
            # 'etf_value':{}
            # "rsi": {"window": [3, 5, 10, 20, 40, 60, 90, 120, 250]},

            # 方案1：nbc2 + reversal 双因子对冲 仅适用于主题etf
            # "nbc2": {"long_window": [60], "short_window": [5]},
            # "reversal": {"window": [250]},
            # 方案2：nbc2 + reversal + vol_closing + bias_increasing 4因子均衡 仅适用于主题etf
            ## 2-1
            # "nbc2": {"long_window": [60], "short_window": [3]},
            # "reversal": {"window": [40]},       
            # "vol_closing": {"window": [5]},
            # "bias_increasing": {"short_window": [3], "long_window": [120]},
            ## 2-2
            # "nbc2": {"long_window": [120], "short_window": [10]},
            # "reversal": {"window": [60]},       
            # "vol_closing": {"window": [250]},
            # "bias_increasing": {"short_window": [5], "long_window": [60]},


        },
        # 指定权重组合（和因子数量一致，且求和为1）
        "factor_weights_list": [
            # (0.125, 0.125, 0.125, 0.125, 0.125, 0.125, 0.125, 0.125)
            (1,)
            # (0.25,0.25,0.25,0.25),
            # (0.5, 0.5)
        ],
        "empty_threshold": -1000,  ## 如果我要约束选择标的数量，可以将因子归一化处理
        "top_n": 1,  # Top-N 等权持仓，默认选3支
        # 前置过滤：使用 min_turnover 或规则列表；此处按成交额（成交量×复权收盘价）低于 1e7 剔除
        # "pre_filter": {"min_turnover": 1e7},
        # 换仓周期：每N天换仓一次，N=1表示每天换仓（原始行为），N=3表示每3天换仓一次
        "rebalance_period": 1,  # 默认每天换仓
        # 空仓时持有的ETF：当策略信号为空仓时，买入并持有指定的ETF（如货币基金、债券ETF等）
        # 设置为None或不设置表示空仓时真空仓（不持有任何标的）
        # "empty_position_ticker": "159001",  # 空仓时持有的ETF代码
        # "empty_position_ticker": "511010.SH",  # 空仓时持有的ETF代码
        # 空仓ETF数据文件路径：如果空仓ETF不在主题ETF目录中，可以单独指定文件路径
        # 示例："empty_position_ticker_file": r"D:\data\511010.csv"
        # "empty_position_ticker_file": r"D:\quantclass-data\stock-etf-trading-data\货币ETF\159001.SZ.csv",  # 不指定则从主题ETF目录中查找
        # "empty_position_ticker_file": r"D:\quantclass-data\stock-etf-trading-data\债券ETF\511010.SH.csv",  # 不指定则从主题ETF目录中查找

        # 基准ETF（用于因子参考，提供每日涨跌幅），默认上证180ETF
        "benchmark_ticker": "510180.SH",
        # 可选：基准ETF单独文件路径；未指定则尝试从 data_folder 中按 file_suffix 读取
        "benchmark_file": r"D:\quantclass-data\stock-etf-trading-data\宽基ETF\510180.SH.csv",
        # 基准列统一别名（加载后列名前缀将使用该别名，而不是真实ticker）
        "benchmark_alias": "benchmark",
        
        # 止损功能：周期内累计跌幅达到阈值时清仓，直到下个换仓周期才重新建仓
        # 设置为None或不设置表示不启用止损功能
        # 示例：-0.05 表示周期内累计亏损达到5%时触发止损
        "stop_loss_threshold": -1,  # 止损阈值（负数，如-0.05表示-5%）
        
    },

    # 输出目录
    "output_dir": os.path.join("data", "回测结果"),
    "output_file": "ETF轮动策略_指定因子权重寻优结果.csv",
    "equity_curve_file": "ETF轮动策略_最优资金曲线.png"
}

if __name__ == "__main__":
    run_main_flow(CONFIG)