from quantportfolio.data.sources.yahoo import (
    YahooDataSource,
)


def get_data_source() -> YahooDataSource:
    """
    Return the production market-data source.

    Kept as a dependency so API tests can replace it
    without accessing the internet.
    """

    return YahooDataSource()