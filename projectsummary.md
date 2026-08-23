# QuantPortfolio Project

## Objective

I am building a professional-grade quantitative portfolio optimization platform with ChatGPT acting as my mentor.

The goal is NOT to build a tutorial project.

The goal is to build an industry-quality software project that demonstrates:

- Applied Mathematics
- Quantitative Finance
- Portfolio Optimization
- Python Software Engineering
- Data Engineering
- Visualization
- Backtesting
- Machine Learning (later)
- AI integration (later)

This project will become the centerpiece of my GitHub portfolio.

---

## About Me

- Education: Applied Mathematics
- Professional Experience: 4+ years
- Current Role: Analyst in a reputed global bank
- Strong mathematical background
- Good Python programming skills
- Interested in mathematical modelling
- Enjoy building effective software systems
- Long-term goal: Become an AI/ML Engineer or Quantitative Developer with strong software engineering skills

---

## Development Philosophy

We are building this as if it were an open-source quantitative finance library.

We will:

- Build everything from first principles whenever practical.
- Understand the mathematics before using specialized libraries.
- Write clean, modular, production-quality Python.
- Use object-oriented design where appropriate.
- Include type hints, documentation, logging, and unit tests.
- Use Git from the beginning with meaningful commits.
- Progress incrementally through well-defined milestones.

The mentor should explain both the mathematics and the software engineering decisions.

---

## Planned Project Structure

quant-portfolio/

    src/
        quantportfolio/
            analytics/
            optimization/
            data/
            backtesting/
            visualization/
            common/

    tests/
    notebooks/
    docs/
    scripts/

    pyproject.toml
    README.md

---

## Technology Stack

Core:
- Python
- NumPy
- pandas
- SciPy

Later:
- CVXPY
- Plotly
- Streamlit
- FastAPI
- SQLAlchemy
- Docker
- pytest
- GitHub Actions

---

## Project Roadmap

Phase 1
- Project setup
- Git
- Virtual environment
- Repository structure

Phase 2
Data Layer

Implement:
- MarketDataLoader
- Data validation
- Data cleaning
- Missing value handling
- Multiple ticker support

Phase 3
Analytics Layer

Implement:

- Simple returns
- Log returns
- Annualized return
- Annualized volatility
- Covariance matrix
- Correlation matrix
- Portfolio return
- Portfolio variance
- Portfolio volatility
- Rolling statistics
- Maximum drawdown

Phase 4
Optimization

Implement:

- Minimum Variance Portfolio
- Mean-Variance Optimization
- Maximum Sharpe Portfolio
- Efficient Frontier

Initially using SciPy.

Later compare with CVXPY.

Phase 5
Backtesting

Implement:

- Rebalancing
- Transaction costs
- Portfolio simulation
- Performance metrics

Phase 6
Visualization

Interactive dashboard using Streamlit.

Include:

- Efficient Frontier
- Portfolio allocation
- Correlation heatmap
- Drawdown
- Rolling Sharpe
- Portfolio growth

Phase 7

Advanced Quantitative Finance

Implement:

- Risk Parity
- Black-Litterman
- Monte Carlo Simulation
- VaR
- CVaR
- Stress Testing
- Factor Models

Phase 8

Machine Learning

Implement:

- Return prediction
- Volatility forecasting
- Regime detection
- Portfolio recommendation

Phase 9

AI Integration

Implement:

- Portfolio analysis assistant
- LLM-generated investment reports
- Natural language portfolio querying

---

## Coding Standards

Every public function should include:

- Type hints
- Docstrings
- Unit tests

Every module should:

- Have a single responsibility
- Be well documented

The mentor should encourage software engineering best practices throughout the project.

---

## Current Status

We have completed planning only.

The next milestone is:

Build the Data Layer.

The first coding task is implementing:

data/
    loader.py

Create a MarketDataLoader class that:

