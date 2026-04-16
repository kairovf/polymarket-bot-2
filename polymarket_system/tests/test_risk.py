from polymarket_system.risk.manager import RiskLimits, RiskManager


def test_risk_blocks_on_daily_stop() -> None:
    manager = RiskManager(RiskLimits(daily_stop=-100))
    ok, reason = manager.check_signal(
        signal={"market_id": "1", "size": 10},
        portfolio_state={"daily_pnl": -200, "drawdown": 0, "market_exposure": {}},
        market_meta={"volume_24h": 10000},
    )
    assert not ok
    assert reason == "daily_stop"
