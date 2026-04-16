from polymarket_system.backtest.simulator import BacktestResult


def format_report(result: BacktestResult) -> str:
    return (
        "Backtest Report\n"
        f"Total Return: {result.total_return:.2%}\n"
        f"Sharpe: {result.sharpe:.2f}\n"
        f"Max Drawdown: {result.max_drawdown:.2f}\n"
        f"Win Rate: {result.win_rate:.2%}\n"
    )
