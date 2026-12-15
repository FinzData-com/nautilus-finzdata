"""
FinzData loader for NautilusTrader backtests.

Example:
    from nautilus_finzdata import FinzDataLoader
    loader = FinzDataLoader()
    stats = loader.to_catalog("catalog", symbols=["AAPL","SPY"], start="2025-10-27",
      end="2026-10-23", futures=["ES"])
    from nautilus_trader.backtest.node import BacktestNode
    from nautilus_trader.persistence.catalog import ParquetDataCatalog
    catalog = ParquetDataCatalog("catalog")
    node = BacktestNode(config, catalog=catalog)
"""

import pandas as pd
from zoneinfo import ZoneInfo

from nautilus_trader.model.identifiers import InstrumentId, Symbol, Venue
from nautilus_trader.model.instruments import Equity, FuturesContract
from nautilus_trader.model.objects import Price, Quantity
from nautilus_trader.model.currencies import USD, EUR
from nautilus_trader.model.currencies import Currency as CurrencyClass
from nautilus_trader.model.enums import AssetClass
from nautilus_trader.model.data import BarType
from nautilus_trader.persistence.wranglers import BarDataWrangler
from nautilus_trader.persistence.catalog import ParquetDataCatalog

import finzdata


__version__ = "0.1.9"


class FinzDataPlanError(RuntimeError):
    pass


