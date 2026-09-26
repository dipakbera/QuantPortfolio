from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ImportedHolding:
    stock_name: str
    quantity: float
    average_buy_price: float
    buy_value: float

    def __post_init__(self) -> None:
        stock_name = self.stock_name.strip()

        if not stock_name:
            raise ValueError(
                "stock_name cannot be empty."
            )

        for name, value in [
            ("quantity", self.quantity),
            (
                "average_buy_price",
                self.average_buy_price,
            ),
            ("buy_value", self.buy_value),
        ]:
            if not isinstance(
                value,
                (int, float),
            ) or isinstance(
                value,
                bool,
            ):
                raise TypeError(
                    f"{name} must be numeric."
                )

            if not math.isfinite(
                float(value)
            ):
                raise ValueError(
                    f"{name} must be finite."
                )

            if float(value) <= 0:
                raise ValueError(
                    f"{name} must be greater than zero."
                )

        object.__setattr__(
            self,
            "stock_name",
            stock_name,
        )

        object.__setattr__(
            self,
            "quantity",
            float(self.quantity),
        )

        object.__setattr__(
            self,
            "average_buy_price",
            float(
                self.average_buy_price
            ),
        )

        object.__setattr__(
            self,
            "buy_value",
            float(self.buy_value),
        )