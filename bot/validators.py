"""
Input validation for trading bot operations.

Validates order parameters before sending requests to the exchange.
"""

from enum import Enum
from typing import Optional
from decimal import Decimal, InvalidOperation


class OrderSide(str, Enum):
    """Valid order sides."""
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    """Valid order types."""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_MARKET = "STOP_MARKET"
    STOP_LIMIT = "STOP_LIMIT"
    TAKE_PROFIT_MARKET = "TAKE_PROFIT_MARKET"
    TAKE_PROFIT_LIMIT = "TAKE_PROFIT_LIMIT"


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class OrderValidator:
    """Validates trading order parameters."""

    @staticmethod
    def validate_symbol(symbol: str) -> str:
        """
        Validate trading symbol.

        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)

        Returns:
            Validated symbol in uppercase

        Raises:
            ValidationError: If symbol is invalid
        """
        if not symbol or not isinstance(symbol, str):
            raise ValidationError("Symbol must be a non-empty string")

        symbol = symbol.strip().upper()

        if len(symbol) < 6:
            raise ValidationError("Symbol is too short (minimum 6 characters)")

        if not symbol.isalnum():
            raise ValidationError("Symbol must contain only alphanumeric characters")

        return symbol

    @staticmethod
    def validate_side(side: str) -> OrderSide:
        """
        Validate order side.

        Args:
            side: Order side (BUY or SELL)

        Returns:
            Validated OrderSide enum

        Raises:
            ValidationError: If side is invalid
        """
        if not side or not isinstance(side, str):
            raise ValidationError("Side must be a non-empty string")

        side_upper = side.strip().upper()

        try:
            return OrderSide(side_upper)
        except ValueError:
            raise ValidationError(
                f"Invalid side '{side}'. Must be one of: {', '.join([s.value for s in OrderSide])}"
            )

    @staticmethod
    def validate_order_type(order_type: str) -> OrderType:
        """
        Validate order type.

        Args:
            order_type: Order type (MARKET or LIMIT)

        Returns:
            Validated OrderType enum

        Raises:
            ValidationError: If order type is invalid
        """
        if not order_type or not isinstance(order_type, str):
            raise ValidationError("Order type must be a non-empty string")

        type_upper = order_type.strip().upper()

        try:
            return OrderType(type_upper)
        except ValueError:
            raise ValidationError(
                f"Invalid order type '{order_type}'. Must be one of: {', '.join([t.value for t in OrderType])}"
            )

    @staticmethod
    def validate_quantity(quantity: float) -> float:
        """
        Validate order quantity.

        Args:
            quantity: Order quantity

        Returns:
            Validated quantity

        Raises:
            ValidationError: If quantity is invalid
        """
        if quantity is None:
            raise ValidationError("Quantity is required")

        try:
            qty = float(quantity)
        except (ValueError, TypeError):
            raise ValidationError(f"Quantity must be a valid number, got: {quantity}")

        if qty <= 0:
            raise ValidationError(f"Quantity must be positive, got: {qty}")

        return qty

    @staticmethod
    def validate_price(price: Optional[float], order_type: OrderType) -> Optional[float]:
        """
        Validate order price.

        Args:
            price: Order price (required for LIMIT orders)
            order_type: Type of order

        Returns:
            Validated price or None for MARKET orders

        Raises:
            ValidationError: If price is invalid
        """
        if order_type in [OrderType.LIMIT, OrderType.STOP_LIMIT, OrderType.TAKE_PROFIT_LIMIT]:
            if price is None:
                raise ValidationError(f"Price is required for {order_type.value} orders")

            try:
                price_val = float(price)
            except (ValueError, TypeError):
                raise ValidationError(f"Price must be a valid number, got: {price}")

            if price_val <= 0:
                raise ValidationError(f"Price must be positive, got: {price_val}")

            return price_val

        # MARKET orders don't require price
        return None

    @staticmethod
    def validate_stop_price(stop_price: Optional[float], order_type: OrderType) -> Optional[float]:
        """
        Validate stop price for stop orders.

        Args:
            stop_price: Stop price (required for stop orders)
            order_type: Type of order

        Returns:
            Validated stop price or None for non-stop orders

        Raises:
            ValidationError: If stop price is invalid
        """
        if order_type in [
            OrderType.STOP_MARKET,
            OrderType.STOP_LIMIT,
            OrderType.TAKE_PROFIT_MARKET,
            OrderType.TAKE_PROFIT_LIMIT
        ]:
            if stop_price is None:
                raise ValidationError(f"Stop price is required for {order_type.value} orders")

            try:
                stop_price_val = float(stop_price)
            except (ValueError, TypeError):
                raise ValidationError(f"Stop price must be a valid number, got: {stop_price}")

            if stop_price_val <= 0:
                raise ValidationError(f"Stop price must be positive, got: {stop_price_val}")

            return stop_price_val

        # Non-stop orders don't require stop price
        return None

    @classmethod
    def validate_order_params(
        cls,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> dict:
        """
        Validate all order parameters.

        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            order_type: Order type (MARKET/LIMIT/STOP_MARKET/etc.)
            quantity: Order quantity
            price: Order price (required for LIMIT orders)
            stop_price: Stop price (required for stop orders)

        Returns:
            Dictionary of validated parameters

        Raises:
            ValidationError: If any parameter is invalid
        """
        validated_symbol = cls.validate_symbol(symbol)
        validated_side = cls.validate_side(side)
        validated_type = cls.validate_order_type(order_type)
        validated_quantity = cls.validate_quantity(quantity)
        validated_price = cls.validate_price(price, validated_type)
        validated_stop_price = cls.validate_stop_price(stop_price, validated_type)

        return {
            "symbol": validated_symbol,
            "side": validated_side.value,
            "type": validated_type.value,
            "quantity": validated_quantity,
            "price": validated_price,
            "stop_price": validated_stop_price
        }