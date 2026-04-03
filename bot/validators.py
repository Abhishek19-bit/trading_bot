"""
validators.py – Input validation for order parameters
"""

from bot.logging_config import get_logger

logger = get_logger(__name__)

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP", "STOP_MARKET"}
VALID_TIME_IN_FORCE = {"GTC", "IOC", "FOK", "GTX"}


class ValidationError(ValueError):
    """Raised when user-supplied order parameters are invalid."""


def validate_symbol(symbol: str) -> str:
    s = symbol.strip().upper()
    if not s or not s.isalnum():
        raise ValidationError(f"Invalid symbol '{symbol}'. Example: BTCUSDT")
    logger.debug("Symbol validated: %s", s)
    return s


def validate_side(side: str) -> str:
    s = side.strip().upper()
    if s not in VALID_SIDES:
        raise ValidationError(f"Side must be one of {VALID_SIDES}, got '{side}'")
    logger.debug("Side validated: %s", s)
    return s


def validate_order_type(order_type: str) -> str:
    t = order_type.strip().upper()
    if t not in VALID_ORDER_TYPES:
        raise ValidationError(f"Order type must be one of {VALID_ORDER_TYPES}, got '{order_type}'")
    logger.debug("Order type validated: %s", t)
    return t


def validate_quantity(qty) -> str:
    try:
        val = float(qty)
        if val <= 0:
            raise ValidationError(f"Quantity must be positive, got {qty}")
        logger.debug("Quantity validated: %s", val)
        return str(val)
    except (TypeError, ValueError):
        raise ValidationError(f"Quantity must be a number, got '{qty}'")


def validate_price(price) -> str:
    try:
        val = float(price)
        if val <= 0:
            raise ValidationError(f"Price must be positive, got {price}")
        logger.debug("Price validated: %s", val)
        return str(val)
    except (TypeError, ValueError):
        raise ValidationError(f"Price must be a number, got '{price}'")


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity,
    price=None,
    stop_price=None,
) -> dict:
    """
    Validate all order parameters at once and return a clean dict
    suitable for passing to the Binance API.
    """
    params = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
    }

    ot = params["type"]

    if ot == "LIMIT":
        if price is None:
            raise ValidationError("LIMIT orders require a --price argument.")
        params["price"] = validate_price(price)
        params["timeInForce"] = "GTC"

    elif ot == "STOP":
        if price is None or stop_price is None:
            raise ValidationError("STOP orders require both --price and --stop-price arguments.")
        params["price"] = validate_price(price)
        params["stopPrice"] = validate_price(stop_price)
        params["timeInForce"] = "GTC"

    elif ot == "STOP_MARKET":
        if stop_price is None:
            raise ValidationError("STOP_MARKET orders require a --stop-price argument.")
        params["stopPrice"] = validate_price(stop_price)

    logger.info("Validated order params: %s", params)
    return params
