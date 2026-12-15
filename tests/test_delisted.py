"""Offline tests: delisted stocks load by their old ticker, and an empty answer explains itself."""
import pandas as pd
import pytest

from nautilus_finzdata import FinzDataLoader, FinzDataPlanError

BAR = {"open": 10.0, "high": 12.0, "low": 9.0, "close": 11.0, "volume": 5}


class Client:
    def prices(self, symbol, **kw):
        return pd.DataFrame([{"date": "2022-10-26", **BAR}] if symbol == "GONE-DELISTED" else [])

    def minutes(self, symbol, **kw):
        return pd.DataFrame([{"ts": "2022-10-26T09:30:00", **BAR}] if symbol == "GONE-DELISTED" else [])


@pytest.mark.parametrize("interval", ["1day", "5min"])
def test_old_ticker_works(interval):
    (bar,) = FinzDataLoader(client=Client()).bars("GONE", "2022-10-01", "2022-10-31", interval)
    assert str(bar.bar_type.instrument_id) == "GONE.FINZDATA"


def test_empty_answer_names_the_symbol():
    with pytest.raises(FinzDataPlanError, match="No bars for NOPE"):
        FinzDataLoader(client=Client()).bars("NOPE", "2022-10-01", "2022-10-31")
