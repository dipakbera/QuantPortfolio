import quantportfolio.research as research


def test_research_public_api_exposes_core_workflows():
    assert callable(
        research.evaluate_backtest
    )
    assert callable(
        research.compare_strategies
    )
    assert callable(
        research.compare_with_benchmark
    )


def test_research_public_api_exposes_core_models():
    assert research.ResearchResult is not None
    assert research.StrategyComparisonResult is not None
    assert research.BenchmarkComparisonResult is not None

def test_research_public_api_exposes_research_workflow():
    assert callable(
        research.run_research_workflow
    )