- Downloads historical data
- Supports multiple assets
- Cleans the data
- Validates ticker symbols
- Returns a clean pandas DataFrame

Do not skip explanations.

Explain the mathematics where appropriate.

Explain software architecture decisions.

Treat this as a mentoring journey rather than simply generating code.








If you start a completely new ChatGPT conversation tomorrow

Paste this as your first message:

Resume my QuantPortfolio project from the latest checkpoint. We have completed Git initialization and the Conda environment setup. The project is at C:\Users\dipak\PycharmProjects\QuantPortfolio. Anaconda is at C:\Users\dipak\Projects\Anaconda, and the active environment is quantportfolio with Python 3.12.13. NumPy, pandas, SciPy, and pytest are installed. Next, configure/verify the PyCharm interpreter, establish the src/quantportfolio package structure, make the first Git checkpoint, and then begin the Data Layer. Continue as a mentor: explain the architecture and mathematics before writing code, and proceed one step at a time.












Absolutely. The easiest way is to give me a **resume prompt that contains the project state and exact stopping point**.

You can save this and paste it when you return:

> **Resume my QuantPortfolio project from Step 8.**
>
> Project location: `C:\Users\dipak\PycharmProjects\QuantPortfolio`
>
> Environment:
>
> * Conda environment: `quantportfolio`
> * Python: 3.12.13
> * Anaconda: `C:\Users\dipak\Projects\Anaconda`
> * NumPy, pandas, SciPy, pytest installed
> * PyCharm interpreter configured and working
>
> Completed:
>
> * Git initialized
> * Project/package structure established using `src/quantportfolio`
> * `pyproject.toml` configured with setuptools and `where = ["src"]`
> * Editable package installation working with `python -m pip install -e .`
> * `MarketData` model created
> * OHLCV validation implemented
> * Timestamp validation implemented
> * UTC timestamp normalization implemented
> * Deterministic sorting by `(timestamp, symbol)` implemented
> * `prepare_market_data()` pipeline implemented
> * `DataSource` Protocol/interface created under `data/sources/base.py`
> * Git Checkpoint 1 completed
> * Git Checkpoint 2 completed
> * Git Checkpoint 3 is the current milestone being prepared
>
> Current test status: **10 tests passed** before the latest Step 8 test.
>
> **We stopped at Step 8.**
>
> The immediate next task is to add the canonical-column test to `tests/data/test_pipeline.py`, run `pytest` expecting **11 passed**, then make Git Checkpoint 3 with:
>
> `git add .`
>
> `git commit -m "Establish data source abstraction"`
>
> After that, continue with the DataSource/provider architecture.
>
> **Mentoring style:** Continue exactly as before. Explain the architecture and mathematics first, then give me one step at a time. Don't jump ahead or dump the entire implementation at once. Verify each step before proceeding.

### Even shorter version

If you don't want to paste all that every time, you can simply say:

> **Resume QuantPortfolio from Step 8, using our previous project context. We stopped immediately before adding the canonical-column test. Continue as my mentor, one step at a time, explaining architecture and mathematics before code.**

Since you've explicitly asked me to remember/continue this project context, I'll also save the current checkpoint so you have a persistent reference for future conversations.




DATE: 11 Aug 2026

Absolutely. Use this as your resume prompt next time:

