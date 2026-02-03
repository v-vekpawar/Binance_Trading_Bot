#!/usr/bin/env python3
"""
Command-line interface for the Binance Futures Trading Bot.

Provides commands for placing orders, canceling orders, and viewing open orders.
"""

import sys
import argparse
from pathlib import Path
from typing import Optional

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    # Look for .env in current directory and parent directories
    dotenv_path = Path('.env')
    if dotenv_path.exists():
        load_dotenv(dotenv_path)
    else:
        # Try parent directory
        parent_dotenv = Path(__file__).parent / '.env'
        if parent_dotenv.exists():
            load_dotenv(parent_dotenv)
except ImportError:
    # python-dotenv not installed, user must export variables manually
    pass

from bot.client import BinanceFuturesClient, BinanceClientError
from bot.orders import OrderManager
from bot.validators import ValidationError
from bot.logging_config import logger


def create_parser() -> argparse.ArgumentParser:
    """
    Create and configure the argument parser.

    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        description="Binance Futures Trading Bot - Place and manage orders on Binance Futures",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place a market buy order
  python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Place a limit sell order
  python cli.py place --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 2000

  # Cancel an order
  python cli.py cancel --symbol BTCUSDT --order-id 123456789

  # View all open orders
  python cli.py open-orders

  # View open orders for a specific symbol
  python cli.py open-orders --symbol BTCUSDT

  # Get order status
  python cli.py order-status --symbol BTCUSDT --order-id 123456789

Environment Variables:
  BINANCE_API_KEY       Your Binance API key (required)
  BINANCE_API_SECRET    Your Binance API secret (required)

For more information, visit: https://github.com/v-vekpawar/trading_bot
        """
    )

    # Create subparsers for different commands
    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # ============================================================
    # PLACE ORDER COMMAND
    # ============================================================
    place_parser = subparsers.add_parser('place', help='Place a new order')
    
    place_parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT)"
    )

    place_parser.add_argument(
        "--side",
        type=str,
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL"
    )

    place_parser.add_argument(
        "--type",
        type=str,
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET", "STOP_LIMIT", 
                 "TAKE_PROFIT_MARKET", "TAKE_PROFIT_LIMIT",
                 "market", "limit", "stop_market", "stop_limit",
                 "take_profit_market", "take_profit_limit"],
        dest="order_type",
        help="Order type"
    )

    place_parser.add_argument(
        "--quantity",
        type=float,
        required=True,
        help="Order quantity (must be positive)"
    )

    place_parser.add_argument(
        "--price",
        type=float,
        default=None,
        help="Order price (required for LIMIT orders)"
    )

    place_parser.add_argument(
        "--stop-price",
        type=float,
        default=None,
        help="Stop price (required for STOP orders)"
    )

    place_parser.add_argument(
        "--time-in-force",
        type=str,
        default="GTC",
        choices=["GTC", "IOC", "FOK"],
        help="Time in force for LIMIT orders (default: GTC)"
    )

    # ============================================================
    # CANCEL ORDER COMMAND
    # ============================================================
    cancel_parser = subparsers.add_parser('cancel', help='Cancel an existing order')
    
    cancel_parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT)"
    )

    cancel_parser.add_argument(
        "--order-id",
        type=int,
        required=True,
        help="Order ID to cancel"
    )

    # ============================================================
    # OPEN ORDERS COMMAND
    # ============================================================
    open_parser = subparsers.add_parser('open-orders', help='View all open orders')
    
    open_parser.add_argument(
        "--symbol",
        type=str,
        default=None,
        help="Filter by trading pair symbol (optional)"
    )

    # ============================================================
    # ORDER STATUS COMMAND
    # ============================================================
    status_parser = subparsers.add_parser('order-status', help='Check order status')
    
    status_parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT)"
    )

    status_parser.add_argument(
        "--order-id",
        type=int,
        required=True,
        help="Order ID to check"
    )

    # ============================================================
    # GLOBAL OPTIONS
    # ============================================================
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Logging level (default: INFO)"
    )

    parser.add_argument(
        "--production",
        action="store_true",
        help="Use production environment (default: testnet)"
    )

    return parser


