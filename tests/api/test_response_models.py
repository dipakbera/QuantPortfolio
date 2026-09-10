from datetime import datetime


from quantportfolio.api.models import (
    BenchmarkResponse,
    PerformanceResponse,
    PortfolioReturnPoint,
    PortfolioValuePoint,
    PortfolioWeightPoint,
    ResearchResponse,
    RiskContributionResponse,
    TradingResponse,
    BenchmarkReturnPoint,
)

def test_benchmark_return_point_fields():
    timestamp = datetime(
        2024,
        1,
        2,
    )

    result = BenchmarkReturnPoint(
        timestamp=timestamp,
        value=0.01,
    )

    assert result.timestamp == timestamp
    assert result.value == 0.01

def test_portfolio_timeseries_response_models():
    timestamp = datetime(
        2024,
        1,
        2,
    )

    value_point = PortfolioValuePoint(
        timestamp=timestamp,
        value=101000.0,
    )

    return_point = PortfolioReturnPoint(
        timestamp=timestamp,
        value=0.01,
    )

    weight_point = PortfolioWeightPoint(
        timestamp=timestamp,
        weights={
            "RELIANCE.NS": 0.6,
            "TCS.NS": 0.4,
        },
    )

    assert value_point.value == 101000.0
    assert return_point.value == 0.01

    assert weight_point.weights == {
        "RELIANCE.NS": 0.6,
        "TCS.NS": 0.4,
    }


def test_performance_response_fields():
    result = PerformanceResponse(
        total_return=0.10,
        annualized_return=0.08,
        annualized_volatility=0.15,
        sharpe_ratio=0.50,
        downside_deviation=0.10,
        sortino_ratio=0.70,
        calmar_ratio=0.60,
        historical_var=0.02,
        historical_cvar=0.03,
        maximum_drawdown=-0.12,
        maximum_drawdown_duration=15,
    )

    assert result.maximum_drawdown_duration == 15


def test_trading_response_fields():
    result = TradingResponse(
        total_turnover=1.2,
        average_turnover=0.3,
        total_transaction_costs=0.002,
    )

    assert result.total_turnover == 1.2


def test_risk_contribution_response_fields():
    result = RiskContributionResponse(
        symbol="RELIANCE.NS",
        weight=0.25,
        marginal_risk_contribution=0.10,
        component_risk_contribution=0.025,
        percentage_risk_contribution=0.30,
    )

    assert result.symbol == "RELIANCE.NS"


def test_benchmark_response_fields():
    result = BenchmarkResponse(
        excess_total_return=0.02,
        tracking_error=0.05,
        information_ratio=0.40,
        alpha=0.01,
        beta=0.95,
    )

    assert result.beta == 0.95


def test_research_response_accepts_typed_nested_models():
    result = ResearchResponse(
        performance=PerformanceResponse(
            total_return=0.10,
            annualized_return=0.08,
            annualized_volatility=0.15,
            sharpe_ratio=0.50,
            downside_deviation=0.10,
            sortino_ratio=0.70,
            calmar_ratio=0.60,
            historical_var=0.02,
            historical_cvar=0.03,
            maximum_drawdown=-0.12,
            maximum_drawdown_duration=15,
        ),
        trading=TradingResponse(
            total_turnover=1.2,
            average_turnover=0.3,
            total_transaction_costs=0.002,
        ),
        risk_decomposition=None,
        benchmark=None,
        final_portfolio_value=108000.0,
        portfolio_value=[],
        net_portfolio_returns=[],
        portfolio_weights=[],
        benchmark_returns=None,
    )

    assert result.final_portfolio_value == 108000.0