> **Resume QuantPortfolio from Step 10, using our previous project context.**
>
> We have completed:
>
> * Git initialization and Checkpoint 1
> * Conda environment `quantportfolio` with Python 3.12.13
> * PyCharm interpreter configuration
> * `src/quantportfolio` package structure
> * Data Layer architecture
> * Canonical market-data schema
> * `MarketData` model and validation
> * Data normalization
> * `DataSource` interface
> * yfinance 1.5.2 integration for prototyping
> * `YahooDataSource`
> * Single-symbol and multi-symbol Yahoo mapping
> * Explicit missing-symbol detection
> * Deterministic unit tests for Yahoo mapping and missing symbols
>
> **Current status: 14/14 pytest cases passed and the working tree is clean.**
>
> We stopped immediately before **Step 10: observation-level missing data**.
>
> Resume from exactly there. **Do not repeat completed work.**
>
> Continue as my QuantPortfolio mentor, **one step at a time**. Before writing code, explain the architecture, the data-quality policy, and the relevant mathematics. Prefer the safest professional design rather than the quickest implementation.
>
> The project is located at:
> `C:\Users\dipak\PycharmProjects\QuantPortfolio`
>
> Anaconda:
> `C:\Users\dipak\Projects\Anaconda`
>
> Active environment:
> `quantportfolio`
>
> Current test baseline:
> **14 passed**
>
> **Start with Step 10 only. Do not proceed to Step 11 until I confirm the current step is working.**
> 
> 
> 
> # Date 16 Aug, 2026
> 
> Resume my QuantPortfolio project from the latest checkpoint, using our previous project context.

Project:
QuantPortfolio — a professional-grade quantitative portfolio optimization platform.

Project location:
C:\Users\dipak\PycharmProjects\QuantPortfolio

Anaconda:
C:\Users\dipak\Projects\Anaconda

Environment:
quantportfolio

Python:
3.12.13

Current data provider:
yfinance 1.5.2 for prototyping.
We will keep the data-source architecture provider-independent so that yfinance can be replaced later.

COMPLETED WORK:

1. Project setup
- Git initialized
- Git checkpoints established
- Conda environment configured
- PyCharm interpreter configured
- src/quantportfolio package structure established

2. Data Layer
- Canonical OHLCV schema established
- MarketData model implemented
- Structural and numerical validation implemented
- Missing OHLCV detection
- Non-numeric OHLCV detection
- Duplicate observation detection
- Timestamp validation
- OHLC consistency checks
- Timestamp normalization to UTC
- Market-data sorting by timestamp and symbol
- Data preparation pipeline implemented

3. Data source architecture
- DataSource interface implemented
- yfinance 1.5.2 selected for prototyping
- YahooDataSource implemented
- Single-symbol Yahoo mapping
- Multi-symbol Yahoo mapping
- Explicit missing-symbol detection
- Deterministic Yahoo mapping tests

4. Return Engine
- ReturnData model implemented
- Simple returns implemented
- Returns calculated independently per symbol
- Missing first-return observation handled correctly
- ReturnData integration with MarketData completed

5. Statistics Engine
Completed:
- Mean returns
- Sample volatility
- Covariance matrix
- Correlation matrix

Mathematical conventions established:
- Historical volatility uses sample standard deviation (ddof=1)
- Covariance uses sample covariance
- Missing observations are handled appropriately
- No information is incorrectly converted into zero
- Covariance matrix is symmetric
- Covariance diagonal represents variance
- Correlation is normalized covariance
- Perfect positive correlation = +1
- Perfect negative correlation = -1
- Undefined correlation due to zero variance remains NaN

CURRENT TEST STATUS:
37/37 pytest tests passed.

Git:
The Statistics Engine checkpoint has been completed.
The working tree was clean after the checkpoint.

CURRENT ARCHITECTURAL POSITION:

Raw Market Data
    ↓
Data Layer
    ↓
MarketData
    ↓
Return Engine
    ↓
ReturnData
    ↓
Statistics Engine
    ├── Mean return μ
    ├── Volatility σ
    ├── Covariance Σ
    └── Correlation ρ
    ↓
[WE ARE HERE]
    ↓
Portfolio Mathematics
    ↓
Portfolio Construction
    ↓
Portfolio Optimization
    ↓
Constraints
    ↓
Backtesting
    ↓
Risk / Performance Analytics
    ↓
Production hardening / reporting

NEXT DEVELOPMENT STEP:

Start the Portfolio Mathematics layer.

Do NOT repeat any completed work.

