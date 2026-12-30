#!/usr/bin/env python3
"""Quick analysis script for any tickstream CSV, JSONL, or Parquet recording.

Usage:
    python3 analyze.py sample_output.parquet
    python3 analyze.py sample_output.csv
    python3 analyze.py sample_output.jsonl
"""

import pathlib
import sys
import pandas as pd


def load_ticks(path: pathlib.Path) -> pd.DataFrame:
    ext = path.suffix.lower()
    if ext == ".csv":
        return pd.read_csv(path)
    if ext in (".jsonl", ".ndjson", ".json"):
        return pd.read_json(path, lines=True)
    if ext in (".parquet", ".pq"):
        return pd.read_parquet(path)
    raise SystemExit(f"Unsupported extension '{ext}' (expected .csv, .jsonl, or .parquet)")


def main() -> None:
    target = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "sample_output.parquet")
    df = load_ticks(target)

    print(f"Loaded {len(df):,} rows from {target}")
    print(f"Gap rows: {int(df['gap_flag'].sum())}")
    dur_s = (df["arrival_ts_ms"].max() - df["arrival_ts_ms"].min()) / 1000.0
    print(f"Capture window: {dur_s:.1f}s ({len(df) / max(dur_s, 0.001):.1f} rows/s)\n")

    print("Rows by (exchange, coin, event_type):")
    print(df.groupby(["exchange", "coin", "event_type"]).size().to_string())

    # Latest mid/mark price basis (Hyperliquid vs Binance) in bps
    prices = df[df["event_type"].isin(["price", "trade"])].copy()
    if not prices.empty:
        latest = (
            prices.sort_values("arrival_ts_ms")
            .groupby(["coin", "exchange"])["price"]
            .last()
            .unstack()
        )
        if {"hyperliquid", "binance"}.issubset(latest.columns):
            latest["basis_bps"] = ((latest["hyperliquid"] - latest["binance"]) / latest["binance"]) * 10_000.0
        print("\nLatest Prices & HL-vs-BN Basis:")
        print(latest.to_string())

    # Average funding rate comparison
    funding = df[df["event_type"] == "funding"].dropna(subset=["funding_rate"])
    if not funding.empty:
        avg_f = funding.groupby(["coin", "exchange"])["funding_rate"].mean().unstack()
        print("\nAverage Funding Rate (per exchange):")
        print(avg_f.to_string())

    # Latest instantaneous top-of-book snapshot & spread per (exchange, coin)
    ob = df[df["event_type"] == "orderbook"].copy()
    if not ob.empty:
        latest_seq = ob.groupby(["coin", "exchange"])["seq_id"].max().rename("latest_seq")
        ob = ob.merge(latest_seq, on=["coin", "exchange"])
        ob = ob[ob["seq_id"] == ob["latest_seq"]]
        best_bid = ob[ob["side"] == "bid"].groupby(["coin", "exchange"])["price"].max()
        best_ask = ob[ob["side"] == "ask"].groupby(["coin", "exchange"])["price"].min()
        book = pd.DataFrame({"best_bid": best_bid, "best_ask": best_ask}).dropna()
        book["spread_bps"] = ((book["best_ask"] - book["best_bid"]) / book["best_bid"]) * 10_000.0
        print("\nLatest Top-of-Book Snapshot & Spread:")
        print(book.round(4).to_string())


if __name__ == "__main__":
    main()
