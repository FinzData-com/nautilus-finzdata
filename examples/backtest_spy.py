"""Fill a NautilusTrader ParquetDataCatalog with FinzData bars and read them back.
pip install nautilus-finzdata; export FINZDATA_API_KEY=... (free key: https://finzdata.com/account?ref=github-nautilus)"""
from nautilus_finzdata import FinzDataLoader
from nautilus_trader.persistence.catalog import ParquetDataCatalog

FinzDataLoader().to_catalog("catalog", symbols=["AAPL", "SPY"], start="2025-10-27", end="2026-10-23", futures=["ES"])
catalog = ParquetDataCatalog("catalog")
bars = catalog.bars(bar_types=["SPY.FINZDATA-1-DAY-LAST-EXTERNAL"])
print(len(bars), "SPY daily bars, last close", bars[-1].close)
# Backtest: BacktestNode with BacktestDataConfig(catalog_path="catalog", data_cls=Bar, bar_types=["SPY.FINZDATA-1-DAY-LAST-EXTERNAL"])