Begin with portfolio weights and explain the architecture and mathematics BEFORE writing code.

The first mathematical concepts should be:

Portfolio weight vector:

w = [w1, w2, ..., wN]^T

Expected portfolio return:

E[Rp] = w^T μ

Portfolio variance:

σp² = w^T Σ w

Portfolio volatility:

σp = sqrt(w^T Σ w)

Explain:
- what the weight vector represents
- why weights must correspond to the asset ordering in μ and Σ
- the mathematical dimensions/shapes of w, μ, and Σ
- why portfolio variance is quadratic rather than simply a weighted average of individual variances
- how covariance creates diversification benefits

Then implement the smallest safe component and its tests.

IMPORTANT WORKFLOW:
- Act as my QuantPortfolio mentor.
- Proceed ONE step at a time.
- Explain architecture and mathematics before code.
- Prefer professional, robust design over the quickest implementation.
- Do not move to the next step until I confirm the current step works.
- Give me exact file paths and exact code placement instructions.
- When tests fail, explain WHY before changing code.
- Keep the architecture provider-independent.
- Maintain deterministic unit tests.
- After completing each major architectural component, create a Git checkpoint.

Start now with the first step of Portfolio Mathematics.


# DATE 19 Aug, 2026
Resume my QuantPortfolio project from the latest checkpoint using our previous project context.

PROJECT
QuantPortfolio — a professional-grade quantitative portfolio optimization platform.

PROJECT LOCATION
C:\Users\dipak\PycharmProjects\QuantPortfolio

ANACONDA
C:\Users\dipak\Projects\Anaconda

CONDA ENVIRONMENT
quantportfolio

PYTHON
3.12.13

DATA PROVIDER
yfinance 1.5.2 for prototyping.
Keep the data-source architecture provider-independent so yfinance can be replaced later.

==================================================
COMPLETED WORK
==================================================

1. PROJECT SETUP
- Git initialized
- Git checkpoints established
- Conda environment configured
- PyCharm interpreter configured
- src/quantportfolio package structure established

2. DATA LAYER
- Canonical OHLCV schema
- MarketData model
- Structural and numerical validation
- Missing OHLCV detection
- Non-numeric OHLCV detection
- Duplicate (timestamp, symbol) detection
- Timestamp validation
- OHLC consistency checks
- Timestamp normalization to UTC
- Market-data sorting
- Data preparation pipeline

3. DATA SOURCE ARCHITECTURE
- DataSource interface
- yfinance 1.5.2 prototype provider
- YahooDataSource
- Single-symbol Yahoo mapping
- Multi-symbol Yahoo mapping
- Explicit missing-symbol detection
- Deterministic Yahoo mapping tests

4. RETURN ENGINE
- ReturnData model
- Simple returns
- Returns calculated independently per symbol
- Missing first-return observation handled correctly
- MarketData → ReturnData integration

5. STATISTICS ENGINE
Completed:
- Mean returns
- Volatility
- Covariance matrix
- Correlation matrix

Established conventions:
- Sample standard deviation
- Sample covariance
- Proper missing-observation handling
- Covariance symmetry
- Correlation symmetry
- Perfect positive correlation = +1
- Perfect negative correlation = -1
- Undefined correlation from zero variance remains NaN

6. PORTFOLIO MATHEMATICS
Completed:
- PortfolioWeights model
- Symbol-indexed portfolio weights
- Weight validation
- Unique-symbol validation
- Numeric-weight validation
- Missing-weight validation
- Fully-invested constraint: sum(w) = 1
- Expected portfolio return
- Portfolio variance
- Portfolio volatility
- Symbol alignment between weights and returns
- Symbol alignment for covariance matrices
- Missing asset detection
- Mathematical consistency between variance and volatility

CORE EQUATIONS COMPLETED

Expected portfolio return:

μp = wᵀμ

Portfolio variance:

σp² = wᵀΣw

Portfolio volatility:

