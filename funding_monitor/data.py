"""Public Binance Futures + Spot market data loader with offline fallback."""

from __future__ import annotations

import numpy as np
import pandas as pd
import requests

FAPI_PREMIUM_URL = "https://fapi.binance.com/fapi/v1/premiumIndex"
FAPI_FUNDING_HIST_URL = "https://fapi.binance.com/fapi/v1/fundingRate"
SPOT_TICKER_URL = "https://data-api.binance.vision/api/v3/ticker/price"


def fetch_public_snapshot(
    symbols: list[str] | None = None,
    history_limit: int = 30,
    timeout: int = 15,
) -> tuple[pd.DataFrame, dict[str, pd.Series]]:
    """Fetch public perp mark/index/funding + spot prices and recent funding history."""
    symbols = symbols or ["BTCUSDT", "ETHUSDT", "SOLUSDT", "SUIUSDT", "DOGEUSDT", "AVAXUSDT"]
    prem_resp = requests.get(FAPI_PREMIUM_URL, timeout=timeout)
    prem_resp.raise_for_status()
    prem_map = {item["symbol"]: item for item in prem_resp.json()}

    spot_resp = requests.get(SPOT_TICKER_URL, timeout=timeout)
    spot_resp.raise_for_status()
    spot_map = {item["symbol"]: float(item["price"]) for item in spot_resp.json()}

    rows = []
    history: dict[str, pd.Series] = {}
    for sym in symbols:
        if sym not in prem_map:
            continue
        p = prem_map[sym]
        mark = float(p["markPrice"])
        index_p = float(p["indexPrice"])
        spot = spot_map.get(sym, index_p)
        rate = float(p["lastFundingRate"])
        rows.append(
            {
                "symbol": sym,
                "spot_price": spot,
                "mark_price": mark,
                "index_price": index_p,
                "funding_rate_8h": rate,
            }
        )
        h_resp = requests.get(
            FAPI_FUNDING_HIST_URL,
            params={"symbol": sym, "limit": history_limit},
            timeout=timeout,
        )
        h_resp.raise_for_status()
        h_vals = [float(x["fundingRate"]) for x in h_resp.json()]
        history[sym] = pd.Series(h_vals, dtype=float)

    return pd.DataFrame(rows), history


def generate_synthetic_snapshot(
    symbols: list[str] | None = None,
    seed: int = 19,
) -> tuple[pd.DataFrame, dict[str, pd.Series]]:
    """Deterministic synthetic perp funding & basis snapshot for offline runs/tests."""
    symbols = symbols or ["BTCUSDT", "ETHUSDT", "SOLUSDT", "SUIUSDT", "DOGEUSDT", "AVAXUSDT"]
    rng = np.random.default_rng(seed)
    base_prices = {
        "BTCUSDT": 94500.0,
        "ETHUSDT": 3320.0,
        "SOLUSDT": 188.5,
        "SUIUSDT": 4.15,
        "DOGEUSDT": 0.31,
        "AVAXUSDT": 36.8,
    }
    planted_rates = {
        "BTCUSDT": 0.00010,
        "ETHUSDT": 0.00012,
        "SOLUSDT": 0.00062,   # elevated positive funding -> carry / crowded long
        "SUIUSDT": -0.00048,  # negative funding -> crowded short
        "DOGEUSDT": 0.00035,
        "AVAXUSDT": 0.00008,
    }
    rows = []
    history: dict[str, pd.Series] = {}
    for sym in symbols:
        spot = base_prices.get(sym, 50.0)
        rate = planted_rates.get(sym, float(rng.normal(0.0001, 0.00015)))
        basis_bps = rate * 10000.0 * 1.4 + float(rng.normal(0.0, 1.5))
        mark = spot * (1.0 + basis_bps / 10000.0)
        rows.append(
            {
                "symbol": sym,
                "spot_price": spot,
                "mark_price": mark,
                "index_price": spot * 1.0001,
                "funding_rate_8h": rate,
            }
        )
        hist = rng.normal(0.0001, 0.00008, size=30)
        hist[-1] = rate
        history[sym] = pd.Series(hist, dtype=float)
    return pd.DataFrame(rows), history