FUTURES_SPECS = {
    "ES": {"multiplier": 50, "tick_size": 0.25, "currency": "USD", "asset_class": "INDEX", "exchange": "XCME"},
    "MES": {"multiplier": 5, "tick_size": 0.25, "currency": "USD", "asset_class": "INDEX", "exchange": "XCME"},
    "NQ": {"multiplier": 20, "tick_size": 0.25, "currency": "USD", "asset_class": "INDEX", "exchange": "XCME"},
    "MNQ": {"multiplier": 2, "tick_size": 0.25, "currency": "USD", "asset_class": "INDEX", "exchange": "XCME"},
    "YM": {"multiplier": 5, "tick_size": 1, "currency": "USD", "asset_class": "INDEX", "exchange": "XCBT"},
    "RTY": {"multiplier": 50, "tick_size": 0.1, "currency": "USD", "asset_class": "INDEX", "exchange": "XCME"},
    "M2K": {"multiplier": 5, "tick_size": 0.1, "currency": "USD", "asset_class": "INDEX", "exchange": "XCME"},
    "CL": {"multiplier": 1000, "tick_size": 0.01, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XNYM"},
    "MCL": {"multiplier": 100, "tick_size": 0.01, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XNYM"},
    "NG": {"multiplier": 10000, "tick_size": 0.001, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XNYM"},
    "RB": {"multiplier": 42000, "tick_size": 0.0001, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XNYM"},
    "HO": {"multiplier": 42000, "tick_size": 0.0001, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XNYM"},
    "PL": {"multiplier": 50, "tick_size": 0.1, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XNYM"},
    "GC": {"multiplier": 100, "tick_size": 0.1, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XCEC"},
    "MGC": {"multiplier": 10, "tick_size": 0.1, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XCEC"},
    "SI": {"multiplier": 5000, "tick_size": 0.005, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XCEC"},
    "HG": {"multiplier": 25000, "tick_size": 0.0005, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XCEC"},
    "ZN": {"multiplier": 1000, "tick_size": 0.015625, "currency": "USD", "asset_class": "DEBT", "exchange": "XCBT"},
    "ZF": {"multiplier": 1000, "tick_size": 0.0078125, "currency": "USD", "asset_class": "DEBT", "exchange": "XCBT"},
    "ZT": {"multiplier": 2000, "tick_size": 0.00390625, "currency": "USD", "asset_class": "DEBT", "exchange": "XCBT"},
    "ZC": {"multiplier": 50, "tick_size": 0.25, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XCBT"},
    "ZS": {"multiplier": 50, "tick_size": 0.25, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XCBT"},
    "ZW": {"multiplier": 50, "tick_size": 0.25, "currency": "USD", "asset_class": "COMMODITY", "exchange": "XCBT"},
    "VX": {"multiplier": 1000, "tick_size": 0.05, "currency": "USD", "asset_class": "INDEX", "exchange": "XCBF"},
    "FDAX": {"multiplier": 25, "tick_size": 0.5, "currency": "EUR", "asset_class": "INDEX", "exchange": "XEUR"},
    "FESX": {"multiplier": 10, "tick_size": 1, "currency": "EUR", "asset_class": "INDEX", "exchange": "XEUR"},
    "E6": {"multiplier": 125000, "tick_size": 0.00005, "currency": "USD", "asset_class": "FX", "exchange": "XCME"},
    "A6": {"multiplier": 100000, "tick_size": 0.00005, "currency": "USD", "asset_class": "FX", "exchange": "XCME"},
    "B6": {"multiplier": 62500, "tick_size": 0.0001, "currency": "USD", "asset_class": "FX", "exchange": "XCME"},
    "J6": {"multiplier": 12500000, "tick_size": 0.0000005, "currency": "USD", "asset_class": "FX", "exchange": "XCME"},
}

_INTERVALS = {
    "1min": (1, "MINUTE"),
    "5min": (5, "MINUTE"),
    "15min": (15, "MINUTE"),
    "30min": (30, "MINUTE"),
    "1hour": (1, "HOUR"),
    "1day": (1, "DAY"),
}


def _precision(tick):
    s = f"{tick:f}".rstrip("0")
    if "." in s:
        return len(s.split(".")[1])
    return 0



def _make_bars(frame, bar_type, instrument):
    """Build Nautilus Bar objects directly (BarDataWrangler fails on pandas' read-only arrays).
    frame: UTC DatetimeIndex (bar close) with float columns open, high, low, close, volume."""
    from nautilus_trader.model.data import Bar
    prec = instrument.price_precision
    out = []
    for ts, row in frame.iterrows():
        ns = int(pd.Timestamp(ts).value)
        vol = row["volume"] if pd.notna(row["volume"]) else 0.0
        o, c = float(row["open"]), float(row["close"])
        h, l = max(float(row["high"]), o, c), min(float(row["low"]), o, c)  # keep OHLC consistent; Bar rejects high < close
        out.append(Bar(bar_type, Price(o, prec), Price(h, prec), Price(l, prec),
                       Price(c, prec), Quantity(max(float(vol), 0.0), 0), ns, ns))
    return out


class FinzDataLoader:
    def __init__(self, client=None, venue: str = "FINZDATA", futures_specs: dict | None = None, api_key: str | None = None):
        self.venue = venue
        self._client = client
        self._api_key = api_key
        self.futures_specs = {**FUTURES_SPECS, **(futures_specs or {})}

    @property
    def client(self):
        if self._client is None:
            self._client = finzdata.Client(api_key=self._api_key)
        return self._client

    def _call(self, fn, **kw):
        try:
            return fn(**kw)
        except Exception as e:
            status = getattr(e, "status", None)
            if status in (402, 403):
                detail = getattr(e, "detail", str(e))
                raise FinzDataPlanError(f"{detail} Intraday bars and full history: https://finzdata.com/shop?ref=nautilus") from e
            if status == 401:
                raise FinzDataPlanError("FinzData needs an API key: set FINZDATA_API_KEY. Free key (email only, 12 months of daily data): https://finzdata.com/account?ref=nautilus") from e
            raise

    def equity(self, symbol):
        instrument_id = InstrumentId(Symbol(symbol), Venue(self.venue))
        return Equity(
            instrument_id=instrument_id,
            raw_symbol=Symbol(symbol),
            currency=USD,
            price_precision=2,
            price_increment=Price.from_str("0.01"),
            lot_size=Quantity.from_int(1),
            ts_event=0,
            ts_init=0,
        )

    def future(self, root, contract=None):
        root = root.upper()
        if root not in self.futures_specs:
            raise ValueError(f"Unknown futures root {root}: pass futures_specs={{'{root}': {{...}}}} with multiplier, tick_size, currency, asset_class")
        spec = self.futures_specs[root]
        currency = CurrencyClass.from_str(spec["currency"])
        asset_class = getattr(AssetClass, spec["asset_class"])
        tick = spec["tick_size"]
        precision = _precision(tick)
        price_increment = Price(tick, precision)
        multiplier = Quantity(spec["multiplier"], 0)
        exchange = spec.get("exchange")  # optional in user-supplied specs
        if contract is None:
            instrument_id = InstrumentId(Symbol(f"{root}.c.0"), Venue(self.venue))
            return FuturesContract(
                instrument_id=instrument_id,
                raw_symbol=Symbol(f"{root}.c.0"),
                currency=currency,
                price_precision=precision,
                price_increment=price_increment,
                multiplier=multiplier,
                lot_size=Quantity.from_int(1),
                underlying=root,
                asset_class=asset_class,
                exchange=exchange,
                activation_ns=int(pd.Timestamp("2007-01-01", tz="UTC").value),
                expiration_ns=int(pd.Timestamp("2099-12-31", tz="UTC").value),
                ts_event=0,
                ts_init=0,
            )
        else:
            df = self._call(self.client.futures_contracts, root=root)
            row = df[df["contract"] == contract]
            if row.empty:
                raise ValueError(f"Contract {contract} not found for root {root}")
            first_date = pd.to_datetime(row.iloc[0]["first_date"]).tz_localize("UTC")
            last_date = pd.to_datetime(row.iloc[0]["last_date"]).tz_localize("UTC")
            instrument_id = InstrumentId(Symbol(contract), Venue(self.venue))
            return FuturesContract(
                instrument_id=instrument_id,
                raw_symbol=Symbol(contract),
                currency=currency,
                price_precision=precision,
                price_increment=price_increment,
                multiplier=multiplier,
                lot_size=Quantity.from_int(1),
                underlying=root,
                asset_class=asset_class,
                exchange=exchange,
                activation_ns=int(first_date.value),
                expiration_ns=int(last_date.value),
                ts_event=0,
                ts_init=0,
            )

    def bars(self, symbol, start, end, interval="1day"):
        if interval in ("1d", "daily"):
            interval = "1day"
        if interval not in _INTERVALS:
            raise ValueError(f"Unsupported interval {interval}. Supported: {list(_INTERVALS.keys())}")
        step, agg = _INTERVALS[interval]
        instrument = self.equity(symbol)
        if interval == "1day":
            df = self._call(self.client.prices, symbol=symbol, start=start, end=end)
            if df.empty and not symbol.endswith("-DELISTED"):  # delisted stocks load by their old ticker
                df = self._call(self.client.prices, symbol=f"{symbol}-DELISTED", start=start, end=end)
            if df.empty:
                if pd.to_datetime(start) < pd.Timestamp.today() - pd.Timedelta(days=365):
                    raise FinzDataPlanError(f"No bars for {symbol} from {start} to {end}. Check the symbol and dates, and that your key covers them. Free keys cover the last 12 months; full history: https://finzdata.com/shop?ref=nautilus")
                return []
            dates = (pd.to_datetime(df["date"]).dt.normalize() + pd.Timedelta(hours=16)).dt.tz_localize("America/New_York")  # daily bar = 16:00 New York close
            df["timestamp"] = dates.dt.tz_convert("UTC")
        else:
            df = self._call(self.client.minutes, symbol=symbol, start=start, end=end, interval=interval)
            if df.empty and not symbol.endswith("-DELISTED"):
                df = self._call(self.client.minutes, symbol=f"{symbol}-DELISTED", start=start, end=end, interval=interval)
            if df.empty:
                if pd.to_datetime(start) < pd.Timestamp.today() - pd.Timedelta(days=365):
                    raise FinzDataPlanError(f"No bars for {symbol} from {start} to {end}. Check the symbol and dates, and that your key covers them. Free keys cover the last 12 months; full history: https://finzdata.com/shop?ref=nautilus")
                return []
            ts = pd.to_datetime(df["ts"]).dt.tz_localize("America/New_York")
            delta = pd.Timedelta(**{{"MINUTE": "minutes", "HOUR": "hours"}[agg]: step})  # bar close = open + interval
            df["timestamp"] = (ts + delta).dt.tz_convert("UTC")
        frame = pd.DataFrame({
            "timestamp": df["timestamp"],
            "open": df["open"].astype(float),
            "high": df["high"].astype(float),
            "low": df["low"].astype(float),
            "close": df["close"].astype(float),
            "volume": df["volume"].astype(float),
        }).sort_values("timestamp").set_index("timestamp")  # the wrangler needs a UTC DatetimeIndex
        bar_type = BarType.from_str(f"{instrument.id}-{step}-{agg}-LAST-EXTERNAL")
        return _make_bars(frame, bar_type, instrument)

    def future_bars(self, root, start, end, interval="1day", contract=None):
        if interval in ("1d", "daily"):
            interval = "1day"
        if interval not in _INTERVALS:
            raise ValueError(f"Unsupported interval {interval}. Supported: {list(_INTERVALS.keys())}")
        step, agg = _INTERVALS[interval]
        instrument = self.future(root, contract)
        finz_interval = "1d" if interval == "1day" else interval
        df = self._call(self.client.futures, root=root, contract=contract, continuous=contract is None, interval=finz_interval, adjust="none", start=start, end=end)
        if contract and "contract" in df.columns:
            df = df[df["contract"] == contract]
        if df.empty:
            if pd.to_datetime(start) < pd.Timestamp.today() - pd.Timedelta(days=365):
                raise FinzDataPlanError(f"No bars for {contract or root} from {start} to {end}. Check the symbol and dates, and that your key covers them. Free keys cover the last 12 months; full history: https://finzdata.com/shop?ref=nautilus")
            return []
        if interval == "1day":
            # a daily futures bar includes trading up to the end of the Globex session, 17:00 New York
            close = pd.Timedelta(self.futures_specs[root.upper()].get("close", "17:00") + ":00")
            dates = (pd.to_datetime(df["date"]).dt.normalize() + close).dt.tz_localize("America/New_York")
            df["timestamp"] = dates.dt.tz_convert("UTC")
        else:
            ts_col = "ts" if "ts" in df.columns else "date"
            ts = pd.to_datetime(df[ts_col]).dt.tz_localize("America/New_York")
            delta = pd.Timedelta(**{{"MINUTE": "minutes", "HOUR": "hours"}[agg]: step})  # bar close = open + interval
            df["timestamp"] = (ts + delta).dt.tz_convert("UTC")
        frame = pd.DataFrame({
            "timestamp": df["timestamp"],
            "open": df["open"].astype(float),
            "high": df["high"].astype(float),
            "low": df["low"].astype(float),
            "close": df["close"].astype(float),
            "volume": df["volume"].astype(float),
        }).sort_values("timestamp").set_index("timestamp")  # the wrangler needs a UTC DatetimeIndex
        bar_type = BarType.from_str(f"{instrument.id}-{step}-{agg}-LAST-EXTERNAL")
        return _make_bars(frame, bar_type, instrument)

    def to_catalog(self, path, symbols=(), start=None, end=None, interval="1day", futures=()):
        catalog = ParquetDataCatalog(path)
        instruments = []
        all_bars = []
        n_instruments = 0
        n_bars = 0
        for sym in symbols:
            inst = self.equity(sym)
            instruments.append(inst)
            bars = self.bars(sym, start, end, interval)
            if bars:
                all_bars.extend(bars)
                n_bars += len(bars)
            n_instruments += 1
        for root in futures:
            inst = self.future(root, contract=None)
            instruments.append(inst)
            bars = self.future_bars(root, start, end, interval, contract=None)
            if bars:
                all_bars.extend(bars)
                n_bars += len(bars)
            n_instruments += 1
        if instruments:
            catalog.write_data(instruments)
        for inst in instruments:
            bars_for_inst = [b for b in all_bars if b.bar_type.instrument_id == inst.id]
            if bars_for_inst:
                catalog.write_data(bars_for_inst)
        return {"instruments": n_instruments, "bars": n_bars}