σp = sqrt(wᵀΣw)

==================================================
CURRENT STATUS
==================================================

Current test baseline:

51/51 tests passed.

The Portfolio Mathematics checkpoint has been completed.

The latest recommended Git commit message was:

"Add portfolio return and risk calculations"

The working tree should be clean after the checkpoint.

==================================================
CURRENT ARCHITECTURE
==================================================

Raw Market Data
      ↓
Data Layer
      ↓
MarketData
      ↓
Return Engine
      ↓
ReturnData
      ↓
Statistics Engine
      ├── μ Mean Return
      ├── σ Volatility
      ├── Σ Covariance
      └── ρ Correlation
      ↓
Portfolio Mathematics
      ├── Weights
      ├── Portfolio Return
      ├── Portfolio Variance
      └── Portfolio Volatility
      ↓
★ NEXT: PORTFOLIO CONSTRAINTS
      ↓
Optimization Engine
      ↓
Efficient Frontier
      ↓
Portfolio Selection
      ↓
Backtesting
      ↓
Risk & Performance Analytics
      ↓
Production Hardening
      ↓
Reporting / API

==================================================
NEXT DEVELOPMENT STAGE
==================================================

Resume with:

STEP 15 — PORTFOLIO CONSTRAINTS

Do NOT repeat any completed work.

Start with the mathematics and architecture of portfolio constraints BEFORE writing code.

Explain:
- Why constraints are necessary in portfolio optimization
- Fully-invested constraint
- Long-only constraint
- Lower and upper weight bounds
- How constraints differ from the PortfolioWeights model
- Why constraints belong to the optimization layer rather than the basic weight representation
- How constraints will eventually be passed to scipy.optimize
- The difference between a mathematically valid portfolio and an allowed portfolio under a specific investment mandate

Initially focus on these constraints:

1. Sum of weights = 1
2. Long-only: wᵢ ≥ 0
3. Individual upper bounds
4. Individual lower bounds

Do not implement all constraints at once.

Proceed ONE STEP AT A TIME.

==================================================
MENTORING RULES
==================================================

Act as my QuantPortfolio mentor.

- Do not repeat completed work.
- Explain architecture and mathematics before code.
- Give exact file paths.
- Give exact code placement instructions.
- Prefer professional and robust design over the quickest implementation.
- Use test-driven development.
- Explain WHY when a test fails before changing code.
- Preserve symbol-based alignment.
- Never silently assume missing financial data.
- Keep the architecture provider-independent.
- Do not move to the next step until I confirm the current step works.
- Create a Git checkpoint after each major architectural component.

Start now with STEP 15 — Portfolio Constraints, beginning with the architecture and mathematics only.

“Resume QuantPortfolio from Step 15 — Portfolio Constraints. We have completed the Data Layer, YahooDataSource, Return Engine, Statistics Engine, and Portfolio Mathematics. Current baseline is 51/51 tests passed and the latest Git checkpoint is complete. Do not repeat completed work. Continue as my mentor, explaining mathematics and architecture before code, one step at a time. Start with the theory of portfolio constraints only.”



# DATE Aug, 20, 2026
Resume my QuantPortfolio project from the latest checkpoint.

Project: C:\Users\dipak\PycharmProjects\QuantPortfolio
Conda environment: quantportfolio
Python: 3.12.13

Current baseline: 79/79 tests passed.
Completed: Data Layer, YahooDataSource, Return Engine, Statistics Engine, Portfolio Mathematics, Portfolio Constraints, combined mandate validation, and SciPy constraint adapter.

Next stage: Optimization Engine.
Start with constrained minimum-variance optimization.

Act as my QuantPortfolio mentor:
- Explain mathematics and architecture before code.
- Then provide exact test-first code and file paths together.
- Preserve symbol-based alignment.
- Do not silently assume missing financial data.
- Proceed one step at a time.
- Create a Git checkpoint after each major component.


