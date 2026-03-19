#!/usr/bin/env python3
"""
CryptoWatch - Live Cryptocurrency Price Tracker
Real-time crypto prices, charts, and alerts in your terminal.
"""

import time
import argparse
import sys
from datetime import datetime

try:
    import requests
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.live import Live
    from rich.text import Text
    from rich.layout import Layout
    from rich import box
    from rich.columns import Columns
except ImportError:
    print("Missing dependencies. Run: pip install -r requirements.txt")
    sys.exit(1)

console = Console()

COINGECKO_API = "https://api.coingecko.com/api/v3"

DEFAULT_COINS = [
    "bitcoin", "ethereum", "solana", "cardano",
    "ripple", "dogecoin", "polkadot", "chainlink",
]

COIN_SYMBOLS = {
    "bitcoin": "BTC", "ethereum": "ETH", "solana": "SOL",
    "cardano": "ADA", "ripple": "XRP", "dogecoin": "DOGE",
    "polkadot": "DOT", "chainlink": "LINK", "litecoin": "LTC",
    "avalanche-2": "AVAX", "shiba-inu": "SHIB", "matic-network": "MATIC",
}


def get_prices(coins: list[str], currency: str = "usd") -> dict | None:
    try:
        ids = ",".join(coins)
        resp = requests.get(
            f"{COINGECKO_API}/simple/price",
            params={
                "ids": ids,
                "vs_currencies": currency,
                "include_24hr_change": "true",
                "include_24hr_vol": "true",
                "include_market_cap": "true",
            },
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException as e:
        return None


def get_trending() -> list[dict]:
    try:
        resp = requests.get(f"{COINGECKO_API}/search/trending", timeout=10)
        resp.raise_for_status()
        coins = resp.json().get("coins", [])
        return [c["item"] for c in coins[:5]]
    except Exception:
        return []


def sparkline(change: float, width: int = 8) -> str:
    blocks = ["▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]
    if change >= 0:
        level = min(int(abs(change) / 2), 7)
        return "[green]" + "▲" + blocks[level] * (width - 1) + "[/green]"
    else:
        level = min(int(abs(change) / 2), 7)
        return "[red]" + "▼" + blocks[level] * (width - 1) + "[/red]"


def format_large_number(n: float) -> str:
    if n >= 1_000_000_000:
        return f"${n / 1_000_000_000:.2f}B"
    if n >= 1_000_000:
        return f"${n / 1_000_000:.2f}M"
    return f"${n:,.0f}"


def build_table(data: dict, coins: list[str], currency: str, alerts: dict) -> Table:
    currency_symbol = {"usd": "$", "eur": "€", "gbp": "£"}.get(currency, "$")

    table = Table(
        box=box.ROUNDED,
        header_style="bold magenta",
        border_style="cyan",
        show_lines=True,
        expand=True,
    )
    table.add_column("Coin", style="bold white", width=18)
    table.add_column("Price", justify="right", width=16)
    table.add_column("24h Change", justify="right", width=12)
    table.add_column("Trend", width=10)
    table.add_column("Market Cap", justify="right", width=14)
    table.add_column("24h Volume", justify="right", width=14)
    table.add_column("Alert", justify="center", width=8)

    for coin_id in coins:
        if coin_id not in data:
            continue
        info = data[coin_id]
        price = info.get(currency, 0)
        change = info.get(f"{currency}_24h_change", 0) or 0
        market_cap = info.get(f"{currency}_market_cap", 0) or 0
        volume = info.get(f"{currency}_24h_vol", 0) or 0
        symbol = COIN_SYMBOLS.get(coin_id, coin_id.upper()[:4])

        change_color = "bold green" if change >= 0 else "bold red"
        change_str = f"[{change_color}]{change:+.2f}%[/{change_color}]"

        # Price formatting
        if price >= 1000:
            price_str = f"{currency_symbol}{price:,.2f}"
        elif price >= 1:
            price_str = f"{currency_symbol}{price:.4f}"
        else:
            price_str = f"{currency_symbol}{price:.8f}"

        # Alert check
        alert_str = ""
        if coin_id in alerts:
            target = alerts[coin_id]
            if price >= target:
                alert_str = "[bold yellow]🔔 HIT[/bold yellow]"
            else:
                alert_str = f"[dim]>{currency_symbol}{target:,.0f}[/dim]"

        table.add_row(
            f"[bold]{symbol}[/bold] [dim]{coin_id.title()[:10]}[/dim]",
            price_str,
            change_str,
            sparkline(change),
            format_large_number(market_cap),
            format_large_number(volume),
            alert_str,
        )

    return table


def watch_mode(coins: list[str], currency: str, interval: int, alerts: dict):
    console.print(
        Panel.fit(
            f"[bold cyan]CryptoWatch[/bold cyan] [white]•[/white] [dim]Live Mode[/dim]\n"
            f"[dim]Refreshing every [bold]{interval}s[/bold] • Press [bold]Ctrl+C[/bold] to exit[/dim]",
            border_style="cyan",
        )
    )

    with Live(console=console, refresh_per_second=0.5, screen=False) as live:
        while True:
            data = get_prices(coins, currency)
            now = datetime.now().strftime("%H:%M:%S")

            if data:
                table = build_table(data, coins, currency, alerts)
                header = Panel(
                    f"[bold cyan]CryptoWatch[/bold cyan]   [dim]Updated: {now}[/dim]   "
                    f"[dim]Currency: {currency.upper()}[/dim]   "
                    f"[dim]Tracking: {len(coins)} coins[/dim]",
                    border_style="cyan",
                )
                live.update(Panel(table, title=f"[bold]Live Prices[/bold] [dim]• {now}[/dim]", border_style="cyan"))
            else:
                live.update(Panel("[yellow]Fetching data... (rate limit may apply)[/yellow]", border_style="yellow"))

            time.sleep(interval)


def snapshot_mode(coins: list[str], currency: str, alerts: dict):
    console.print(
        Panel.fit(
            "[bold cyan]CryptoWatch[/bold cyan] [white]•[/white] [dim]Snapshot Mode[/dim]",
            border_style="cyan",
        )
    )

    with console.status("[cyan]Fetching prices...[/cyan]"):
        data = get_prices(coins, currency)
        trending = get_trending()

    if not data:
        console.print("[red]Failed to fetch data. Check your connection.[/red]")
        return

    table = build_table(data, coins, currency, alerts)
    console.print(Panel(table, title="[bold]Current Prices[/bold]", border_style="cyan"))

    if trending:
        trend_text = "  ".join(
            f"[cyan]{c.get('symbol', '?').upper()}[/cyan] [dim]#{c.get('market_cap_rank', '?')}[/dim]"
            for c in trending
        )
        console.print(Panel(f"[bold yellow]🔥 Trending:[/bold yellow]  {trend_text}", border_style="yellow"))

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    console.print(f"[dim]Data fetched at {now} from CoinGecko[/dim]")


def main():
    parser = argparse.ArgumentParser(description="CryptoWatch — Live Crypto Price Tracker")
    parser.add_argument("coins", nargs="*", default=DEFAULT_COINS, help="Coin IDs (e.g. bitcoin ethereum)")
    parser.add_argument("--currency", default="usd", choices=["usd", "eur", "gbp"], help="Fiat currency")
    parser.add_argument("--watch", action="store_true", help="Enable live refresh mode")
    parser.add_argument("--interval", type=int, default=30, help="Refresh interval in seconds (default: 30)")
    parser.add_argument("--alert", nargs=2, action="append", metavar=("COIN", "PRICE"),
                        help="Set price alert (e.g. --alert bitcoin 100000)")
    args = parser.parse_args()

    alerts = {}
    if args.alert:
        for coin, price in args.alert:
            try:
                alerts[coin.lower()] = float(price)
            except ValueError:
                console.print(f"[red]Invalid alert price for {coin}[/red]")

    if args.watch:
        watch_mode(args.coins, args.currency, args.interval, alerts)
    else:
        snapshot_mode(args.coins, args.currency, alerts)


if __name__ == "__main__":
    main()
