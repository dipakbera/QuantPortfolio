# QuantPortfolio

QuantPortfolio is a modular quantitative portfolio research and optimization platform built with Python.

It provides an end-to-end workflow for market data ingestion, portfolio construction, optimization, walk-forward backtesting, transaction-cost modeling, risk and performance analytics, benchmark comparison, reporting, and interactive research through FastAPI and Streamlit.

---

## Current Version

**v0.1.0**

Current automated test baseline:

```text
655 passed

Features
Market Data
Provider-based market-data architecture
Yahoo Finance integration
NSE-compatible Yahoo symbols such as:
RELIANCE.NS
TCS.NS
INFY.NS
HDFCBANK.NS
Benchmark support such as:
^NSEI for NIFTY 50
Market-data validation and normalization
Missing/unusable symbol detection
Provider retry handling
Request-scoped market-data caching
Returns and Statistics
Simple return calculation
Return cleaning and alignment
Mean returns
Volatility
Covariance
Correlation
Portfolio Mathematics
Portfolio return
Portfolio variance and volatility
Portfolio-weight models
Symbol-safe weight alignment
Constraint validation
Portfolio Optimization
Minimum-variance optimization
Maximum-Sharpe optimization
Target-return optimization
Target-volatility optimization
Efficient-frontier generation
Efficient-frontier portfolio selection
Minimum and maximum asset-weight constraints
SciPy-based constrained optimization
Strategies
Equal Weight
Minimum Variance
Maximum Sharpe
Mean Return
Walk-Forward Backtesting
Configurable lookback windows
Configurable rebalance intervals
Holding-period portfolio returns
Initial portfolio formation
Portfolio drift between rebalances
Turnover calculation
Transaction-cost modeling
Transaction-cost-aware portfolio valuation
Structured backtest results
Performance Analytics
Total return
Annualized return
Annualized volatility
Sharpe ratio
Downside deviation
Sortino ratio
Calmar ratio
Maximum drawdown
Maximum drawdown duration
Historical VaR
Historical CVaR
Risk Analytics
Marginal risk contribution
Component risk contribution
Percentage risk contribution
Structured portfolio risk decomposition
Benchmark Analytics
Excess return
Tracking error
Information ratio
Alpha
Beta
Benchmark return series
Research Layer
End-to-end research workflow
Structured research report
Strategy comparison
Shared-data caching during strategy comparison
Benchmark-aware research
FastAPI Backend

Available endpoints include:

GET  /health
POST /research/run
POST /research/compare

The API includes:

Typed Pydantic request/response models
Dependency injection
Structured provider errors
HTTP 400 responses for unavailable symbols
HTTP 503 responses for provider outages
Streamlit UI

The interactive dashboard provides:

Research configuration
Portfolio strategy selection
Optimization settings
Portfolio-value charts
Portfolio vs benchmark growth
Drawdown charts
Performance analytics
Risk decomposition
Allocation history
Trading analytics
Benchmark analytics
Multi-strategy comparison
Reporting

Exports include:

Excel research workbook
Portfolio-value CSV
Net-return CSV
Portfolio-weight CSV
Strategy-comparison CSV

Excel reporting supports timezone-aware application timestamps by normalizing them safely for Excel output.

Architecture

The primary QuantPortfolio workflow is:

Market Data
    ↓
Validation / Normalization
    ↓
Returns
    ↓
Statistics
    ↓
Portfolio Mathematics
    ↓
Constraints
    ↓
Optimization
    ↓
Efficient Frontier / Strategy
    ↓
Walk-Forward Backtesting
    ↓
Transaction Costs
    ↓
Risk & Performance Analytics
    ↓
Benchmark Comparison
    ↓
Research Report
    ↓
FastAPI
    ↓
Streamlit / Excel / CSV

The quantitative layers are designed to remain market-agnostic. Provider-specific behavior is isolated in the data-source layer.

Requirements
Python 3.12+
Windows, Linux, or a compatible Python environment
Internet connection for Yahoo Finance market data

The development environment currently uses:

Python 3.12
Installation

Clone or enter the repository:

cd C:\Users\dipak\PycharmProjects\QuantPortfolio

Activate the Conda environment:

conda activate quantportfolio

Install QuantPortfolio in editable development mode:

python -m pip install -e ".[dev]"

Verify dependencies:

python -m pip check
Running the Tests

Run the complete test suite:

pytest -q

Current expected baseline:

655 passed
Running Locally

QuantPortfolio uses two processes:

FastAPI backend
Streamlit frontend
Start the API

Production-style local startup:

.\scripts\start_api.ps1

Development mode with automatic reload:

.\scripts\start_api_dev.ps1

The API runs at:

http://127.0.0.1:8000

Health endpoint:

http://127.0.0.1:8000/health

FastAPI documentation is available at:

http://127.0.0.1:8000/docs
Start Streamlit

Open another terminal:

conda activate quantportfolio
cd C:\Users\dipak\PycharmProjects\QuantPortfolio
.\scripts\start_ui.ps1

The UI runs at:

http://localhost:8501
Environment Configuration

The Streamlit frontend communicates with the FastAPI backend through:

QUANTPORTFOLIO_API_URL

Default:

http://127.0.0.1:8000

Example PowerShell override:

$env:QUANTPORTFOLIO_API_URL="http://127.0.0.1:8001"

Remove the override with:

Remove-Item Env:QUANTPORTFOLIO_API_URL

See:

.env.example

for the documented environment variable.

Running with Docker

QuantPortfolio includes:

Dockerfile
compose.yaml
.dockerignore

Docker Compose runs:

api → FastAPI    → port 8000
ui  → Streamlit  → port 8501

Inside the Docker network, Streamlit connects to:

http://api:8000
Validate Compose Configuration
docker compose config
Build Images
docker compose build
Start the Application
docker compose up -d
Check Container Status
docker compose ps

The API should report:

healthy
Test API Health
Invoke-RestMethod http://127.0.0.1:8000/health
Open Streamlit
http://localhost:8501
View Logs

API:

docker compose logs api

UI:

docker compose logs ui

All services:

docker compose logs

Live logs:

docker compose logs -f
Stop QuantPortfolio
docker compose down
Example NSE Research

Example portfolio symbols:

RELIANCE.NS
TCS.NS
INFY.NS
HDFCBANK.NS

Benchmark:

^NSEI

Example research settings:

Initial capital:        ₹100,000
Lookback observations:  60
Rebalance interval:     21
Transaction cost rate:  0.001
Benchmark:              ^NSEI

Available portfolio strategies include:

Equal Weight
Minimum Variance
Maximum Sharpe
API Error Handling

QuantPortfolio distinguishes provider failures from unavailable market data.

Unavailable or invalid symbols produce a structured client error similar to:

{
  "error": "symbol_data_unavailable",
  "message": "Market data is unavailable for the requested symbol.",
  "symbols": ["BAD_SYMBOL"]
}

Provider outages use:

HTTP 503 Service Unavailable

This distinction prevents provider failures from being confused with invalid user inputs.

Packaging

Build the Python package with:

python -m build

Artifacts are written to:

dist\

including a wheel and source distribution.

For development, restore the editable installation with:

python -m pip install -e ".[dev]"
Project Structure

A simplified layout:

QuantPortfolio/
│
├── src/
│   └── quantportfolio/
│       ├── analytics/
│       ├── api/
│       ├── backtesting/
│       ├── data/
│       ├── optimization/
│       ├── portfolio/
│       ├── reporting/
│       ├── research/
│       ├── returns/
│       ├── statistics/
│       ├── strategy/
│       ├── ui/
│       └── config.py
│
├── tests/
│
├── scripts/
│   ├── start_api.ps1
│   ├── start_api_dev.ps1
│   └── start_ui.ps1
│
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .env.example
├── pyproject.toml
└── README.md
Development Principles

QuantPortfolio follows several architectural rules:

Quantitative logic should remain independent of market-data providers.
Symbol alignment must be explicit.
Missing financial data must not be silently assumed.
Domain validation should remain strict.
Transaction costs must affect portfolio capital correctly.
Public API contracts should use structured models.
Infrastructure concerns should remain outside quantitative core logic.
New behavior should be protected by automated tests.
Current Project Status

The primary v0.1.0 feature set is substantially complete.

Completed areas include:

Market-data architecture
Return engine
Statistics engine
Portfolio mathematics
Portfolio constraints
Optimization engine
Efficient frontier
Strategy layer
Walk-forward backtesting
Transaction costs
Performance analytics
Risk analytics
Benchmark comparison
Research workflow
FastAPI backend
Streamlit frontend
Strategy comparison
Excel and CSV reporting
Provider resilience
Request-scoped caching
Environment configuration
Local startup scripts
Docker deployment

The remaining work before final v0.1.0 release is primarily release QA, documentation verification, and repository cleanup.

Disclaimer

QuantPortfolio is a quantitative research and educational platform.

It does not provide personalized financial advice, investment recommendations, or guarantees of future performance.

Historical returns, optimized portfolios, and backtested results do not guarantee future investment outcomes.