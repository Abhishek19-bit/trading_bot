"""
orders.py – Order placement logic (sits between CLI and client)
"""

from bot.client import BinanceClient
from bot.validators import validate_order_params, ValidationError
from bot.logging_config import get_logger

logger = get_logger(__name__)


def _fmt_response(resp: dict) -> str:
    """Pretty-format the key fields from an order response."""
    lines = [
        "",
        "┌─────────────────────────────────────────┐",
        "│           ORDER RESPONSE                │",
        "├─────────────────────────────────────────┤",
        f"│  Order ID      : {resp.get('orderId', 'N/A'):<23}│",
        f"│  Symbol        : {resp.get('symbol', 'N/A'):<23}│",
        f"│  Side          : {resp.get('side', 'N/A'):<23}│",
        f"│  Type          : {resp.get('type', 'N/A'):<23}│",
        f"│  Status        : {resp.get('status', 'N/A'):<23}│",
        f"│  Quantity      : {resp.get('origQty', 'N/A'):<23}│",
        f"│  Executed Qty  : {resp.get('executedQty', 'N/A'):<23}│",
        f"│  Avg Price     : {resp.get('avgPrice', resp.get('price', 'N/A')):<23}│",
        "└─────────────────────────────────────────┘",
    ]
    return "\n".join(lines)


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity,
    price=None,
    stop_price=None,
) -> dict:
    """
    Validate inputs, place the order, print a summary, and return the response.
    Raises ValidationError for bad inputs, or requests.HTTPError for API errors.
    """
    # Validate
    params = validate_order_params(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )

    # Print request summary
    print("\n── Order Request Summary ───────────────────")
    for k, v in params.items():
        print(f"   {k:<16}: {v}")
    print("────────────────────────────────────────────")

    logger.info("Placing order: %s", params)

    # Place
    response = client.place_order(**params)

    # Print response
    print(_fmt_response(response))

    status = response.get("status", "UNKNOWN")
    if status in ("FILLED", "NEW", "PARTIALLY_FILLED"):
        print(f"\n✅  Order placed successfully! Status: {status}\n")
        logger.info("Order placed successfully. orderId=%s status=%s", response.get("orderId"), status)
    else:
        print(f"\n⚠️  Unexpected order status: {status}\n")
        logger.warning("Unexpected status '%s' for order %s", status, response.get("orderId"))

    return response


def cancel_order(client: BinanceClient, symbol: str, order_id: int) -> dict:
    """Cancel an open order and print result."""
    logger.info("Cancelling orderId=%s on %s", order_id, symbol)
    resp = client.cancel_order(symbol=symbol.upper(), order_id=order_id)
    print(f"\n✅  Order {order_id} cancelled. Status: {resp.get('status')}\n")
    logger.info("Cancel response: %s", resp)
    return resp


def list_open_orders(client: BinanceClient, symbol: str = None) -> list:
    """Fetch and print open orders."""
    orders = client.get_open_orders(symbol=symbol.upper() if symbol else None)
    if not orders:
        print("\n  No open orders found.\n")
    else:
        print(f"\n  Open orders ({len(orders)}):")
        for o in orders:
            print(
                f"  • [{o['orderId']}] {o['symbol']} {o['side']} {o['type']} "
                f"qty={o['origQty']} price={o.get('price','N/A')} status={o['status']}"
            )
        print()
    return orders
