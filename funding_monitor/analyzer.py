"""Funding rate APR, spot-perp basis, z-score, and regime flags."""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class FundingThresholds:
    carry_apr_pct: float = 20.0
    extreme_long_apr_pct: float = 35.0
    extreme_short_apr_pct: float = -20.0
    zscore_extreme: float = 2.0


def funding_zscore(current_rate: float, history: pd.Series) -> float:
    """Compute z-score of current funding rate against recent funding history."""
    if history is None or len(history) < 3:
        return 0.0
    mu = float(history.mean())
    sd = float(history.std(ddof=1))
    if sd == 0.0 or np.isnan(sd):
        return 0.0
    return (current_rate - mu) / sd


def analyze_funding_snapshot(
    snapshot: pd.DataFrame,
    history: dict[str, pd.Series] | None = None,
    thresholds: FundingThresholds | None = None,
) -> pd.DataFrame:
    """Enrich snapshot with annualized funding APR, basis bps, z-score, and flags."""
    cfg = thresholds or FundingThresholds()
    history = history or {}
    df = snapshot.copy()
    # 3 funding settlements per day * 365 days
    df["funding_apr_pct"] = df["funding_rate_8h"] * 3.0 * 365.0 * 100.0
    df["basis_bps"] = ((df["mark_price"] - df["spot_price"]) / df["spot_price"]) * 10000.0
    df["funding_zscore"] = [
        funding_zscore(float(r), history.get(s, pd.Series(dtype=float)))
        for s, r in zip(df["symbol"], df["funding_rate_8h"])
    ]

    flags = []
    for _, row in df.iterrows():
        apr = float(row["funding_apr_pct"])
        z = float(row["funding_zscore"])
        if apr >= cfg.extreme_long_apr_pct or z >= cfg.zscore_extreme:
            flags.append("EXTREME_LONG_CROWD")
        elif apr <= cfg.extreme_short_apr_pct or z <= -cfg.zscore_extreme:
            flags.append("EXTREME_SHORT_CROWD")
        elif apr >= cfg.carry_apr_pct and float(row["basis_bps"]) > 0:
            flags.append("CARRY_CANDIDATE")
        else:
            flags.append("NEUTRAL")
    df["flag"] = flags
    return df.sort_values("funding_apr_pct", ascending=False).reset_index(drop=True)
