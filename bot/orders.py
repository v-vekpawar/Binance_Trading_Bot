"""
Order management and business logic.

Provides high-level order operations with validation and error handling.
"""

from typing import Dict, Any, Optional
from decimal import Decimal

from .client import BinanceFuturesClient, BinanceClientError
from .validators import OrderValidator, ValidationError
from .logging_config import logger


class OrderManager:
    """
    Manages order operations with validation and error handling.

    This class provides a high-level interface for placing and managing
    orders on Binance Futures.
    """

    def __init__(self, client: BinanceFuturesClient):
        """
        Initialize the order manager.

        Args:
            client: Initialized BinanceFuturesClient instance
        """
        self.client = client
        self.validator = OrderValidator()
        logger.info("Initialized OrderManager")

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC"
    ) -> Dict[str, Any]:
        """
        Place a trading order with validation.

        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            order_type: Order type (MARKET, LIMIT, STOP_MARKET, etc.)
            quantity: Order quantity
            price: Order price (required for LIMIT orders)
            stop_price: Stop price (required for STOP orders)
            time_in_force: Time in force for LIMIT orders (GTC, IOC, FOK)

        Returns:
            Dictionary containing order result with the following structure:
            {
                "success": bool,
                "order": dict or None,
                "error": str or None
            }
        """
        try:
            # Validate all parameters
            logger.info("=" * 60)
            logger.info("ORDER REQUEST")
            logger.info("=" * 60)

            validated_params = self.validator.validate_order_params(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
                stop_price=stop_price
            )

            logger.info(f"Symbol: {validated_params['symbol']}")
            logger.info(f"Side: {validated_params['side']}")
            logger.info(f"Type: {validated_params['type']}")
            logger.info(f"Quantity: {validated_params['quantity']}")
            if validated_params['price']:
                logger.info(f"Price: {validated_params['price']}")
            if validated_params['stop_price']:
                logger.info(f"Stop Price: {validated_params['stop_price']}")
            logger.info("-" * 60)

            # Place the order
            order_response = self.client.create_order(
                symbol=validated_params['symbol'],
                side=validated_params['side'],
                order_type=validated_params['type'],
                quantity=validated_params['quantity'],
                price=validated_params['price'],
                stop_price=validated_params['stop_price'],
                time_in_force=time_in_force
            )

            # Log success
            logger.info("ORDER PLACED SUCCESSFULLY")
            logger.info("=" * 60)
            logger.info(f"Order ID: {order_response.get('orderId')}")
            logger.info(f"Client Order ID: {order_response.get('clientOrderId')}")
            logger.info(f"Status: {order_response.get('status')}")
            logger.info(f"Executed Qty: {order_response.get('executedQty', 0)}")

            avg_price = order_response.get('avgPrice')
            if avg_price:
                logger.info(f"Average Price: {avg_price}")

            logger.info("=" * 60)

            return {
                "success": True,
                "order": order_response,
                "error": None
            }

        except ValidationError as e:
            error_msg = f"Validation error: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "order": None,
                "error": error_msg
            }

        except BinanceClientError as e:
            error_msg = f"Binance API error: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "order": None,
                "error": error_msg
            }

        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            logger.exception(error_msg)
            return {
                "success": False,
                "order": None,
                "error": error_msg
            }

    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get the status of a specific order.

        Args:
            symbol: Trading pair symbol
            order_id: Order ID

        Returns:
            Dictionary containing order status result
        """
        try:
            logger.info(f"Querying order {order_id} for {symbol}")
            order = self.client.get_order(symbol, order_id)

            logger.info(f"Order Status: {order.get('status')}")
            logger.info(f"Executed Qty: {order.get('executedQty', 0)}")
            logger.info(f"Cumulative Quote Qty: {order.get('cumQuote', 0)}")

            return {
                "success": True,
                "order": order,
                "error": None
            }

        except BinanceClientError as e:
            error_msg = f"Failed to get order status: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "order": None,
                "error": error_msg
            }

    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an active order.

        Args:
            symbol: Trading pair symbol
            order_id: Order ID

        Returns:
            Dictionary containing cancellation result
        """
        try:
            result = self.client.cancel_order(symbol, order_id)

            logger.info(f"Order {order_id} cancelled successfully")
            logger.info(f"Status: {result.get('status')}")

            return {
                "success": True,
                "result": result,
                "error": None
            }

        except BinanceClientError as e:
            error_msg = f"Failed to cancel order: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "result": None,
                "error": error_msg
            }

    def get_open_orders(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Get all open orders.

        Args:
            symbol: Specific symbol to query (optional)

        Returns:
            Dictionary containing list of open orders
        """
        try:
            orders = self.client.get_open_orders(symbol)

            logger.info(f"Found {len(orders)} open order(s)")
            for order in orders:
                logger.info(
                    f"  Order {order['orderId']}: {order['side']} {order['origQty']} "
                    f"{order['symbol']} @ {order.get('price', 'MARKET')}"
                )

            return {
                "success": True,
                "orders": orders,
                "error": None
            }

        except BinanceClientError as e:
            error_msg = f"Failed to get open orders: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "orders": [],
                "error": error_msg
            }

    def format_order_summary(self, order_result: Dict[str, Any]) -> str:
        """
        Format order result into a human-readable summary.

        Args:
            order_result: Order result dictionary

        Returns:
            Formatted string summary
        """
        if not order_result["success"]:
            return f"❌ Order Failed: {order_result['error']}"

        order = order_result["order"]
        summary_lines = [
            "✅ Order Placed Successfully",
            "=" * 60,
            f"Order ID: {order.get('orderId')}",
            f"Symbol: {order.get('symbol')}",
            f"Side: {order.get('side')}",
            f"Type: {order.get('type')}",
            f"Status: {order.get('status')}",
            f"Original Quantity: {order.get('origQty')}",
            f"Executed Quantity: {order.get('executedQty', 0)}",
        ]

        # Add price information
        if order.get('price'):
            summary_lines.append(f"Price: {order.get('price')}")

        avg_price = order.get('avgPrice')
        if avg_price and float(avg_price) > 0:
            summary_lines.append(f"Average Price: {avg_price}")

        cumulative_quote = order.get('cumQuote') or order.get('cumQuoteQty')
        if cumulative_quote:
            summary_lines.append(f"Cumulative Quote: {cumulative_quote}")

        summary_lines.append("=" * 60)

        return "\n".join(summary_lines)