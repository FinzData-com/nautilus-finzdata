<p align="center"><a href="https://finzdata.com/nautilus?ref=github-nautilus"><img src="https://finzdata.com/assets/brand/finzdata-logo-tagline-square-dark.png" alt="FinzData: Clean Data. Real Insights. Real Alpha." width="300"></a></p>

# nautilus-finzdata

**Point-in-time, survivorship-free market data for NautilusTrader**, plus the full FinzData catalogue: options, dealer gamma, tick trades, FX, crypto, indexes, macro vintages, corporate actions, security master, buybacks and Research Master.

`pip install nautilus-finzdata` and one call fills a NautilusTrader `ParquetDataCatalog` with bars for 16,000+ US stocks (delisted included), 5,100+ ETFs and 139 futures markets with every contract since 2007.

Guide: https://finzdata.com/nautilus · Free key: https://finzdata.com/account?ref=github-nautilus · All products: https://finzdata.com/shop?ref=github-nautilus

> **Our commitment is simple: the best breadth and depth of data in the industry, at the best value.** We spend hundreds of engineering hours so that you have the best data in the industry, and we are your partner in this journey. Support: info@finzdata.com

## NautilusTrader Integration

FinzData supports integration with NautilusTrader, an independent open-source algorithmic trading platform.

NautilusTrader is developed by Nautech Systems Pty Ltd. FinzData is an independent platform and is not affiliated with, endorsed by, or officially supported by Nautech Systems Pty Ltd.

All trademarks belong to their respective owners.

## Why FinzData

People trade to make money, and a backtest decides where that money goes. NautilusTrader replays exactly the data you give it, so its event-driven engine is only as honest as your universe.

- **No survivorship bias.** Every US stock that has traded on NYSE and Nasdaq since January 2000, including the 8,000+ that later delisted, so bankruptcies and buyouts stay in your results. Load them by their old ticker: `loader.bars("TWTR", "2022-01-01", "2022-10-27")`.
- **No look-ahead.** Bars are stamped at their close (daily stock and ETF bars at 16:00 New York, daily futures bars at 17:00, when the Globex session ends), so a strategy never sees a bar early. Fundamentals, macro values and corporate events carry the date they became public.
- **Futures completeness.** Every contract since 2007 for 139 markets, plus back-adjusted continuous series, with built-in NautilusTrader instrument specs.

## Quick start

```bash
pip install nautilus-finzdata
export FINZDATA_API_KEY=your_key     # free key, email only: https://finzdata.com/account?ref=github-nautilus
```

```python
from nautilus_finzdata import FinzDataLoader

loader = FinzDataLoader()            # venue "FINZDATA"
loader.to_catalog("catalog", symbols=["AAPL", "SPY"], start="2025-10-27", end="2026-10-23", futures=["ES"])
```

```python
from nautilus_trader.persistence.catalog import ParquetDataCatalog

catalog = ParquetDataCatalog("catalog")
bars = catalog.bars(bar_types=["SPY.FINZDATA-1-DAY-LAST-EXTERNAL"])
```

Backtest it with `BacktestNode` and `BacktestDataConfig(catalog_path="catalog", data_cls=Bar, bar_types=["SPY.FINZDATA-1-DAY-LAST-EXTERNAL"])` inside a `BacktestRunConfig`.

## Instruments and bars

| Pattern | Meaning |
| --- | --- |
| `SYMBOL.FINZDATA` | Stocks and ETFs, active or delisted |
| `ROOT.c.0.FINZDATA` | Continuous futures, e.g. `ES.c.0.FINZDATA` |
| `ESZ26.FINZDATA` | A single futures contract |
| `{id}-1-DAY-LAST-EXTERNAL` | Daily bars (also `-5-MINUTE-`, `-1-HOUR-`) |

Intervals: 1min, 5min, 15min, 30min, 1hour, 1day. Methods: `loader.bars(...)`, `loader.future_bars(root, ..., contract="ESZ26")`, `loader.equity(...)`, `loader.future(...)`, `loader.to_catalog(...)`.

