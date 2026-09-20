from datetime import date

from pydantic import (
    BaseModel,
    Field,
)

from typing import Literal

class ErrorResponse(BaseModel):
    error: str
    message: str
    symbols: list[str] | None = None


class StrategyComparisonRequest(BaseModel):
    symbols: list[str]
    start_date: date
    end_date: date

    strategies: list[
        Literal[
            "equal_weight",
            "minimum_variance",
            "maximum_sharpe",
        ]
    ] = [
        "equal_weight",
        "minimum_variance",
        "maximum_sharpe",
    ]

    initial_capital: float = Field(
        default=100_000.0,
        gt=0,
    )

    lookback_observations: int = Field(
        default=60,
        gt=0,
    )

    rebalance_interval: int = Field(
        default=21,
        gt=0,
    )

    transaction_cost_rate: float = Field(
        default=0.0,
        ge=0,
    )

    benchmark_symbol: str | None = None

    min_weight: float = 0.0
    max_weight: float = 1.0

    risk_free_rate: float = 0.0

    observations_per_year: int = Field(
        default=252,
        gt=0,
    )

    confidence_level: float = Field(
        default=0.95,
        gt=0,
        lt=1,
    )


class ResearchRequest(BaseModel):
    symbols: list[str]

    start_date: date
    end_date: date

    strategy: str = "equal_weight"

    initial_capital: float = Field(
        default=100_000.0,
        gt=0,
    )

    lookback_observations: int = Field(
        default=60,
        gt=0,
    )

    rebalance_interval: int = Field(
        default=21,
        gt=0,
    )

    transaction_cost_rate: float = Field(
        default=0.0,
        ge=0,
    )

    benchmark_symbol: str | None = None

    min_weight: float = 0.0
    max_weight: float = 1.0

    risk_free_rate: float = 0.0

    observations_per_year: int = Field(
        default=252,
        gt=0,
    )

    confidence_level: float = Field(
        default=0.95,
        gt=0,
        lt=1,
    )


class PerformanceResponse(BaseModel):
    total_return: float
    annualized_return: float
    annualized_volatility: float
    sharpe_ratio: float
    downside_deviation: float
    sortino_ratio: float
    calmar_ratio: float
    historical_var: float
    historical_cvar: float
    maximum_drawdown: float
    maximum_drawdown_duration: int


class TradingResponse(BaseModel):
    total_turnover: float
    average_turnover: float
    total_transaction_costs: float


class RiskContributionResponse(BaseModel):
    symbol: str
    weight: float
    marginal_risk_contribution: float
    component_risk_contribution: float
    percentage_risk_contribution: float


class BenchmarkResponse(BaseModel):
    excess_total_return: float
    tracking_error: float
    information_ratio: float
    alpha: float
    beta: float


class ResearchResponse(BaseModel):
    performance: PerformanceResponse
    trading: TradingResponse
    risk_decomposition: list[
        RiskContributionResponse
    ] | None
    benchmark: BenchmarkResponse | None
    final_portfolio_value: float

from datetime import (
    date,
    datetime,
)

from pydantic import (
    BaseModel,
    Field,
)


class ResearchRequest(BaseModel):
    symbols: list[str]

    start_date: date
    end_date: date

    strategy: str = "equal_weight"

    initial_capital: float = Field(
        default=100_000.0,
        gt=0,
    )

    lookback_observations: int = Field(
        default=60,
        gt=0,
    )

    rebalance_interval: int = Field(
        default=21,
        gt=0,
    )

    transaction_cost_rate: float = Field(
        default=0.0,
        ge=0,
    )

    benchmark_symbol: str | None = None

    min_weight: float = 0.0
    max_weight: float = 1.0

    risk_free_rate: float = 0.0

    observations_per_year: int = Field(
        default=252,
        gt=0,
    )

    confidence_level: float = Field(
        default=0.95,
        gt=0,
        lt=1,
    )


class PerformanceResponse(BaseModel):
    total_return: float
    annualized_return: float
    annualized_volatility: float
    sharpe_ratio: float
    downside_deviation: float
    sortino_ratio: float
    calmar_ratio: float
    historical_var: float
    historical_cvar: float
    maximum_drawdown: float
    maximum_drawdown_duration: int


class TradingResponse(BaseModel):
    total_turnover: float
    average_turnover: float
    total_transaction_costs: float


class RiskContributionResponse(BaseModel):
    symbol: str
    weight: float
    marginal_risk_contribution: float
    component_risk_contribution: float
    percentage_risk_contribution: float


class BenchmarkResponse(BaseModel):
    excess_total_return: float
    tracking_error: float
    information_ratio: float
    alpha: float
    beta: float


class PortfolioValuePoint(BaseModel):
    timestamp: datetime
    value: float


class PortfolioReturnPoint(BaseModel):
    timestamp: datetime
    value: float


class PortfolioWeightPoint(BaseModel):
    timestamp: datetime
    weights: dict[str, float]

class BenchmarkReturnPoint(BaseModel):
    timestamp: datetime
    value: float

class ResearchResponse(BaseModel):
    performance: PerformanceResponse
    trading: TradingResponse
    risk_decomposition: list[
        RiskContributionResponse
    ] | None
    benchmark: BenchmarkResponse | None

    final_portfolio_value: float

    portfolio_value: list[
        PortfolioValuePoint
    ]

    net_portfolio_returns: list[
        PortfolioReturnPoint
    ]

    portfolio_weights: list[
        PortfolioWeightPoint
    ]

    benchmark_returns: list[
        BenchmarkReturnPoint
    ] | None

class StrategyComparisonItem(BaseModel):
    strategy: str
    performance: PerformanceResponse
    trading: TradingResponse
    benchmark: BenchmarkResponse | None
    final_portfolio_value: float

    portfolio_value: list[
        PortfolioValuePoint
    ]


class StrategyComparisonResponse(BaseModel):
    results: list[
        StrategyComparisonItem
    ]

class SignalAnalysisRequest(BaseModel):
    symbol: str
    benchmark_symbol: str

    start_date: date
    end_date: date

    trend_window: int = Field(
        default=50,
        gt=0,
    )

    momentum_periods: int = Field(
        default=20,
        gt=0,
    )

    volatility_recent_window: int = Field(
        default=20,
        ge=2,
    )

    volatility_reference_window: int = Field(
        default=20,
        ge=2,
    )

    relative_strength_periods: int = Field(
        default=20,
        gt=0,
    )

    initial_capital: float = Field(
        default=100_000.0,
        gt=0,
    )

    transaction_cost_rate: float = Field(
        default=0.0,
        ge=0,
    )

    risk_free_rate: float = 0.0

    observations_per_year: int = Field(
        default=252,
        gt=0,
    )


class SignalEvidenceResponse(BaseModel):
    direction: str
    value: float | None
    reason: str


class SignalPerformanceResponse(BaseModel):
    total_return: float
    annualized_return: float
    annualized_volatility: float
    sharpe_ratio: float
    maximum_drawdown: float


class SignalAnalysisResponse(BaseModel):
    symbol: str
    benchmark_symbol: str

    indication: str
    score: int
    available_signals: int
    reason: str

    trend: SignalEvidenceResponse
    momentum: SignalEvidenceResponse
    volatility: SignalEvidenceResponse
    relative_strength: SignalEvidenceResponse

    strategy_performance: SignalPerformanceResponse
    buy_and_hold_performance: SignalPerformanceResponse