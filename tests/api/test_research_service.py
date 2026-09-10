from datetime import date

import pytest

from quantportfolio.api.models import (
    ResearchRequest,
)
from quantportfolio.api.research import (
    _build_strategy,
)
from quantportfolio.strategy.equal_weight import (
    EqualWeightStrategy,
)
from quantportfolio.strategy.maximum_sharpe import (
    MaximumSharpeStrategy,
)
from quantportfolio.strategy.minimum_variance import (
    MinimumVarianceStrategy,
)


def _build_request(
    strategy: str,
) -> ResearchRequest:
    return ResearchRequest(
        symbols=[
            "RELIANCE.NS",
            "TCS.NS",
        ],
        start_date=date(
            2024,
            1,
            1,
        ),
        end_date=date(
            2025,
            1,
            1,
        ),
        strategy=strategy,
    )


def test_build_equal_weight_strategy():
    result = _build_strategy(
        _build_request(
            "equal_weight"
        )
    )

    assert isinstance(
        result,
        EqualWeightStrategy,
    )


def test_build_minimum_variance_strategy():
    result = _build_strategy(
        _build_request(
            "minimum_variance"
        )
    )

    assert isinstance(
        result,
        MinimumVarianceStrategy,
    )


def test_build_maximum_sharpe_strategy():
    result = _build_strategy(
        _build_request(
            "maximum_sharpe"
        )
    )

    assert isinstance(
        result,
        MaximumSharpeStrategy,
    )


def test_build_strategy_rejects_unknown_strategy():
    with pytest.raises(
        ValueError,
        match="Unsupported strategy",
    ):
        _build_strategy(
            _build_request(
                "magic_strategy"
            )
        )