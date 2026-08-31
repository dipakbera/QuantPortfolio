import pandas as pd

from quantportfolio.analytics.models import (
    PerformanceSummary,
    TradingSummary,
)
from quantportfolio.backtesting.results import BacktestResult
from quantportfolio.research.models import ResearchResult


def test_research_result_stores_outputs():
    index = pd.date_range(
        "2024-01-01",
        periods=2,
        freq="B",
    )

    rebalance_index = pd.DatetimeIndex(
        ["2024-01-01"],
        name="timestamp",
    )

    backtest = BacktestResult(
        portfolio_returns=pd.Series(
            [0.01, 0.02],
            index=index,
        ),
        portfolio_value=pd.Series(
            [101.0, 103.02],
            index=index,
        ),
        portfolio_weights=pd.DataFrame(
            {"AAPL": [1.0]},
            index=rebalance_index,
        ),
        turnover=pd.Series(
            [1.0],
            index=rebalance_index,
        ),
        transaction_costs=pd.Series(
            [0.001],
            index=rebalance_index,
        ),
    )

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
        total_turnover=1.0,
        average_turnover=1.0,
        total_transaction_costs=0.001,
    )

    result = ResearchResult(
        backtest=backtest,
        performance=performance,
        trading=trading,
    )

    assert result.backtest is backtest
    assert result.performance is performance
    assert result.trading is trading