"""
cli.py – Command-line interface for the Binance Futures Testnet Trading Bot

Usage examples:
  python cli.py place --symbol BTCUSDT --side BUY  --type MARKET --qty 0.001
  python cli.py place --symbol BTCUSDT --side SELL --type LIMIT  --qty 0.001 --price 80000
  python cli.py place --symbol ETHUSDT --side BUY  --type STOP   --qty 0.01 --price 1900 --stop-price 1950
  python cli.py cancel --symbol BTCUSDT --order-id 123456
  python cli.py orders --symbol BTCUSDT
"""

import argparse
import os
import sys

import requests

from bot.client import BinanceClient
from bot.logging_config import get_logger, setup_logging
from bot.orders import cancel_order, list_open_orders, place_order
from bot.validators import ValidationError

logger = get_logger(__name__)

BANNER = r"""
  ____  _                            ____        _
 | __ )(_)_ __   __ _ _ __   ___ __|  _ \  ___ | |_
 |  _ \| | '_ \ / _` | '_ \ / __/ _ \ | | |/ _ \| __|
 | |_) | | | | | (_| | | | | (_|  __/ |_| | (_) | |_
 |____/|_|_| |_|\__,_|_| |_|\___\___|____/ \___/ \__|
  Futures Testnet Trading Bot  |  primetrade.ai
"""


# ──────────────────────────────────────────────────────────────────────────── #
# Argument parsers
# ──────────────────────────────────────────────────────────────────────────── #

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_API_KEY"),
        help="Binance Testnet API key (or set BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_API_SECRET"),
        help="Binance Testnet API secret (or set BINANCE_API_SECRET env var)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Log verbosity (default: INFO)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # ── place ──────────────────────────────────────────────────────────────
    place_p = subparsers.add_parser("place", help="Place a new order")
    place_p.add_argument("--symbol",     required=True, help="Trading pair, e.g. BTCUSDT")
    place_p.add_argument("--side",       required=True, choices=["BUY", "SELL", "buy", "sell"])
    place_p.add_argument("--type",       required=True,
                         choices=["MARKET", "LIMIT", "STOP", "STOP_MARKET",
                                  "market", "limit", "stop", "stop_market"],
                         dest="order_type")
    place_p.add_argument("--qty",        required=True, type=float, help="Order quantity")
    place_p.add_argument("--price",      type=float, default=None, help="Limit / stop-limit price")
    place_p.add_argument("--stop-price", type=float, default=None, dest="stop_price",
                         help="Trigger price for STOP / STOP_MARKET orders")

    # ── cancel ─────────────────────────────────────────────────────────────
    cancel_p = subparsers.add_parser("cancel", help="Cancel an open order")
    cancel_p.add_argument("--symbol",   required=True)
    cancel_p.add_argument("--order-id", required=True, type=int, dest="order_id")

    # ── orders ─────────────────────────────────────────────────────────────
    orders_p = subparsers.add_parser("orders", help="List open orders")
    orders_p.add_argument("--symbol", default=None, help="Filter by symbol (optional)")

    return parser


# ──────────────────────────────────────────────────────────────────────────── #
# Main
# ──────────────────────────────────────────────────────────────────────────── #

def main():
    parser = build_parser()
    args = parser.parse_args()

    setup_logging(args.log_level)
    print(BANNER)

    # Credential check
    if not args.api_key or not args.api_secret:
        parser.error(
            "API credentials are required.\n"
            "  Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables,\n"
            "  or pass --api-key and --api-secret flags."
        )

    client = BinanceClient(api_key=args.api_key, api_secret=args.api_secret)

    try:
        if args.command == "place":
            place_order(
                client=client,
                symbol=args.symbol,
                side=args.side,
                order_type=args.order_type,
                quantity=args.qty,
                price=args.price,
                stop_price=args.stop_price,
            )

        elif args.command == "cancel":
            cancel_order(client=client, symbol=args.symbol, order_id=args.order_id)

        elif args.command == "orders":
            list_open_orders(client=client, symbol=args.symbol)

    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"\n❌  Validation error: {exc}\n")
        sys.exit(1)

    except requests.exceptions.HTTPError as exc:
        body = exc.response.text if exc.response is not None else "N/A"
        logger.error("API error: %s | body=%s", exc, body)
        print(f"\n❌  API error: {exc}\n    Response: {body}\n")
        sys.exit(2)

    except requests.exceptions.RequestException as exc:
        logger.error("Network error: %s", exc)
        print(f"\n❌  Network error: {exc}\n")
        sys.exit(3)

    except KeyboardInterrupt:
        print("\n\nAborted by user.\n")
        sys.exit(0)


if __name__ == "__main__":
    main()
