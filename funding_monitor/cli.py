"""CLI scanner for perp funding rates and spot-perp basis."""

from __future__ import annotations

import argparse
from .analyzer import analyze_funding_snapshot
from .data import fetch_public_snapshot, generate_synthetic_snapshot


def run_cli(argv: list[str] | None = None) -> str:
    parser = argparse.ArgumentParser(description="Perpetual futures funding & basis monitor.")
    parser.add_argument(
        "--symbols",
        nargs="+",
        default=["BTCUSDT", "ETHUSDT", "SOLUSDT", "SUIUSDT", "DOGEUSDT", "AVAXUSDT"],
    )
    parser.add_argument("--offline", action="store_true", help="Use deterministic synthetic snapshot")
    args = parser.parse_args(argv)

    if args.offline:
        snap, hist = generate_synthetic_snapshot(args.symbols)
        src = "synthetic"
    else:
        try:
            snap, hist = fetch_public_snapshot(args.symbols)
            src = "binance-public"
        except Exception:
            snap, hist = generate_synthetic_snapshot(args.symbols)
            src = "synthetic-fallback"

    table = analyze_funding_snapshot(snap, hist)
    lines = [
        f"=== Perp Funding & Basis Monitor ({src}) ===",
        f"{'SYMBOL':<10} {'SPOT':>10} {'MARK':>10} {'8H_RATE':>9} {'APR':>8} {'BASIS':>8} {'ZSCORE':>7} {'FLAG':<20}",
        "-" * 90,
    ]
    for _, r in table.iterrows():
        lines.append(
            f"{r['symbol']:<10} {r['spot_price']:>10,.2f} {r['mark_price']:>10,.2f} "
            f"{r['funding_rate_8h']*100:>8.4f}% {r['funding_apr_pct']:>7.1f}% "
            f"{r['basis_bps']:>6.1f}bp {r['funding_zscore']:>+7.2f} {r['flag']:<20}"
        )
    out = "\n".join(lines)
    print(out)
    return out