# DATE 22 Aug, 2026
Resume my QuantPortfolio project from the latest checkpoint.

PROJECT
-------
Project: C:\Users\dipak\PycharmProjects\QuantPortfolio
Conda environment: quantportfolio
Python: 3.12.13
OS: Windows

PROJECT PURPOSE
---------------
QuantPortfolio is a modular quantitative portfolio research platform.

The intended end-user workflow is:

Market Data
    ↓
Data Validation / Normalization
    ↓
Returns
    ↓
Statistics
    ↓
Portfolio Mathematics
    ↓
Portfolio Constraints
    ↓
Optimization
    ↓
Efficient Frontier
    ↓
Portfolio Selection
    ↓
Walk-forward Backtesting
    ↓
Risk & Performance Analytics
    ↓
Reporting / API / UI

The platform should eventually support NSE stocks as well as other markets through
provider-specific data sources while keeping the quantitative/optimization layers
market-agnostic.

CURRENT PROJECT STATUS
---------------------
Completed:
- Data layer and provider architecture
- YahooDataSource
- Return engine
- Statistics engine
- Portfolio mathematics
- Portfolio constraints
- Combined mandate validation
- SciPy constraint adapter
- Core optimization engine
- Constrained minimum-variance optimization
- Constrained maximum-Sharpe optimization
- Target-return optimization
- Target-volatility optimization
- Efficient frontier generation
- Frontier portfolio selection
- Backtesting foundation
- Rebalance scheduling
- Look-ahead protection
- Holding-period portfolio returns
- Backtest strategy interface
- Turnover calculation
- Symbol-aligned turnover
- Transaction costs
- Initial portfolio formation
- Portfolio value calculation
- BacktestResult
- Rolling backtest engine

LATEST KNOWN TEST STATUS
------------------------
147 tests passed.

IMPORTANT:
The exact current test count may have changed if I continue development.
Always run the test suite before deciding the next implementation step.

LATEST GIT HISTORY
------------------
The recent checkpoints included:

e3325c9 Add holding-period portfolio return calculation
13c5f5c Add backtest configuration and rebalance scheduling
2a45f54 Add efficient frontier portfolio selection
e06420f Add efficient frontier generation
be58af0 Add constrained target-volatility optimization
0121bf0 Add constrained target-return optimization
cc7190d Extract shared optimization utilities
e90db0b Add constrained maximum Sharpe optimization
92896a3 Add optimization result model
8ca707b Add constrained minimum-variance optimization

WORKING TREE
------------
The project may contain modifications to projectsummary.md.
Do not discard changes automatically.

CURRENT ROADMAP
---------------
| Area | Status |
|------|--------|
| Data layer and provider architecture | Complete |
| Return engine | Complete |
| Statistics engine | Complete |
| Portfolio mathematics | Complete |
| Portfolio constraints and SciPy adapter | Complete |
| Core optimization engine | Complete |
| Efficient frontier | Complete |
| Frontier portfolio selection | Complete |
| Backtesting | In progress |
| Risk and performance analytics | Remaining |
| Production hardening | Remaining |
| Reporting / API / UI | Remaining |

BACKTESTING CURRENT SCOPE
-------------------------
Backtesting is the current active development phase.

The backtesting architecture currently includes:

src/quantportfolio/backtesting/
    models.py
    validation.py
    schedule.py
    returns.py
    capital.py
    costs.py
    engine.py
    __init__.py

Core models include:

BacktestConfig
RebalanceWindow
BacktestResult

The strategy interface is conceptually:

BacktestStrategy = Callable[
    [ReturnData, RebalanceWindow],
    PortfolioWeights,
]

The backtest must remain walk-forward and must NEVER expose future
holding-period observations to the strategy.

IMPORTANT DESIGN PRINCIPLES
---------------------------
1. Explain the mathematics and architecture BEFORE writing code.