Built-in multipliers and tick sizes for ES, MES, NQ, MNQ, YM, RTY, M2K, CL, MCL, NG, RB, HO, PL, GC, MGC, SI, HG, ZN, ZF, ZT, ZC, ZS, ZW, VX, FDAX, FESX, E6, A6, B6, J6; add others with `futures_specs={...}`, with `"close": "18:00"` for a market whose session ends later than 17:00 New York. A request that needs a paid plan raises `FinzDataPlanError` with the link to unlock it.

**New in 0.1.9:** delisted stocks load by their old ticker, and keep it as the instrument ID. If a ticker was reused by another company, ask for `"XYZ-DELISTED"` to get the earlier one; the two are never joined.

**New in 0.1.8:** daily futures bars are stamped at 17:00 New York, the end of the Globex session; earlier versions used 16:00. Load daily futures into a new catalog folder after upgrading, so the two do not mix.

For gamma, macro vintages, fundamentals, corporate events and more as NautilusTrader data, see [Nautilus Point-in-Time Data](https://github.com/FinzData-com/Nautilus-Point-in-Time-Data): `pip install Nautilus-Point-in-Time-Data`.

## Everything FinzData offers

### Market data

| Product | What you get | Price |
| --- | --- | --- |
| [US stocks and ETFs](https://finzdata.com/historical-stock-data?ref=github-nautilus) | 16,000+ US stocks since January 2000, delisted included, and 5,100+ ETFs; 1, 5, 15, 30-minute, hourly and daily bars | from $19 per ticker (5 years), $69 per ticker (30 years); equity history bundle $195 |
| [Futures](https://finzdata.com/futures-data?ref=github-nautilus) | 139 futures markets, every contract since 2007, continuous series and the roll calendar | Futures Complete (all 139 markets) **$79**; Futures Daily $95; VX full history $49 |
| [Options end-of-day](https://finzdata.com/options-eod-data?ref=github-nautilus) | Chains since 2010 for 5,800+ underlyings with bid/ask, implied volatility, open interest, volume and greeks | $49 per underlying; Mag 7 + SPY + QQQ $495; every underlying $2,950 |
| [Dealer gamma (GEX)](https://finzdata.com/gex?ref=github-nautilus) | Point-in-time gamma exposure for single stocks, ETFs and the major indexes: net gamma, gamma flip, call and put walls | from $29 per ticker; GEX Complete (whole market) **$79** |
| [Tick data](https://finzdata.com/shop?ref=github-nautilus) | Every trade print for 1,100+ US stocks and ETFs over 5 years | $49 per ticker; Mag 7 + SPY + QQQ $295; Top 100 $1,495; Complete $4,950 |
| [FX](https://finzdata.com/shop?ref=github-nautilus) | 79 currency pairs since 2010, 1-minute to daily | FX Complete (all 79 pairs) **$79** |
| [Indexes](https://finzdata.com/index-data?ref=github-nautilus) | 123 indexes including SPX, NDX, DJI, RUT, VIX and its term structure, DXY, TNX | Indexes Complete (all 123 indexes) **$79** |
| [Crypto](https://finzdata.com/crypto-data?ref=github-nautilus) | 497 pairs (Bitcoin since 2013, Ethereum since 2016), 1-minute to daily | $29 per pair; Crypto Complete (all 497 pairs) **$79** |
| [S&P 500 Special](https://finzdata.com/sp500-thanksgiving-special?ref=github-nautilus) | ES and MES futures since 2007, SPX index bars, SPX and SPY options chains since 2010, SPX and SPY dealer gamma since 2010, SPY bars since 2000 and 5 years of SPY ticks: $521 of data | **$195** |
| [Nasdaq-100 Special](https://finzdata.com/nasdaq100-thanksgiving-special?ref=github-nautilus) | NQ and MNQ futures since 2007, NDX index bars, NDX and QQQ options chains since 2010, NDX and QQQ dealer gamma since 2010, QQQ bars since 2000 and 5 years of QQQ ticks: $521 of data | **$195** |

### Research and reference data

| Product | What you get | Price |
| --- | --- | --- |
| [Research Master](https://finzdata.com/research-master?ref=github-nautilus) | Point-in-time security master and event history: permanent IDs with dated ticker history, every delisting with its reason and payout, corporate actions with total-return factors, fundamentals as filed with every revision, and S&P 500, Nasdaq-100 and Dow membership by date | $299 one-time; Research Bundle with 30 years of prices $890 |
| [Security Master](https://finzdata.com/security-master?ref=github-nautilus) | CUSIP, ISIN, FIGI and CIK with dated ticker, name and exchange history for 22,600+ active and delisted US stocks and ETFs | $149 one-time |
| [Corporate Actions](https://finzdata.com/corporate-actions?ref=github-nautilus) | 490,000+ events since 2000: dividends with declaration, ex, record and payment dates, splits, mergers, spin-offs, ticker changes, buybacks, delistings and earnings dates, with adjustment factors | $149 one-time |
| [Buyback Data](https://finzdata.com/buyback-data?ref=github-nautilus) | Every quarter of share repurchases since 2009 for 4,800+ US companies, 6,400+ authorizations, each stamped with its SEC filing date; free [Buyback Tracker](https://finzdata.com/buybacks?ref=github-nautilus) | $79 one-time |
| [SEC fundamentals](https://finzdata.com/datasets?ref=github-nautilus) | Financial statements as filed, point in time, plus daily valuation ratios, insider transactions, FINRA short interest, 13F holdings and fund holdings | via the FinzData API |

### Macro and alternative data

| Product | What you get | Price |
| --- | --- | --- |
| [Macro vintages](https://finzdata.com/datasets?ref=github-nautilus) | 22,700+ macro series with every vintage kept: inflation, jobs, GDP, housing, rates, money supply, Fed liquidity, energy, power and trade | via the FinzData API |
| [FinzData Quantitative Model](https://finzdata.com/quantitative-model?ref=github-nautilus) | Macro regime labels, nowcast and market-stress probability, as known on each date | via the FinzData API |
| [CFTC COT](https://finzdata.com/datasets?ref=github-nautilus) | Commitments of Traders positioning since 1986 | via the FinzData API |
| [Global Macro Pulse](https://finzdata.com/shop?ref=github-nautilus) | Daily ship transits through 28 chokepoints, port calls for 2,000+ ports, flights by airport and airline, toll and congestion traffic | $29 per theme; four themes $145; one dataset $195 |
| [Political data](https://finzdata.com/datasets?ref=github-nautilus) | Congressional trades and election spending | via the FinzData API |

### Tools for quants and AI agents

- **[FinzData Alpha Factory](https://finzdata.com/alpha-factory?ref=github-nautilus)**: build, backtest and check strategies on point-in-time data from any AI agent.
- **[MCP server](https://finzdata.com/mcp?ref=github-nautilus)**: `https://api.finzdata.com/mcp` for Claude, ChatGPT, Cursor and other agents.
- **Same data in every backtester**: [vectorbt](https://finzdata.com/vectorbt?ref=github-nautilus), [Zipline-Reloaded](https://finzdata.com/zipline?ref=github-nautilus), [QuantConnect LEAN](https://finzdata.com/quantconnect?ref=github-nautilus), backtrader, Backtesting.py and bt through `pip install finzdata`.

A free key, email only, covers the last 12 months of daily data. One-time purchases are yours to keep: https://finzdata.com/shop?ref=github-nautilus

## License and support

MIT.

Support: info@finzdata.com. Our commitment is simple: the best breadth and depth of data in the industry, at the best value. We are your partner in this journey.

FinzData is built for AI, quants, data scientists and financial analysts. Clean Data. Real Insights. Real Alpha.
