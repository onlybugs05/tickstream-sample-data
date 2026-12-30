# tickstream — Free Live Hyperliquid + Binance Sample Data

Real `1,965`-row market-data capture (`BTC`, `ETH`, `HYPE`) recorded simultaneously from **Hyperliquid** and **Binance USD-M Futures** WebSockets into one normalized 11-column schema — saved side-by-side in **CSV, JSONL, and Snappy Parquet**.

![tickstream cargo test and live Parquet inspection proof](proof/tickstream-proof.png)

## Files & Measured Compression

| File | Size | Notes |
|---|---:|---|
| `sample_output.jsonl` | `401.5 KB` | Line-delimited JSON (`1,965` events) |
| `sample_output.csv` | `273.6 KB` | Standard CSV (`1,965` events + header) |
| `sample_output.parquet` | **`22.8 KB`** | **Snappy-compressed Parquet (~12× smaller than CSV)** |
| `analyze.py` | `3.0 KB` | Quick pandas script computing basis (bps), funding, and spread |

- **Capture window:** `2026-12-26 04:44:06 UTC → 04:44:12 UTC` (`5.4s`, `365.6 rows/s`)
- **Exchanges:** `binance=1,789`, `hyperliquid=176`
- **Coins:** `BTC=775`, `ETH=645`, `HYPE=545`
- **Events:** `orderbook=1,470`, `trade=417`, `funding=39`, `price=39`
- **Sequence gaps:** `0`

## Unified 11-Column Schema

`exchange`, `coin`, `exchange_ts_ms`, `arrival_ts_ms`, `price`, `size`, `side`, `event_type`, `funding_rate`, `seq_id`, `gap_flag`

## Quick Start

```bash
pip install pandas pyarrow
python3 analyze.py                        # loads sample_output.parquet
python3 analyze.py sample_output.csv      # or CSV
python3 analyze.py sample_output.jsonl    # or JSONL
```

## Want the Full Recorder Binary & Rust Source?

This repository only contains the **free MIT sample dataset** and `analyze.py`. The full **`tickstream`** single-binary pure-Rust recorder (`rustls` + `ring`, zero OpenSSL, Binance `pu == prev_u` & `a == prev_a + 1` gap detection, auto-reconnect, file rotation, `inspect` CLI, pre-built Linux x86_64 binary + `systemd` unit, `9/9 cargo test` passing, MIT license) is available at:

- **[tickstream — Hyperliquid + Binance Recorder (`$59`, MIT)](https://kits.onlybugs05.xyz/tickstream-rust-recorder/)**
- **[All-Access Bundle (`$99`, all 6 source kits — `$245` standalone value)](https://kits.onlybugs05.xyz/all-access-bundle/)** — includes `tickstream`, `Hypernova` Rust execution engine, `SolSight` Solana MWA mobile kit, `Lighter` Python bot kit, `SolTerm` pure-Rust Solana TUI, and `Catalyst-X` NLP alert starter.
- Full catalog & proof: **[kits.onlybugs05.xyz](https://kits.onlybugs05.xyz/)**

*(Data recorded from public exchange WebSocket feeds for research and benchmarking. Zero API keys or trading guarantees.)*
