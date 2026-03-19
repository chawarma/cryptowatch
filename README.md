# CryptoWatch

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![API](https://img.shields.io/badge/API-CoinGecko-orange)
![Rich](https://img.shields.io/badge/Rich-CLI-magenta)

A **real-time cryptocurrency price tracker** for your terminal. Monitor live prices, 24h changes, market caps, volume, and set custom price alerts — no browser required.

## Features

- Live prices for any coin via the free [CoinGecko API](https://www.coingecko.com/en/api)
- **Live watch mode** — auto-refreshes at your chosen interval
- Visual **trend indicators** with ASCII sparklines (▲▁▃▇)
- **Price alerts** — get notified when a coin hits your target
- Trending coins section
- Supports USD, EUR, and GBP
- No API key needed

## Demo

```
╭────────────────────────────────────────────────────────────────────────────────╮
│  Live Prices • 14:32:01                                                         │
│                                                                                  │
│ ┌──────────────────┬──────────────┬────────────┬──────────┬───────────────────┐│
│ │ Coin             │ Price        │ 24h Change │ Trend    │ Market Cap        ││
│ ├──────────────────┼──────────────┼────────────┼──────────┼───────────────────┤│
│ │ BTC Bitcoin      │ $67,482.00   │ +3.24%     │ ▲▄▄▄▄▄▄▄ │ $1.33T            ││
│ │ ETH Ethereum     │ $3,521.44    │ +1.87%     │ ▲▃▃▃▃▃▃▃ │ $423.B            ││
│ │ SOL Solana       │ $182.33      │ -0.94%     │ ▼▁▁▁▁▁▁▁ │ $84.2B            ││
│ │ DOGE Dogecoin    │ $0.17841200  │ +5.11%     │ ▲▅▅▅▅▅▅▅ │ $26.1B            ││
│ └──────────────────┴──────────────┴────────────┴──────────┴───────────────────┘│
╰────────────────────────────────────────────────────────────────────────────────╯

🔥 Trending:  WIF #89  BONK #134  PEPE #56  JUP #71  STRK #98
```

## Installation

```bash
git clone https://github.com/chawarma/cryptowatch.git
cd cryptowatch
pip install -r requirements.txt
```

## Usage

```bash
# Snapshot of default coins
python tracker.py

# Track specific coins
python tracker.py bitcoin ethereum solana dogecoin

# Live mode (refreshes every 30s)
python tracker.py --watch

# Live mode with custom interval
python tracker.py --watch --interval 15

# EUR prices
python tracker.py --currency eur

# Set price alerts
python tracker.py --watch --alert bitcoin 100000 --alert ethereum 5000

# Combine options
python tracker.py bitcoin ethereum --watch --interval 20 --currency usd --alert bitcoin 80000
```

## Options

| Flag | Description | Default |
|------|-------------|---------|
| `coins` | Space-separated coin IDs | Top 8 coins |
| `--currency` | `usd`, `eur`, or `gbp` | `usd` |
| `--watch` | Enable live refresh mode | Off |
| `--interval N` | Refresh interval in seconds | `30` |
| `--alert COIN PRICE` | Alert when coin hits price | — |

## Coin IDs

Use CoinGecko IDs: `bitcoin`, `ethereum`, `solana`, `cardano`, `ripple`, `dogecoin`, `polkadot`, `chainlink`, `litecoin`, `avalanche-2`, `shiba-inu`

## Tech Stack

- [`requests`](https://pypi.org/project/requests/) — HTTP client
- [`rich`](https://github.com/Textualize/rich) — Terminal UI, live display, tables

## License

MIT
