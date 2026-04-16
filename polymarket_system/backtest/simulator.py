from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass
class BacktestResult:
    total_return: float
    sharpe: float
    max_drawdown: float
    win_rate: float


class MarketReplaySimulator:
    """Simulador simples com slippage proporcional ao spread/depth."""

    def run(self, df: pd.DataFrame, signal_fn, initial_cash: float = 10_000.0) -> BacktestResult:
        cash = initial_cash
        position = 0.0
        equity_curve = []
        trade_pnls = []

        for _, row in df.iterrows():
            signal = signal_fn(row)
            mid = row["mid_price"]
            spread = max(row.get("spread", 0.01), 0.001)
            depth = max(row.get("depth", 100.0), 1.0)
            impact = min(0.02, signal.get("size", 0.0) / depth * spread) if signal else 0.0
            if signal and signal.get("side") == "BUY":
                exec_px = min(0.99, mid + spread / 2 + impact)
                size = signal.get("size", 0.0)
                cash -= exec_px * size
                position += size
            elif signal and signal.get("side") == "SELL":
                exec_px = max(0.01, mid - spread / 2 - impact)
                size = signal.get("size", 0.0)
                cash += exec_px * size
                position -= size

            equity = cash + position * mid
            equity_curve.append(equity)
            if len(equity_curve) > 1:
                trade_pnls.append(equity_curve[-1] - equity_curve[-2])

        returns = pd.Series(equity_curve).pct_change().dropna()
        sharpe = float(np.sqrt(252) * returns.mean() / returns.std()) if returns.std() > 0 else 0.0
        running_max = pd.Series(equity_curve).cummax()
        drawdown = pd.Series(equity_curve) - running_max
        max_drawdown = float(drawdown.min())
        win_rate = float((pd.Series(trade_pnls) > 0).mean()) if trade_pnls else 0.0
        return BacktestResult(
            total_return=float((equity_curve[-1] - initial_cash) / initial_cash),
            sharpe=sharpe,
            max_drawdown=max_drawdown,
            win_rate=win_rate,
        )