def print_banner():
    """Print application banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║        Binance Futures Trading Bot v1.0.0                ║
║        Testnet Environment                               ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)


def handle_place_order(args, order_manager: OrderManager):
    """Handle the place order command."""
    # Display order parameters
    print("\nOrder Parameters:")
    print("-" * 60)
    print(f"Symbol:       {args.symbol}")
    print(f"Side:         {args.side.upper()}")
    print(f"Type:         {args.order_type.upper()}")
    print(f"Quantity:     {args.quantity}")
    if args.price:
        print(f"Price:        {args.price}")
    if args.stop_price:
        print(f"Stop Price:   {args.stop_price}")
    if args.order_type.upper() in ["LIMIT", "STOP_LIMIT", "TAKE_PROFIT_LIMIT"]:
        print(f"Time in Force: {args.time_in_force}")
    print("-" * 60)
    print()

    # Confirm order
    confirmation = input("Proceed with order? (yes/no): ").strip().lower()
    if confirmation not in ["yes", "y"]:
        print("Order cancelled by user")
        return 0

    print()

    # Place order
    result = order_manager.place_order(
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price,
        stop_price=args.stop_price,
        time_in_force=args.time_in_force
    )

    # Display result
    print()
    print(order_manager.format_order_summary(result))

    return 0 if result["success"] else 1


def handle_cancel_order(args, order_manager: OrderManager):
    """Handle the cancel order command."""
    print("\nCancel Order Request:")
    print("-" * 60)
    print(f"Symbol:   {args.symbol}")
    print(f"Order ID: {args.order_id}")
    print("-" * 60)
    print()

    # Confirm cancellation
    confirmation = input("Proceed with cancellation? (yes/no): ").strip().lower()
    if confirmation not in ["yes", "y"]:
        print("Cancellation aborted by user")
        return 0

    print()

    # Cancel order
    result = order_manager.cancel_order(args.symbol, args.order_id)

    # Display result
    if result["success"]:
        print("✅ Order Cancelled Successfully")
        print("=" * 60)
        cancel_result = result["result"]
        print(f"Order ID: {cancel_result.get('orderId')}")
        print(f"Symbol: {cancel_result.get('symbol')}")
        print(f"Side: {cancel_result.get('side')}")
        print(f"Status: {cancel_result.get('status')}")
        print(f"Original Quantity: {cancel_result.get('origQty')}")
        print(f"Executed Quantity: {cancel_result.get('executedQty', 0)}")
        print("=" * 60)
        return 0
    else:
        print(f"❌ Cancellation Failed: {result['error']}")
        return 1


def handle_open_orders(args, order_manager: OrderManager):
    """Handle the open orders command."""
    symbol_text = f" for {args.symbol}" if args.symbol else ""
    print(f"\nFetching open orders{symbol_text}...")
    print()

    result = order_manager.get_open_orders(args.symbol)

    if result["success"]:
        orders = result["orders"]
        
        if not orders:
            print("No open orders found.")
            return 0

        print(f"Found {len(orders)} open order(s):")
        print("=" * 80)
        
        for i, order in enumerate(orders, 1):
            print(f"\nOrder #{i}:")
            print("-" * 80)
            print(f"  Order ID:      {order.get('orderId')}")
            print(f"  Symbol:        {order.get('symbol')}")
            print(f"  Side:          {order.get('side')}")
            print(f"  Type:          {order.get('type')}")
            print(f"  Status:        {order.get('status')}")
            print(f"  Quantity:      {order.get('origQty')}")
            print(f"  Executed:      {order.get('executedQty', 0)}")
            
            if order.get('price'):
                print(f"  Price:         {order.get('price')}")
            if order.get('stopPrice'):
                print(f"  Stop Price:    {order.get('stopPrice')}")
            
            print(f"  Time in Force: {order.get('timeInForce', 'N/A')}")
            print(f"  Update Time:   {order.get('updateTime')}")
        
        print("=" * 80)
        return 0
    else:
        print(f"❌ Failed to fetch open orders: {result['error']}")
        return 1


def handle_order_status(args, order_manager: OrderManager):
    """Handle the order status command."""
    print("\nFetching order status...")
    print(f"Symbol: {args.symbol}, Order ID: {args.order_id}")
    print()

    result = order_manager.get_order_status(args.symbol, args.order_id)

    if result["success"]:
        order = result["order"]
        print("Order Details:")
        print("=" * 60)
        print(f"Order ID:          {order.get('orderId')}")
        print(f"Client Order ID:   {order.get('clientOrderId')}")
        print(f"Symbol:            {order.get('symbol')}")
        print(f"Side:              {order.get('side')}")
        print(f"Type:              {order.get('type')}")
        print(f"Status:            {order.get('status')}")
        print(f"Original Quantity: {order.get('origQty')}")
        print(f"Executed Quantity: {order.get('executedQty', 0)}")
        
        if order.get('price'):
            print(f"Price:             {order.get('price')}")
        if order.get('avgPrice'):
            print(f"Average Price:     {order.get('avgPrice')}")
        if order.get('stopPrice'):
            print(f"Stop Price:        {order.get('stopPrice')}")
        
        print(f"Cumulative Quote:  {order.get('cumQuote', 0)}")
        print(f"Time in Force:     {order.get('timeInForce', 'N/A')}")
        print(f"Update Time:       {order.get('updateTime')}")
        print("=" * 60)
        return 0
    else:
        print(f"❌ Failed to get order status: {result['error']}")
        return 1


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    # Check if command is provided
    if not args.command:
        parser.print_help()
        return 1

    # Print banner
    print_banner()

    # Set log level
    from bot.logging_config import setup_logging
    setup_logging(log_level=args.log_level)

    # Show configuration
    print(f"Environment: {'PRODUCTION' if args.production else 'TESTNET'}")
    print(f"Log Level: {args.log_level}")

    # Initialize client and order manager
    try:
        client = BinanceFuturesClient(testnet=not args.production)

        # Test connection
        print("\nTesting API connection...")
        client.ping()
        print("✅ Connection successful")

        # Create order manager
        order_manager = OrderManager(client)

        # Route to appropriate handler based on command
        if args.command == 'place':
            return handle_place_order(args, order_manager)
        elif args.command == 'cancel':
            return handle_cancel_order(args, order_manager)
        elif args.command == 'open-orders':
            return handle_open_orders(args, order_manager)
        elif args.command == 'order-status':
            return handle_order_status(args, order_manager)
        else:
            print(f"Unknown command: {args.command}")
            return 1

    except BinanceClientError as e:
        logger.error(f"Client error: {e}")
        print(f"\n❌ Error: {e}", file=sys.stderr)
        print("\nPlease check:")
        print("  1. Your API credentials are set correctly")
        print("  2. You have network connectivity")
        print("  3. The Binance Futures Testnet is operational")
        return 1

    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        print(f"\n❌ Validation Error: {e}", file=sys.stderr)
        return 1

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
        return 130

    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        print(f"\n❌ Unexpected error: {e}", file=sys.stderr)
        return 1

    finally:
        # Cleanup
        try:
            if 'client' in locals():
                client.close()
        except:
            pass


if __name__ == "__main__":
    sys.exit(main())