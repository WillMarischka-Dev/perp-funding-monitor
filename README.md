# Perp Funding Monitor

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-10B981.svg)

Scans perpetual futures funding rates and spot-perp basis from public exchange APIs and flags extremes and carry opportunities.

## Features

- Computes annualized funding APR (`8h rate * 3 * 365`), spot-vs-mark basis in bps, and rolling funding z-scores.
- Classifies each contract into `EXTREME_LONG_CROWD`, `EXTREME_SHORT_CROWD`, `CARRY_CANDIDATE`, or `NEUTRAL`.
- Reads public Binance USD-M Futures (`fapi.binance.com`) and Spot ticker endpoints with no API keys.
- Includes deterministic synthetic funding & basis snapshots for offline workflows and unit tests.

## Install

```bash
git clone https://github.com/WillMarischka-Dev/perp-funding-monitor.git
cd perp-funding-monitor
pip install -r requirements.txt
```

## Quickstart

Run with live public market data (no API keys required):

```bash
python3 -m funding_monitor --symbols BTCUSDT ETHUSDT SOLUSDT SUIUSDT DOGEUSDT AVAXUSDT
```

Run offline with deterministic synthetic data:

```bash
python3 -m funding_monitor --offline
```

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Example Output

```text
=== Perp Funding & Basis Monitor (synthetic) ===
SYMBOL           SPOT       MARK   8H_RATE      APR    BASIS  ZSCORE FLAG                
------------------------------------------------------------------------------------------
SOLUSDT        188.50     188.63   0.0620%    67.9%    6.8bp   +3.53 EXTREME_LONG_CROWD  
DOGEUSDT         0.31       0.31   0.0350%    38.3%    5.9bp   +3.04 EXTREME_LONG_CROWD  
ETHUSDT      3,320.00   3,319.97   0.0120%    13.1%   -0.1bp   +0.17 NEUTRAL             
BTCUSDT     94,500.00  94,527.32   0.0100%    11.0%    2.9bp   +0.15 NEUTRAL             
AVAXUSDT        36.80      36.80   0.0080%     8.8%    1.0bp   -0.35 NEUTRAL             
SUIUSDT          4.15       4.15  -0.0480%   -52.6%   -7.3bp   -4.25 EXTREME_SHORT_CROWD
```

## Project Structure

```text
perp-funding-monitor/
├── funding_monitor/
│   ├── __init__.py
│   ├── __main__.py
│   ├── analyzer.py     # APR, basis bps, z-score & crowding flags
│   ├── cli.py          # Sorted CLI scanner table
│   └── data.py         # Public Binance Futures/Spot loader + synthetic fallback
├── tests/
│   └── test_funding.py
├── requirements.txt
└── LICENSE
```

## How It Works

Funding rates settle every 8 hours (1,095 periods/year). The monitor compares each contract's latest funding rate against its recent 30-settlement distribution (z-score) alongside spot-perp basis in basis points, highlighting crowded positioning and cash-and-carry candidates.

## Disclaimer

Educational/research software. Not financial advice.
