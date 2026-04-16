import pandas as pd
from polymarket_system.backtest.simulator import MarketReplaySimulator
from polymarket_system.backtest.report import format_report


def toy_signal(row):
    if row.get("imbalance", 0) > 0.2:
        return {"side": "BUY", "size": 10}
    if row.get("imbalance", 0) < -0.2:
        return {"side": "SELL", "size": 10}
    return {}


def main() -> None:
    df = pd.DataFrame(
        {
            "mid_price": [0.48, 0.49, 0.5, 0.52, 0.51, 0.53],
            "spread": [0.02] * 6,
            "depth": [100] * 6,
            "imbalance": [0.1, 0.3, 0.4, -0.3, -0.4, 0.1],
        }
    )
    simulator = MarketReplaySimulator()
    result = simulator.run(df, toy_signal)
    print(format_report(result))


if __name__ == "__main__":
    main()
