import quantportfolio.analytics as analytics


def test_analytics_public_api_exposes_core_performance_functions():
    assert callable(
        analytics.calculate_total_return
    )
    assert callable(
        analytics.calculate_annualized_return
    )
    assert callable(
        analytics.calculate_maximum_drawdown
    )
    assert callable(
        analytics.calculate_maximum_drawdown_duration
    )


def test_analytics_public_api_exposes_core_risk_functions():
    assert callable(
        analytics.calculate_annualized_volatility
    )
    assert callable(
        analytics.calculate_sharpe_ratio
    )
    assert callable(
        analytics.calculate_sortino_ratio
    )
    assert callable(
        analytics.calculate_calmar_ratio
    )
    assert callable(
        analytics.calculate_historical_var
    )
    assert callable(
        analytics.calculate_historical_cvar
    )