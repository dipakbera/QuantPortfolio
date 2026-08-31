from quantportfolio.analytics.models import (
    PerformanceSummary,
    PortfolioReport,
    TradingSummary,
)


def test_performance_summary_stores_metrics():
    result = PerformanceSummary(
        total_return=0.10,
        annualized_return=0.12,
        annualized_volatility=0.15,
        sharpe_ratio=0.80,
        downside_deviation=0.10,
        sortino_ratio=1.20,
        calmar_ratio=1.50,
        historical_var=0.04,
        historical_cvar=0.06,
        maximum_drawdown=-0.08,
        maximum_drawdown_duration=5,
    )

    assert result.total_return == 0.10
    assert result.annualized_return == 0.12
    assert result.annualized_volatility == 0.15
    assert result.sharpe_ratio == 0.80
    assert result.downside_deviation == 0.10
    assert result.sortino_ratio == 1.20
    assert result.calmar_ratio == 1.50
    assert result.historical_var == 0.04
    assert result.historical_cvar == 0.06
    assert result.maximum_drawdown == -0.08
    assert result.maximum_drawdown_duration == 5


def test_trading_summary_stores_metrics():
    result = TradingSummary(
        total_turnover=1.25,
        average_turnover=0.25,
        total_transaction_costs=0.0015,
    )

    assert result.total_turnover == 1.25
    assert result.average_turnover == 0.25
    assert result.total_transaction_costs == 0.0015


def test_portfolio_report_stores_components():
    performance = PerformanceSummary(
        total_return=0.10,
        annualized_return=0.12,
        annualized_volatility=0.15,
        sharpe_ratio=0.80,
        downside_deviation=0.10,
        sortino_ratio=1.20,
        calmar_ratio=1.50,
        historical_var=0.04,
        historical_cvar=0.06,
        maximum_drawdown=-0.08,
        maximum_drawdown_duration=5,
    )

    trading = TradingSummary(
        total_turnover=1.25,
        average_turnover=0.25,
        total_transaction_costs=0.0015,
    )

    report = PortfolioReport(
        performance=performance,
        trading=trading,
    )

    assert report.performance is performance
    assert report.trading is trading