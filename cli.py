#!/usr/bin/env python3
"""
Command-line interface for the Binance Futures Trading Bot.

Provides commands for placing orders and managing trades.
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
        description="Binance Futures Trading Bot - Place orders on Binance Futures Testnet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place a market buy order
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Place a limit sell order
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 2000

  # Place a market sell order with custom log level
  python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001 --log-level DEBUG

Environment Variables:
  BINANCE_API_KEY       Your Binance API key (required)
  BINANCE_API_SECRET    Your Binance API secret (required)

For more information, visit: https://github.com/yourusername/trading_bot
        """
    )

    # Order parameters
    parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT)"
    )

    parser.add_argument(
        "--side",
        type=str,
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL"
    )

    parser.add_argument(
        "--type",
        type=str,
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET", "STOP_LIMIT", 
                 "TAKE_PROFIT_MARKET", "TAKE_PROFIT_LIMIT",
                 "market", "limit", "stop_market", "stop_limit",
                 "take_profit_market", "take_profit_limit"],
        dest="order_type",
        help="Order type: MARKET, LIMIT, STOP_MARKET, STOP_LIMIT, TAKE_PROFIT_MARKET, TAKE_PROFIT_LIMIT"
    )

    parser.add_argument(
        "--quantity",
        type=float,
        required=True,
        help="Order quantity (must be positive)"
    )

    parser.add_argument(
        "--price",
        type=float,
        default=None,
        help="Order price (required for LIMIT and STOP_LIMIT orders)"
    )

    parser.add_argument(
        "--stop-price",
        type=float,
        default=None,
        help="Stop price (required for STOP_MARKET, STOP_LIMIT, and TAKE_PROFIT orders)"
    )

    parser.add_argument(
        "--time-in-force",
        type=str,
        default="GTC",
        choices=["GTC", "IOC", "FOK"],
        help="Time in force for LIMIT orders (default: GTC)"
    )

    # Optional parameters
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


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    # Print banner
    print_banner()

    # Set log level
    from bot.logging_config import setup_logging
    setup_logging(log_level=args.log_level)

    # Show configuration
    print(f"Environment: {'PRODUCTION' if args.production else 'TESTNET'}")
    print(f"Log Level: {args.log_level}")
    print()

    # Initialize client and order manager
    try:
        client = BinanceFuturesClient(testnet=not args.production)

        # Test connection
        print("Testing API connection...")
        client.ping()
        print("✅ Connection successful\n")

        # Create order manager
        order_manager = OrderManager(client)

        # Display order parameters
        print("Order Parameters:")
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

        if result["success"]:
            return 0
        else:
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