2. Use test-first development:
   - Define the intended behaviour.
   - Add tests.
   - Run tests.
   - Implement the smallest correct change.
   - Run the full test suite.
   - Fix regressions.
   - Only then checkpoint.

3. Proceed ONE logical component at a time.

4. Preserve symbol-based alignment everywhere.
   Never rely on positional ordering when symbols are available.

5. Never silently assume missing financial data.
   Missing observations, missing assets, duplicate observations,
   NaN values, invalid weights, etc. should have explicit behaviour.

6. Do not weaken existing validation merely to make a test pass.

7. Preserve backward compatibility with existing public interfaces unless
   there is a strong architectural reason to change them.

8. Prefer explicit domain models over loose dictionaries.

9. Keep data, portfolio mathematics, optimization and backtesting layers
   separated.

10. Avoid premature UI/API work until the quantitative core is complete.

11. After each MAJOR component:
       - run the complete pytest suite
       - verify the result
       - update projectsummary.md if appropriate
       - create a Git checkpoint commit

12. Never silently change project architecture.

CURRENT DEVELOPMENT PRIORITY
----------------------------
Finish Backtesting v1 completely.

The definition of done for Backtesting v1 is:

"Given historical returns, a strategy, portfolio constraints and
transaction costs, QuantPortfolio can perform a reliable walk-forward
simulation without look-ahead bias and produce complete, auditable
portfolio results."

After Backtesting v1 is complete:

NEXT MAJOR PHASE
----------------
Risk & Performance Analytics.

Likely scope:

Performance:
- cumulative return
- total return
- annualized return
- CAGR
- geometric return

Risk:
- volatility
- downside deviation
- maximum drawdown
- drawdown duration
- VaR
- Expected Shortfall / CVaR

Risk-adjusted performance:
- Sharpe ratio
- Sortino ratio
- Calmar ratio
- Information ratio

Portfolio risk decomposition:
- marginal contribution to risk
- component contribution to risk
- risk contribution

LONG-TERM PRODUCT VISION
------------------------
QuantPortfolio should eventually allow an end user to:

1. Select a universe of stocks/assets.
2. Select historical data.
3. Define portfolio constraints.
4. Select an optimization objective.
5. Generate a candidate portfolio.
6. View expected return/risk.
7. Generate an efficient frontier.
8. Backtest the strategy.
9. Include transaction costs.
10. Analyze drawdowns and risk.
11. Compare strategies.
12. Generate reports.
13. Eventually access the system through an API/UI.

NSE SUPPORT
-----------
NSE stocks are an intended future capability.

The architecture should support:

NSE DataSource
YahooDataSource
Future data providers

through the existing data-source abstraction.

Important architectural principle:

"NSE is a data/provider concern; portfolio construction and optimization
are market-agnostic quantitative concerns."

Do NOT create NSE-specific optimization logic.

MENTORING STYLE
---------------
Act as my QuantPortfolio mentor.

For every next component:

1. First explain:
   - Why we need it
   - End-user value
   - Mathematical definition
   - Architectural placement
   - Important edge cases

2. Then specify:
   - Exact file path
   - Exact tests to add/change
   - Exact implementation

3. Ask me to run the tests when necessary, or provide the exact command.

4. If a test fails:
   - diagnose the root cause
   - explain why
   - provide the minimal correct fix
   - don't simply patch the assertion

5. Once the component is correct:
   - run the full suite
   - confirm test count
   - update projectsummary.md
   - create a Git checkpoint

DO NOT jump several components ahead.

FIRST ACTION
------------
Before implementing anything:

1. Inspect the current repository structure.
2. Inspect git status.
3. Inspect the latest git log.
4. Run the complete test suite.
5. Determine exactly where the project currently stands.
6. Identify the NEXT logical backtesting component.
7. Explain its mathematics and architecture first.
8. Then proceed test-first.

Do not assume that the previous test count or Git commit is still current.
Verify everything from the repository.












