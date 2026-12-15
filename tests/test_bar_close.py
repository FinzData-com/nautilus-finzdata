"""Offline tests: a bar must never be stamped before its session has ended."""
import pandas as pd

from nautilus_finzdata import FinzDataLoader

ROW = {"open": 10.0, "high": 12.0, "low": 9.0, "close": 11.0, "volume": 5, "contract": "ESU26"}


class Client:
    def prices(self, **kw):
        return pd.DataFrame([{"date": "2026-01-06", **ROW}, {"date": "2026-07-06", **ROW}])

    def futures(self, interval=None, **kw):
        if interval == "1d":
            return self.prices()
        return pd.DataFrame([{"ts": "2026-07-06T16:00:00", **ROW}])


def closes(bars):
    return [pd.Timestamp(b.ts_init, tz="UTC").tz_convert("America/New_York").strftime("%m-%d %H:%M") for b in bars]


def test_daily_stock_bars_close_at_1600():
    assert closes(FinzDataLoader(client=Client()).bars("ABC", "2026-01-01", "2026-07-06")) == ["01-06 16:00", "07-06 16:00"]


def test_daily_futures_bars_close_at_1700():
    loader = FinzDataLoader(client=Client())
    assert closes(loader.future_bars("es", "2026-01-01", "2026-07-06")) == ["01-06 17:00", "07-06 17:00"]


def test_daily_bar_is_not_known_before_the_last_hourly_bar():
    loader = FinzDataLoader(client=Client())
    daily = loader.future_bars("ES", "2026-07-06", "2026-07-06")[-1]
    hourly = loader.future_bars("ES", "2026-07-06", "2026-07-06", interval="1hour")[-1]
    assert daily.ts_init >= hourly.ts_init


def test_session_close_can_be_set_per_market():
    spec = {"B": {"multiplier": 1000, "tick_size": 0.01, "currency": "USD", "asset_class": "COMMODITY", "close": "18:00"}}
    assert closes(FinzDataLoader(client=Client(), futures_specs=spec).future_bars("B", "2026-01-01", "2026-07-06"))[0] == "01-06 18:00"
